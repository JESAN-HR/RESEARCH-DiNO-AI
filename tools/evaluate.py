"""Standalone research thresholds. No profile is installed into the application."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import json
from math import floor
from pathlib import Path
from random import Random
import sys

from research_dino_a.model import SPEC, Desklib
from research_dino_a.prose import word_count

if __package__:
    from .pipeline import ASSISTED, GENERATED, Example, audit, collect
else:
    from pipeline import ASSISTED, GENERATED, Example, audit, collect


def score_data(path, detector):
    with path.open(encoding="utf-8-sig") as stream:
        rows = [json.loads(line) for line in stream]
    audit(rows)
    data, coverage = {}, {}
    for split in ("calibration", "test"):
        subset = [row for row in rows if row["split"] == split]
        data[split], coverage[split] = collect(subset, detector)
        if split == "calibration":
            data["cutoffs"] = {str(t): threshold(data[split], t) for t in (.01, .05)}
    return data, coverage


def threshold(calibration, target):
    # Strict > resolves ties conservatively at the empirical operating point.
    scores = sorted((x.score for x in calibration if x.label == "human"), reverse=True)
    if not scores:
        raise ValueError("No calibration humans.")
    return scores[floor(target * len(scores))]


def ratio(a, b):
    return a / b if b else None


def metrics(rows, cutoff, positive, prevalence):
    labels = [(r, r.label in positive, r.score > cutoff) for r in rows]
    counts = Counter((truth, flag) for _, truth, flag in labels)
    tp, tn = counts[True, True], counts[False, False]
    fp, fn = counts[False, True], counts[True, False]
    fpr, recall = ratio(fp, fp+tn), ratio(tp, tp+fn)
    precision, balanced = None, None
    if fpr is not None and recall is not None:
        balanced = (recall + 1 - fpr) / 2
        precision = ratio(prevalence*recall, prevalence*recall + (1-prevalence)*fpr)
    human = [r for r in rows if r.label == "human"]
    false = sum(r.score > cutoff for r in human)
    return dict(tp=tp, fp=fp, fn=fn, tn=tn, recall=recall, fpr=fpr,
                precision=ratio(tp, tp+fp), prevalence=ratio(tp+fn, len(rows)),
                assumed_prevalence=prevalence, adjusted_precision=precision,
                balanced_accuracy=balanced, f1=ratio(2*tp, 2*tp+fp+fn),
                human_false_flags=false, human_fpr=ratio(false, len(human)),
                flags_per_human_paper=ratio(false, len({r.paper for r in human})))


def intervals(rows, cutoff, positive, prevalence, draws=1000):
    groups = defaultdict(list)
    for row in rows:
        groups[row.paper].append(row)
    if len(groups) < 2:
        return {}
    rng, samples = Random(447), defaultdict(list)
    papers = list(groups.values())
    for _ in range(draws):
        sample = [x for g in rng.choices(papers, k=len(papers)) for x in g]
        m = metrics(sample, cutoff, positive, prevalence)
        for key in ("recall", "human_fpr", "precision", "adjusted_precision", "balanced_accuracy", "f1"):
            if m[key] is not None:
                samples[key].append(m[key])
    return {key: [sorted(values)[floor(q*(len(values)-1))] for q in (.025, .975)]
            for key, values in samples.items() if len(values) >= .9*draws}


def evaluate(split, prevalence):
    test, calibration = split["test"], split["calibration"]
    if not test or not 0 < prevalence < 1:
        raise ValueError
    output = {"model": SPEC["revision"], "exploratory": True,
              "test_labels": dict(Counter(r.label for r in test)),
              "test_papers": len({r.paper for r in test}),
              "calibration_humans": sum(r.label == "human" for r in calibration)}
    for target in (.01, .05):
        cutoff = split["cutoffs"][str(target)] if "cutoffs" in split else threshold(calibration, target)
        profile = {"strictly_above": cutoff}
        for task, labels in [("assistance", ASSISTED), ("generation", GENERATED)]:
            # Human-polished and revised material is negative for drafting only.
            result = metrics(test, cutoff, labels, prevalence)
            result["paper_bootstrap_95"] = intervals(test, cutoff, labels, prevalence)
            result["breakdowns"] = {}
            for field in ("section", "short", "label"):
                groups = defaultdict(list)
                for row in test:
                    groups[str(getattr(row, field))].append(row)
                result["breakdowns"][field] = {key: metrics(rows, cutoff, labels, prevalence)
                                                 for key, rows in groups.items()}
            profile[task] = result
        output[str(target)] = profile
    return output


def main():
    parser = ArgumentParser()
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--prevalence", type=float, required=True)
    args = parser.parse_args()
    try:
        split, omitted = score_data(args.dataset, Desklib())
        print(json.dumps(dict(coverage=omitted, **evaluate(split, args.prevalence)), indent=2))
    except Exception:
        print("Evaluation unavailable. Check model, JSONL schema, independent calibration humans and split groups.",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
