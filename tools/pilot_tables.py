"""Render only aggregate study evidence into a reviewable Markdown appendix."""
import json
from .study_data import CACHE, ROOT
from .study import binding

TITLES = {"abstracts": "Separate PLOS abstracts", "paired": "SciDet paired passages",
          "constructed": "Constructed mixed inputs", "articles": "PLOS articles"}
TARGETS = (("0.01", "1%"), ("0.05", "5%"))


def pct(value):
    return "—" if value is None else f"{value * 100:.2f}%"


def interval(bounds):
    return "—" if not bounds else " to ".join(pct(x) for x in bounds)


def metric(stats, key):
    if key in {"recall", "precision", "adjusted_precision", "balanced_accuracy", "f1"} and not stats["tp"] + stats["fn"]:
        return "—"
    return pct(stats[key])


def render(evidence):
    frozen = evidence["frozen"]
    cohorts = evidence["cohorts"]
    lines = ["# Independent CPU pilot · aggregate results",
             "", "These are research threshold decisions. The reader displays no flagged share. "
             "See the [prespecified plan](STUDY-PLAN.md) and [evaluation notes](EVALUATION.md).",
             "", "## Coverage", "",
             "| Test population | Inputs | Scored passages | Words | Evaluated | Unscored |",
             "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for name, results in cohorts.items():
        c = results["coverage"]
        lines.append(f"| {TITLES[name]} | {c['inputs']} | {c['model_passages']} | {c['words']:,} | "
                     f"{c.get('evaluated_words',0):,} | {pct(c['unscored_word_fraction'])} |")
    for name, results in cohorts.items():
        c = results["coverage"]
        if c["omitted_words"]:
            counts = ", ".join(f"{v:,} words for {k.lower()}" for k, v in c["omitted_words"].items())
            lines.extend(["", f"{TITLES[name]} omitted {counts}."])
        if c.get("no_evidence_inputs"):
            lines.extend(["", f"{TITLES[name]} had {c['no_evidence_inputs']} inputs without evidence."])
    lines.extend(["", f"The pilot used {frozen['calibration_papers']} separate calibration papers. "
                  f"Unavailable full texts numbered {evidence['missing_articles']}. "
                  f"The test process recorded {evidence['network_attempts']} intercepted Python network attempts.",
                  "", "## Held-out passage decisions", "",
                  "Each result uses a strict greater-than decision on a frozen research cutoff. "
                  "The positive cases in this pilot are drafting from notes and generation from a topic. "
                  "Both tasks have identical labels here. There is no test of grammar-only editing, human professional "
                  "editing or substantial AI revisions. All inputs are English. A dash indicates unavailable information.",
                  "", "| Population | Target | TP | FP | TN | FN | Human FPR | Recall | Precision | Precision at 10% | Balanced accuracy | F1 |",
                  "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for name, results in cohorts.items():
        for target, label in TARGETS:
            m = results[target]["assistance"]
            assert m == results[target]["generation"]
            counts = [m[k] for k in ("tp", "fp", "tn", "fn")]
            stats = [metric(m, k) for k in ("human_fpr", "recall", "precision", "adjusted_precision",
                                            "balanced_accuracy", "f1")]
            lines.append("| " + " | ".join(map(str, [TITLES[name], label, *counts, *stats])) + " |")
    lines.extend(["", "Precision at 10% uses an assumed deployment prevalence. The actual positive proportion "
                  "is (TP + FN) divided by all scored passages in that row. Human FPR is FP / (FP + TN) here. "
                  "Repeated passages from one article share a paper cluster.",
                  "", "## Paper-cluster intervals", "",
                  "The following 95% percentile intervals resample complete papers 1,000 times, conditional on the frozen "
                  "threshold. Estimates with fewer than 90% defined draws are omitted. Sparse or unanimous observations "
                  "can produce point intervals. They do not rule out errors in the population.",
                  "", "| Population | Target | FPR | Recall | Precision | Precision at 10% | Balanced accuracy | F1 |",
                  "| --- | ---: | --- | --- | --- | --- | --- | --- |"])
    for name, results in cohorts.items():
        for target, label in TARGETS:
            m = results[target]["assistance"]
            bounds = m["paper_bootstrap_95"]
            values = [interval(bounds.get(k)) if metric(m, k) != "—" else "—"
                      for k in ("human_fpr", "recall", "precision", "adjusted_precision", "balanced_accuracy", "f1")]
            lines.append("| " + " | ".join([TITLES[name], label, *values]) + " |")
    lines.extend(["", "### Independent-binomial sensitivity check", "",
                  "Wilson 95% intervals are shown only for classes with one observation per paper. "
                  "A narrow bootstrap interval at the boundary is not grounds for a release.",
                  "", "| Population | Target | FPR | Recall |", "| --- | ---: | --- | --- |"])
    for name, results in cohorts.items():
        for target, label in TARGETS:
            m = results[target]["assistance"]
            if "fpr_wilson_95" in m or "recall_wilson_95" in m:
                lines.append(f"| {TITLES[name]} | {label} | {interval(m.get('fpr_wilson_95'))} | "
                             f"{interval(m.get('recall_wilson_95'))} |")
    if "articles" in cohorts:
        lines.extend(["", "## Human article risk", "",
                      "An article counts once if any scored passage exceeded the cutoff. Only extracted article "
                      "prose is evaluated. A paper with no evidence is omitted and reported above.", "",
                      "| Target | Articles with a false flag | Article rate | Wilson 95% | False flags per article |",
                      "| ---: | ---: | ---: | --- | ---: |"])
        for target, label in TARGETS:
            m = cohorts["articles"][target]
            d = m["human_article_risk"]
            lines.append(f"| {label} | {d['any_false_flag']} / {d['scored_human_documents']} | "
                         f"{pct(d['rate'])} | {interval(d['wilson_95'])} | "
                         f"{m['assistance']['flags_per_human_paper']:.2f} |")
    lines.extend(["", "## Subgroups", "",
                  "These descriptive cells overlap across breakdowns and should never be summed across categories. "
                  "Length means unique target words. SciDet uses the source section for both variants. "
                  "Full articles carry the body label. The single language gives no cross-language estimate."])
    for name, results in cohorts.items():
        lines.extend(["", "### " + TITLES[name], "",
                      "| Subgroup | Human / AI passages | FPR at 1% | Recall at 1% | FPR at 5% | Recall at 5% |",
                      "| --- | ---: | ---: | ---: | ---: | ---: |"])
        a, b = [results[t]["assistance"]["subgroups"] for t, _ in TARGETS]
        for field, groups in a.items():
            for key, m in sorted(groups.items()):
                n = b[field][key]
                lines.append(f"| {field} · {key} | {m['fp']+m['tn']} / {m['tp']+m['fn']} | "
                             f"{pct(m['human_fpr'])} | {pct(m['recall'])} | {pct(n['human_fpr'])} | {pct(n['recall'])} |")
    lines.extend(["", "## Reproducibility", "",
                  f"Protocol SHA-256 `{frozen['binding']['plan']}`.",
                  "", "The three article XML digests in sampling order are recorded below.", ""])
    lines.extend("- `" + sha + "`" for sha in evidence["source_xml_digests"])
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    data = json.loads((CACHE / "aggregate-v02.json").read_bytes())
    if data["frozen"]["binding"] != binding() or set(data["cohorts"]) != set(TITLES):
        raise SystemExit("Incomplete study or mismatched binding.")
    (ROOT / "docs/PILOT-DETAILS.md").write_text(render(data), encoding="utf-8")
