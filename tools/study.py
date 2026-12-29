"""Public-only offline pilot. Write aggregate evidence, never per-item predictions."""
import argparse
from collections import Counter
import hashlib
import json
from importlib.metadata import version
from pathlib import Path
import sys

from research_dino_a import VERSION
from research_dino_a.model import SPEC, Desklib
from .study_data import CACHE, ROOT, plos_groups, scidet_groups, paper_id, article, digest
from .pipeline import audit, collect
from .evaluate import threshold, evaluate

PLAN = ROOT / "docs/STUDY-PLAN.md"
FROZEN = CACHE / "cutoffs-v02.json"


def binding():
    directory = ROOT / "src/research_dino_a"
    return dict(app=VERSION, model=SPEC["revision"], files=SPEC["files"],
                backend=SPEC["backend"], language="en", precision="FP32", threads=4, batch=1,
                versions={v: version(v) for v in ("torch", "transformers", "tokenizers")},
                plan=digest(PLAN.read_bytes()),
                preprocessing={file.name: digest(file.read_bytes().replace(b"\r\n", b"\n"))
                               for file in [directory / f for f in ("model.py", "extract.py", "scan.py",
                                                                    "prose.py", "scoring.py")] +
                               [ROOT / "tools" / f for f in ("pipeline.py", "study_data.py")]})


def run(mode):
    attempts = []

    def block(event, args):
        if event in {"socket.connect", "socket.getaddrinfo", "socket.gethostbyname", "socket.sendto"}:
            attempts.append(1)
            raise PermissionError("Network disabled")
    sys.addaudithook(block)
    controls, extra, _ = plos_groups()
    pairs, mixed, inspected = scidet_groups()
    prior = [dict(r, split="inspected", paper=paper_id(r["paper"])) for r in inspected]
    articles = [doc for row in extra if (doc := article(row)) is not None]
    checks = audit(controls + pairs + mixed + prior + articles)
    print("Separation checks", checks, "full articles", len(articles), flush=True)
    if mode == "audit":
        return
    if mode == "calibrate":
        cal = [r for r in controls if r["split"] == "calibration"]
        model = Desklib()
        samples, coverage = collect(cal, model, CACHE, verbose=True)
        assert not attempts and all(r.label == "human" for r in samples)
        cutoffs = {str(t): threshold(samples, t) for t in (.01, .05)}
        frozen = dict(binding=binding(), research_only=True, cutoffs=cutoffs,
                      calibration_humans=len(samples), coverage=coverage,
                      exceedances={k: sum(r.score > cutoff for r in samples) for k, cutoff in cutoffs.items()},
                      calibration_papers=len({r.paper for r in samples}), network_attempts=len(attempts))
        with FROZEN.open("x", encoding="utf-8") as stream:
            json.dump(frozen, stream, indent=2)
        print("Frozen only for research", cutoffs, coverage)
        return
    from .study_report import summarize
    frozen = json.loads(FROZEN.read_bytes())
    if frozen["binding"] != binding() or not frozen["research_only"]:
        raise ValueError("Study binding mismatch.")
    model = Desklib()
    evidence = dict(frozen=frozen, checks=checks, missing_articles=len(extra)-len(articles),
                    cohorts={}, source_xml_digests=[digest((CACHE / (r["family"] + ".xml")).read_bytes())
                                                    for r in articles])
    destination = CACHE / "aggregate-v02.json"
    if destination.exists():
        raise ValueError("Prior results present. Do not retune or overwrite.")
    for key, rows in (("abstracts", [r for r in controls if r["split"] == "test"]),
                      ("paired", pairs), ("constructed", mixed), ("articles", articles)):
        if not rows:
            continue
        print("Testing", key, flush=True)
        samples, coverage = collect(rows, model, CACHE, verbose=True)
        evidence["cohorts"][key] = summarize(samples, coverage, frozen)
        if attempts:
            raise ValueError("Network test failed.")
        evidence["network_attempts"] = len(attempts)
        # Persist aggregate outcomes between cohorts. No text, paths or row identifiers.
        destination.write_text(json.dumps(evidence, indent=2), encoding="utf-8")
    print("Held-out pilot complete. Intercepted network attempts", len(attempts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("audit", "calibrate", "test"))
    run(parser.parse_args().mode)
