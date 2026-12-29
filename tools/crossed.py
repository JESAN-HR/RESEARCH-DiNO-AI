"""Private v0.3.0 crossed CPU study. Persist only metadata and aggregate evidence."""
from collections import Counter, defaultdict
import argparse
import hashlib
import json
from pathlib import Path
import random
import sys
from time import perf_counter

import psutil

from research_dino_a.model import Desklib, SPEC
from .compare import Candidate
from .evaluate import metrics, ratio, threshold
from .pipeline import audit, collect, ASSISTED
from .study_data import ROOT, CACHE, article, checked, digest, paper_id, plos_groups, scidet_groups

TASKS = {"notes": "notes", "topic": "generated", "direct_rewrite": "revision", "continuation": "generated"}
GENERATORS = ("deepseek", "qwen")
PAIRS = [(g, t) for g in GENERATORS for t in TASKS]
FOLDER = CACHE.parent / "research-dino-crossed-v03"
REGISTRY = json.loads((ROOT / "tools/candidates.json").read_text())


def cohorts():
    import duckdb
    controls, articles, _ = plos_groups()
    old, mixed, early = scidet_groups()
    prior = [dict(r, split="inspected", paper=paper_id(r["paper"])) for r in
             controls + [article(r) or r for r in articles] + old + mixed + early]
    reserved = {r["paper"] for r in prior}
    unused = plos_groups(unused=True)
    if len(unused) < 45:
        raise ValueError("Missing controls")
    fresh = [dict(r, split="development" if i < 5 else "calibration") for i, r in enumerate(unused[:45])]
    folder = ROOT / "data/scidet"
    checked(folder / "LICENSE", "d8538805d13ad161097d45df8096f3e09c741d00fdac412b9906a0f54a1d9e39")
    with duckdb.connect(config={"autoinstall_known_extensions": False, "autoload_known_extensions": False}) as db:
        rows = db.execute("""
        SELECT h.paper_id,h.id,h.section_type,h.discipline,h.text,a.generator,a.task,a.text
        FROM read_parquet(?) h JOIN read_parquet(?) a ON h.id=a.human_id
        WHERE h.label=0 AND a.label=1 AND a.generator IN ('deepseek','qwen') ORDER BY h.id
        """, [str(folder/f"{k}.parquet") for k in ("human", "ai")]).fetchall()
    by_source = defaultdict(dict)
    for paper, source, section, field, original, g, task, value in rows:
        canonical = paper_id(paper)
        if not paper or canonical in reserved or task not in TASKS:
            continue
        values = by_source[canonical, source, section, field, original]
        if (g, task) in values:
            raise ValueError("Duplicate condition")
        values[g, task] = value
    pools = defaultdict(dict)
    for (paper, source, section, field, original), cells in by_source.items():
        if set(cells) == set(PAIRS):
            pools[field].setdefault(paper, (source, section, original, cells))
    if len(pools) != 8:
        raise ValueError("Unexpected discipline inventory")
    test, blends, used = [], [], set()
    for index, field in enumerate(sorted(pools)):
        for n, paper in enumerate(sorted(pools[field], key=lambda p: digest(p.encode()))[:2+(index < 4)]):
            if paper in used:
                raise ValueError("Duplicate paper family")
            used.add(paper)
            source, section, original, cells = pools[field][paper]
            base = dict(paper=paper, family=source, discipline=field, section=section, split="test",
                        unit="passage", language="en")
            if n == 2:
                gap = "\nResults\n"
                full = original + gap + cells["qwen", "notes"]
                blends.append(dict(base, text=full, unit="constructed", label="mixed",
                                   spans=[[0, len(original), "human"], [len(original)+len(gap), len(full), "notes"]]))
                continue
            test.append(dict(base, text=original, label="human", condition="human"))
            for g, task in PAIRS:
                test.append(dict(base, text=cells[g, task], label=TASKS[task], condition=g+"/"+task))
    if len(test) != 144 or len(blends) != 4:
        raise ValueError("Incomplete design")
    checks = audit(prior + fresh + test + blends)
    checks["cohort_sha256"] = digest(json.dumps(fresh + test + blends, sort_keys=True).encode())
    return fresh[5:], test, blends, checks


def ranking(rows):
    # Accumulate tied blocks together. Precision uses the entire block.
    groups = defaultdict(Counter)
    for r in rows:
        groups[r.score][r.label in ASSISTED] += 1
    positives = sum(g[True] for g in groups.values())
    negatives = len(rows) - positives
    if not positives or not negatives:
        return {"auroc": None, "auprc": None}
    tp = fp = 0
    area = ap = 0.
    for score in sorted(groups, reverse=True):
        p, n = groups[score][True], groups[score][False]
        area += n*(tp + p/2)
        tp, fp = tp+p, fp+n
        ap += (p/positives)*(tp/(tp+fp))
    return dict(auroc=area/(positives*negatives), auprc=ap)


def stats(rows, cutoff):
    r = metrics(rows, cutoff, ASSISTED, .1)
    r.update(accuracy=ratio(r["tp"]+r["tn"], len(rows)), fnr=ratio(r["fn"], r["fn"]+r["tp"]))
    return r


def bootstrap(rows, cutoffs):
    groups = defaultdict(list)
    for r in rows:
        groups[r.paper].append(r)
    papers = list(groups.values())
    if len(papers) < 2:
        return {}
    rng = random.Random(447)
    values = defaultdict(list)
    for _ in range(1000):
        x = [r for group in rng.choices(papers, k=len(papers)) for r in group]
        for k, v in ranking(x).items():
            if v is not None:
                values[k].append(v)
        for key, cut in cutoffs.items():
            m = stats(x, cut)
            for k in ("accuracy", "precision", "recall", "f1", "balanced_accuracy", "fpr", "fnr"):
                if m[k] is not None:
                    values[key+"/"+k].append(m[k])
    return {k: [sorted(v)[int(q*(len(v)-1))] for q in (.025, .975)] for k, v in values.items() if len(v)>=900}


def breakdown(test, examples, cut):
    cells = defaultdict(list)
    hits = defaultdict(dict)
    for ex in examples:
        row = test[ex.document]
        key = row["condition"]
        cells[key].append(ex)
        cells["discipline/"+row["discipline"]].append(ex)
        cells["length/"+("short" if ex.words < 100 else "medium" if ex.words < 200 else "long")].append(ex)
        if key == "human" or key.endswith(("/notes", "/topic")):
            cells["drafting"].append(ex)
        hits[ex.paper][key] = hits[ex.paper].get(key, False) or ex.score > cut
    complete = [x for x in hits.values() if len(x) == 9]
    matrix = {k: sum(x[k] for x in complete) for k in ["human"] + [g+"/"+t for g, t in PAIRS]}
    return dict(all=stats(examples, cut), groups={k: stats(v, cut) for k,v in cells.items()},
                complete_groups=len(complete), papers_flagged=matrix,
                human_papers=sum("human" in x for x in hits.values()),
                human_papers_flagged=sum(x.get("human", False) for x in hits.values()))


def write(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, allow_nan=False)


def run(name):
    attempts = []
    def offline(event, args):
        if event in ("socket.connect", "socket.getaddrinfo", "socket.gethostbyname", "socket.sendto"):
            attempts.append(event)
            raise PermissionError("Offline only")
    sys.addaudithook(offline)
    cal, test, mixed, checks = cohorts()
    print("Cross-partition audit", checks, flush=True)
    if name == "audit":
        return
    FOLDER.mkdir(exist_ok=True)
    frozen, final = (FOLDER / (name + suffix) for suffix in ("-frozen.json", "-aggregate.json"))
    if final.exists() or frozen.exists():
        raise FileExistsError("Protect prior evidence. Use a fresh research cache.")
    spec = SPEC if name == "desklib" else REGISTRY[name]
    sources = [ROOT / "docs/CROSSED-PLAN.md", Path(__file__),
               *(ROOT / "tools" / (f+".py") for f in ("pipeline","study_data","compare","evaluate")),
               *(ROOT / "src/research_dino_a" / (f+".py") for f in ("prose","scan","extract","model","scoring"))]
    hashes = {p.name: digest(p.read_bytes().replace(b"\r\n", b"\n")) for p in sources}
    start = perf_counter()
    detector = Desklib() if name == "desklib" else Candidate(name, spec)
    load = perf_counter() - start
    samples, coverage = collect(cal, detector, FOLDER, verbose=True)
    cutoffs = {str(t): threshold(samples, t) for t in (.01, .05)}
    binding = dict(name=name, revision=spec["revision"], files=spec["files"], code=hashes,
                   checks=checks, research_only=True, calibration=coverage, cutoffs=cutoffs,
                   calibration_positives={k:sum(x.score > v for x in samples) for k,v in cutoffs.items()})
    if attempts:
        raise RuntimeError("Network attempt")
    write(frozen, binding)
    print(name, "frozen before test inference", flush=True)
    start = perf_counter()
    examples, coverage = collect(test, detector, FOLDER, verbose=True)
    seconds = perf_counter() - start
    blends, mixcov = collect(mixed, detector, FOLDER)
    if attempts or json.loads(frozen.read_text()) != binding:
        raise ValueError("Research binding or offline check failed")
    output = dict(frozen=binding, test=coverage, mixed=mixcov, ranks=ranking(examples),
                  decisions={k:breakdown(test, examples, v) for k,v in cutoffs.items()},
                  mixed_decisions={k:stats(blends,v) for k,v in cutoffs.items()},
                  bootstrap_95=bootstrap(examples, cutoffs), load_s=load, test_s=seconds,
                  peak_mib=psutil.Process().memory_info().peak_wset/1048576,
                  bytes=sum((ROOT/"models"/name/f).stat().st_size for f in spec["files"]),
                  network_attempts=len(attempts))
    write(final, output)
    print(name, "aggregate complete", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("name", choices=["audit","desklib",*REGISTRY])
    run(parser.parse_args().name)
