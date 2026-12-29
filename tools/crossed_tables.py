"""Read frozen aggregates only. No new inference or threshold selection."""
import json
from .crossed import FOLDER, ROOT

NAMES = {"desklib":"Desklib FP32", "tiny":"Tamarillo Tiny ONNX", "ettin":"GPTTrace Ettin INT8"}


def percent(x):
    return "n/a" if x is None else f"{x*100:.2f}%"


def table(headings, rows):
    return "\n".join(["| " + " | ".join(map(str, row)) + " |"
                       for row in (headings, ["---"]*len(headings), *rows)])


def render():
    items = {k:json.loads((FOLDER/f"{k}-aggregate.json").read_text()) for k in NAMES}
    first = items["desklib"]["frozen"]
    for key, data in items.items():
        assert data["frozen"] == json.loads((FOLDER/f"{key}-frozen.json").read_text())
        assert data["frozen"]["checks"] == first["checks"] and data["frozen"]["code"] == first["code"]
        assert not data["network_attempts"]
    result = ["# v0.3.0 crossed diagnostic",
              "Private pilot, no deployed cutoff. See the [locked design](CROSSED-PLAN.md). "
              "The same 16 sources were used across two generators and four tasks. "
              "The benchmark has eight machine variants per human source. This makes precision, accuracy "
              "and AUPRC highly sensitive to the artificial prevalence. Different tokenizers divide the "
              "same documents into different numbers of passages. No causal effect or deployment accuracy is established.",
              "## Main results",
              "All machine conditions count as assistance. FPR targets were set on a separate 40-paper calibration set. "
              "FPR in these tables is the observed rate on held-out human passages. Neither target is guaranteed. "
              "Precision and recall use the observed sample mix. A dash or n/a denotes an unavailable estimate."]
    summary, costs, controls = [], [], []
    for key, d in items.items():
        name = NAMES[key]
        cover = d["test"]
        costs.append([name,cover["inputs"],cover["model_passages"],str(cover["evaluated_words"])+"/"+str(cover["words"]),
                      percent(1-cover["unscored_word_fraction"]),f'{d["load_s"]:.2f}', f'{d["test_s"]:.2f}',
                      f'{cover["evaluated_words"]/d["test_s"]:.1f}',round(d["peak_mib"]),d["bytes"]])
        for target, a in d["decisions"].items():
            m = a["all"]
            summary.append([name,percent(float(target)),*(m[x] for x in ("tp","fp","tn","fn")),
                            *(percent(m[x]) for x in ("accuracy","precision","recall","f1","balanced_accuracy","fpr","fnr")),
                            *(f'{d["ranks"][x]:.4f}' for x in ("auroc","auprc"))])
            controls.append([name, percent(float(target)), d["frozen"]["cutoffs"][target],
                             d["frozen"]["calibration_positives"][target],
                             str(a["human_papers_flagged"])+"/"+str(a["human_papers"]),
                             percent(a["groups"]["drafting"]["recall"])])
    result += [table("Model Target TP FP TN FN Accuracy Precision Recall F1 Balanced FPR FNR AUROC AUPRC".split(),summary),
               table(["Model","Target","Strict cutoff","Calibration hits","Human papers with a hit","Notes + topic recall"], controls),
               "Paper hits refer only to sampled source paragraphs. No new full-article trial. With only 16 independent human paper groups, "
               "even zero events allows a Wilson 95% upper limit of about 19.36%. No low-risk claim is justified.",
               "## Coverage and CPU cost",
               table(["Model","Inputs","Passages","Scored / total words","Coverage","Load s","Test s","Words/s","Peak MiB","Pack bytes"],costs),
               "Load includes model initialization and validation after the corpus audit. Test seconds cover the 144 matched inputs only. "
               "Peak working set spans the whole process, including the data audit. The reference ran four threads and ONNX ran two. "
               "Other tasks overlapped. These observations are not a controlled backend speed comparison.",
               "## Generator and task",
               "Each count below is the number of complete source families with at least one positive response in the indicated condition. "
               "Use this table to compare matched sources. Passage-level numbers below can be larger when one source produces multiple windows."]
    comparisons = []
    for key,d in items.items():
        for t,a in d["decisions"].items():
            f = a["papers_flagged"]
            for task in ("notes","topic","direct_rewrite","continuation"):
                ds,qw = f["deepseek/"+task], f["qwen/"+task]
                comparisons.append([NAMES[key],percent(float(t)),task,a["complete_groups"],ds,qw,qw-ds])
    result.append(table(["Model","Target","Task","Complete","DeepSeek","Qwen","Qwen minus DeepSeek"],comparisons))
    for key,d in items.items():
        result.append("## "+NAMES[key])
        result.append("Paper bootstrap intervals use 1,000 paired resamples conditional on the fitted threshold. "
                      "Degenerate intervals are not guarantees. No interval accounts for calibration set uncertainty.")
        result.append(table(["Metric","Lower 95%","Upper 95%"],[[k,percent(v[0]),percent(v[1])] for k,v in d["bootstrap_95"].items()]))
        rows = []
        for group in sorted(d["decisions"]["0.01"]["groups"]):
            values = [a["groups"][group] for a in d["decisions"].values()]
            one,five = values
            rows.append([group,one["tn"]+one["fp"],one["tp"]+one["fn"],
                         *[percent(m[x]) for m in values for x in ("fpr","recall")]])
        result += ["Lengths are under 100, 100 to 199, and at least 200 target words. Groups overlap. Drafting includes only human, topic and notes.",
                   table(["Group","Human","Machine","FPR at 1%","Recall at 1%","FPR at 5%","Recall at 5%"],rows)]
        blend = d["mixed"]
        result.append(f'Constructed check only. {blend["evaluated_words"]} of {blend["words"]} words scored across {blend["inputs"]} splices.')
        result.append(table(["Target","TP","FP","TN","FN"],[[percent(float(t)),m["tp"],m["fp"],m["tn"],m["fn"]]
                                                            for t,m in d["mixed_decisions"].items()]))
    result += ["## Evidence identity",
               "Cohort digest "+first["checks"]["cohort_sha256"]+".",
               "Plan digest with LF line endings "+first["code"]["CROSSED-PLAN.md"]+".",
               "Source text stays in the local public-data cache. No individual scores are saved. "
               "Author linkage for SciDet and detector training overlap remain unknown. Professional editing, "
               "grammar-only correction, known writer background and natural mixed writing are unmeasured."]
    return "\n\n".join(result)+"\n"


if __name__ == "__main__":
    path = ROOT/"docs/CROSSED-RESULTS.md"
    value = render()
    if path.exists() and path.read_text("utf-8") != value:
        raise SystemExit("Refusing to replace earlier evidence")
    if not path.exists():
        with path.open("x",encoding="utf-8") as stream:
            stream.write(value)
    print("Crossed tables verified")
