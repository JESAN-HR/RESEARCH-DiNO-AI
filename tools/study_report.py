"""Report public aggregate statistics without saving source or individual scores."""
from collections import Counter, defaultdict
from math import sqrt
from .evaluate import metrics, intervals, ASSISTED, GENERATED


def wilson(k, n):
    if n == 0:
        return None
    z = 1.959963984540054
    phat = k/n
    scale = 1 + z*z/n
    center = (phat + z*z/(2*n)) / scale
    radius = (z/scale) * sqrt(phat*(1-phat)/n + z*z/(4*n*n))
    return [max(0., center-radius), min(1., center+radius)]


def document_rates(samples, cutoff):
    documents = defaultdict(list)
    for x in samples:
        if x.unit == "article" and x.human_document:
            documents[(x.paper, x.document)].append(x.score)
    any_fp = sum(max(scores) > cutoff for scores in documents.values())
    n = len(documents)
    return dict(scored_human_documents=n, any_false_flag=any_fp,
                rate=any_fp/n if n else None, wilson_95=wilson(any_fp, n))


def group_summary(samples, cutoff, positive):
    result = metrics(samples, cutoff, positive, .10)
    result["n"] = len(samples)
    result["papers"] = len({x.paper for x in samples})
    # Independent-binomial check only when observations are one per paper per class.
    for name, truth in [("recall", True), ("fpr", False)]:
        classes = [x for x in samples if (x.label in positive) == truth]
        if classes and len(classes) == len({x.paper for x in classes}):
            result[name + "_wilson_95"] = wilson(sum(x.score > cutoff for x in classes), len(classes))
    if samples:
        result["paper_bootstrap_95"] = intervals(samples, cutoff, positive, .10)
    return result


def summarize(samples, coverage, frozen):
    out = {"coverage": coverage, "labels": dict(Counter(x.label for x in samples))}
    for target, cutoff in frozen["cutoffs"].items():
        values = {"strictly_above": cutoff, "human_article_risk": document_rates(samples, cutoff)}
        for task, labels in (("assistance", ASSISTED), ("generation", GENERATED)):
            result = group_summary(samples, cutoff, labels)
            result["subgroups"] = {}
            for field in ("section", "length", "language", "label"):
                groups = defaultdict(list)
                for x in samples:
                    length = "<100" if x.short else ("100-199" if x.words < 200 else "200+")
                    groups[length if field == "length" else getattr(x, field)].append(x)
                result["subgroups"][field] = {key: metrics(rows, cutoff, labels, .10)
                                               for key, rows in groups.items()}
            values[task] = result
        out[target] = values
    return out
