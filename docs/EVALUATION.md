# Evaluation protocol and measurements

## v0.3.0 crossed pilot

Read the [design](CROSSED-PLAN.md), [aggregate tables](CROSSED-RESULTS.md) and [model register](MODELS.md) together. Each detector used a separate cutoff frozen before its test inference. No fitted decision enters the reader. The comparison includes only public data. The SciDet-Bench [release](https://huggingface.co/datasets/SpeedAI-Lab/SciDet-Bench) labels directly rewritten variants as machine output. Source text retains its own licenses. Treat these as local research results only.

**The notes problem persists.** At the 5% calibration target, Desklib detected 0/16 DeepSeek notes drafts and 5/16 Qwen notes drafts. The respective topic results were 6/16 and 16/16. The gap between tasks within each generator and the gap between generators within each task both matter. These small descriptive comparisons do not isolate the cause. The eight machine cells contain 132 scored windows. Desklib detected 57/132 (43.18%, paper-bootstrap 95% interval 34.33% to 52.99%). All 17 scored human windows were below or tied with the decision value. Sixteen human groups cannot verify a low false-alarm rate.

Across all 144 matched inputs each detector evaluated 23,822/23,822 words. The constructed mixed check is reported separately. This is a new sample. No claim is made that the original ten excluded inputs are now valid. Do not compare changes in accuracy across unmatched cohorts. Realistic extraction, language background, editing intent, human paper-level exposure and generator provenance still require independent validation.

**Model decision.** At the 5% target, Tiny and Ettin flagged 11 and 9 of 16 human controls respectively. Tiny was faster on this workload. Their higher recall at that operating point cannot justify deploying them. No new model, ensemble, style penalty or raw-to-percentage conversion. The 1% target is especially unstable with 40 controls. Mark all inspected families as spent.

### Reproduce from pinned public caches

Use the developer installation. Work on unsynced storage with a separate unsynced TEMP and TMP. The network steps below are for a new cache only. A changed Europe PMC response, a missing prior inventory or different model files must be investigated before reproduction. The completed run used the existing pinned PLOS response, article XML and SciDet inventory. SciDet author metadata is unavailable. The split check groups available authors and canonical papers and screens for lexical overlap. A negative check does not prove independence.

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install -r requirements-eval.txt
.\scripts\prepare-evaluation.ps1
& $py tools/scidet.py
.\scripts\prepare-study.ps1
.\scripts\prepare-articles.ps1
```

With the caches present, run the offline commands in separate processes. Existing evidence is protected. Do not erase a previous run to change thresholds.

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py -B -m tools.crossed audit
& $py -B -m tools.crossed desklib
& $py -B -m tools.crossed tiny
& $py -B -m tools.crossed ettin
& $py -B -m tools.crossed_tables
& $py -B tools/benchmark.py --words 1000 10000 --runs 1
```

The first audit covered 452 records and 56,847 cross-partition comparisons. The 151 previous PLOS controls and 56 inspected SciDet families cannot enter the new calibration or test groups. The new plan and preprocessing hashes use LF normalization. Aggregates and frozen controls are stored under the temporary research-dino-crossed-v03 directory. The tables command verifies matching cohort and code hashes across all three runs. Use the exact same environment for reproduction. Platform, dependency or numerical differences may prevent identical tables.

Synthetic FP32 for this version, four threads and batch one, measured startup 13.68 s, then 1,000 words in 13.19 s across three windows (75.8 words/s, peak 1,710 MiB) and 10,000 words in 113.52 s across 22 windows (88.1 words/s, peak 1,714 MiB). One run each in the same process on the development computer. No tail latency estimate. Separate model measurements in the tables include a corpus audit.

The following sections preserve historical protocols and findings. Use the original version for historical reproduction. Git normalized the v0.2.0 plan's mixed newlines, so its checked-out bytes may fail its original raw-byte binding. Do not rewrite frozen evidence.


## v0.2.0 independent pilot

Read the [prespecified plan](STUDY-PLAN.md) and [aggregate results](PILOT-DETAILS.md) together. The updated CPU pipeline uses the same TXT extraction, automatic exclusions, fast tokenizer and disjoint targets as the desktop. Continuous eligible prose may cross paragraphs and pages, with a full source range. At a window boundary, fewer than 20 words may borrow nearby eligible words from the same uninterrupted section within the token budget. Context never increases the target count. If the minimum cannot be met the target is excluded, unscored and counted. The 20-word rule is provisional.

**Research use only.** The public control sample is a proxy for writing before modern generative AI. Publication date does not establish editing history. No study material comes from an application session. No private writing is retained. The desktop still uses only the pinned FP32 baseline and ignores external calibration files.

### Held-out findings and decision

**Keep the app uncalibrated.** Both frozen decisions caught 19 of 38 scored AI passages in the matched population. The observed recall of 50% has a 95% paper-bootstrap interval of 34.21% to 67.57%. There were 0 false positives among 45 scored human passages in this population. This sparse result leads to an observed precision of 100% and a degenerate resampled estimate. It does not imply perfect precision or a verified false-alarm guarantee.

For the independent 40 PLOS abstract controls, the stricter decision flagged 0 of 40 (Wilson 95% interval 0–8.76%) and the other flagged 1 of 40 (2.50%, interval 0.44–12.88%). Neither upper bound meets the stated target. No student performance claim is supported.

**The most important failure was uneven recall.** At both cutoffs the model flagged 0 of 18 scored passages drafted from notes by DeepSeek and 19 of 20 Qwen topic passages. Task and generator are confounded. A single aggregate hides these differences. By target length, 0 of 1 under 100 words, 9 of 23 at 100–199 words and 10 of 14 at 200+ words were detected. Small cells and the mix of generators prevent causal interpretations. Section counts and intervals are in the appendix.

**Coverage matters.** The 80 paired source inputs produced 83 scored windows from 70 inputs. The table heuristic withheld ten entire inputs containing multiple vertical bars, six human sources (946 words) and four notes drafts (498 words). That is 1,444 of 15,828 words, or 9.12%. These were neither counted as negatives nor silently included as true positives. No table override was applied in the study. The UI can restore a mistaken table exclusion. Review this heuristic on separate development examples before any change. Do not tune it on these scored papers.

Four additional constructed documents yielded eight scored windows. All four human parts were below both cutoffs and two of four draft parts were above them. The four inserted section headings were withheld. This check is limited to clean section boundaries.

**Whole-article risk differs from passage risk.** In three separate 2015 PLOS articles, 8,253 of 11,607 words were analyzed across 46 passages. The 3,354 excluded words came from headings and references. The stricter cutoff produced zero flags. At the 5% target one passage was positive (1/46), so one of the three papers had a false flag. The 95% Wilson interval for that article proportion spans 6.15% to 79.23%. A single false flag can affect an entire paper, and these three papers provide too little evidence for deployment.

### Sampling and provenance

- [PLOS ONE](https://journals.plos.org/plosone/s/licenses-and-copyright) via [Europe PMC](https://europepmc.org/RestfulWebService). January 2015, English, MED, open access, with abstracts and CC BY metadata. The local response contained 648 records. The deterministic filter ruled out 404 on metadata or length and 44 for unavailable or shared authors. From the remainder, eight were reserved for development, 100 for calibration, 40 for abstract testing, and three for article testing. Others were unused. The input snapshot digest is pinned in tools/study_data.py. The article XML includes CC BY 4.0 links for [PMC4309582](https://pmc.ncbi.nlm.nih.gov/articles/PMC4309582/), [PMC4311985](https://pmc.ncbi.nlm.nih.gov/articles/PMC4311985/) and [PMC4293144](https://pmc.ncbi.nlm.nih.gov/articles/PMC4293144/). Original author and DOI attribution remain with the local public metadata. The article tests cover the abstract, body paragraphs, known section titles and reference entries converted to text. Tables, figures, captions, publisher layout and supplements are outside that representation.
- SciDet-Bench at the same revision as the original study below. This source is **test only**. Exclude all 12 previously inspected paper families, including the original over-budget example. Hold out 40 further matched groups, split evenly between DeepSeek drafts from notes and Qwen topic generations. Source and generation belong to the same paper cluster. Four other groups provide a constructed splice with exact source offsets and a section break. This is a span-accounting stress test. It does not measure natural mixed writing.
- All 259 records including earlier inspected material passed 20,156 cross-partition comparisons. Normalized exact matches, five-word shingle checks and known metadata keys found zero cross-partition conflicts. These checks do not detect all related texts or establish absence from pretraining. SciDet author identities are unavailable. Source language is English only. No language-background, student, professional editing, grammar-only or substantial-revision performance estimate is available.
- Cutoffs were frozen on 100 PLOS papers (100 passages, all 18,447 words scored) before held-out model calls. With strict greater-than decisions the 1% target used 0.999799907207489 and the 5% target used 0.9995676875114441. One and five calibration passages respectively exceeded those values. Such near-saturated scores are model responses, not authorship probabilities. The app does not load these cutoffs.

### Repeat the v0.2.0 study

The study cache is under the system temporary directory in `research-dino-study-v02`. Use unsynced storage. The old public Parquet files and 12-pair inventory were already in this workspace. They are read only. The new setup scripts download public metadata and XML only, separately from the offline app. In a prepared environment the audit is safe to repeat. The research commands intentionally refuse to overwrite frozen evidence. Use a fresh unsynced temporary directory to reproduce a run. A changed upstream response requires review before treating it as the same sample.

```powershell
$py = '.\.venv\Scripts\python.exe'
.\scripts\prepare-study.ps1
.\scripts\prepare-articles.ps1
& $py -m tools.study audit
& $py -m tools.study calibrate
& $py -m tools.study test
& $py -m tools.pilot_tables
```

### Historical work

The cross-model observations and runtime timings below were collected in v0.1.0. Do not pool them with the v0.2.0 pilot.

No calibration is deployed. Desklib Academic v1.01 remains the single baseline. A raw sigmoid response, a threshold decision, and the share of eligible words flagged are different quantities. No response establishes authorship.

## Prespecified exploratory comparison

Use [SciDet-Bench](https://huggingface.co/datasets/SpeedAI-Lab/SciDet-Bench/tree/5f0b7d0b1d38952e49c08f0d8fdbfd4575c04187) (test only, [paper](https://arxiv.org/abs/2612.35160)). The release says MIT and explicitly retains third-party text licenses. Local comparison only, no source passages in this repository or reports. Training overlap unknown. Never calibrate on these samples.

Before scoring, select one paired source and DeepSeek notes generation from each of the first 12 distinct papers in source ID order with both passages 150–220 whitespace words. Reject the whole pair if either text exceeds a candidate budget. Report the number of valid pairs, ties and within-pair raw-score ordering by model. This narrow diagnostic is exploratory. It is not classification accuracy, calibration or a basis to select an ensemble.

## Requirements for a future release study

Use a separate labeled development and calibration collection. Split by original paper, author if known and revision family. Keep unseen generators and student writing for locked evaluation. Seek consented English work by Bangla-speaking writers and never infer background. Separate assistance (any AI involvement) from generation (notes or full generation). Mixed text needs passage labels. No personal drafts.

Evaluate 1% and 5% human-passage false-positive targets separately. Report actual rates and counts, precision at sample and stated deployment prevalence, recall, F1, balanced accuracy, per-document false flags, sections, lengths and grouped bootstrap intervals. Keep the baseline unless a calibrated alternative gains at least three recall points at similar false alarms with a paired 95% interval above zero and acceptable CPU cost. No ensemble or optimized backend has passed this criterion.

## Local observations

**Reference test.** The supplied 91-word synthetic text produced 100 tokens including specials. With torch 2.9.1+cpu the locally transcribed [Desklib model-card inference](https://huggingface.co/desklib/ai-text-detector-academic-v1.01/blob/fe9b4da50ee2cca5c877d607640681609170e363/README.md) returned 0.3575449288, and the adapter returned 0.3575449288. Absolute difference was zero on this example. The reference uses the pinned card architecture and inference logic with explicit local-only loading. No repository Python runs. The threshold and training branches are unused.

**Paired test.** Of the 12 distinct paper pairs selected above, 11 fit all budgets and one pair was omitted. Each model saw the same 22 complete passages, batch 1. A higher response on the generated passage occurred in the following counts.

| Model | Generated higher | Human higher | Tied |
| --- | ---: | ---: | ---: |
| Desklib Academic FP32 | 8 | 3 | 0 |
| Tamarillo Tiny EN ONNX | 3 | 8 | 0 |
| GPTTrace Ettin v5e ONNX INT8 | 6 | 5 | 0 |

This is a paired ordering check on one generator, operation and narrow length range. It does not measure accuracy, recall at fixed false alarms, population performance or robustness to editing. Scores are not comparable across models. These samples are already inspected and cannot serve as a fresh final holdout. Retain Desklib as the implemented baseline. Neither a second detector nor an ensemble is justified by this sample.

**Reproduction.** From the project root after setup, install optional research dependencies and run the checks below. The preparation scripts access public servers. The Python scoring tools use local files. This is the historical v0.1.0 protocol. The data selection script writes a new ignored JSONL file only if absent. For any reproduction of the old experiment, use an unsynced checkout. No new model comparison was conducted for v0.2.0.

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py tools/reference.py
& $py -m pip install -r requirements-eval.txt
.\scripts\prepare-evaluation.ps1
& $py tools/scidet.py
& $py tools/compare.py
```

The experimental model digests are in [candidates.json](../tools/candidates.json). The two Parquet digests and license digest are in [prepare-evaluation.ps1](../scripts/prepare-evaluation.ps1). No benchmark text or derived per-example scores are committed. The [OpAI-Bench](https://github.com/VILA-Lab/OpAI-Bench/tree/739d647bab87c7d3c7a86d3df6c008945af5c4a2) code repository lists Apache-2.0. Its main branch resolved to 739d647bab87c7d3c7a86d3df6c008945af5c4a2. Dataset terms and provenance still need review. [RAID](https://aclanthology.org/2024.acl-long.674/) has [MIT repository metadata](https://huggingface.co/datasets/liamdugan/raid/tree/865cac74188466cb0c3b7574a10204007b57a459). Verify upstream data permissions and separation from training for each candidate. Neither benchmark was run.

## Local JSONL evaluation

Use a separately licensed dataset, one benchmark and population per run. Each line must be an object with a nonempty `text` passage, `paper` group ID, `split` and `label`. Optional fields are `author`, `family` and `section`. Pseudonymous stable group IDs must link related material across the entire dataset. Use the same paper ID across revisions. Keep generator identities and consent documentation separately for split audits. The following synthetic record illustrates the schema.

```json
{"paper":"p01","family":"rev01","split":"calibration","label":"human","section":"methods","text":"The class recorded temperatures beside the open window during the afternoon and repeated the same observations after closing it the next morning."}
```

- Split values are `development`, `calibration` and `test`. Paper, author and family IDs cannot cross splits. Development material is ignored by this baseline. No learner is fitted.
- Labels are `human` and `professional` for human-only and professionally human-edited controls. `grammar`, `revision`, `notes` and `generated` are positive for broad assistance. Only `notes` and `generated` are positive for draft generation. This assumes the revisions began as human writing. For `mixed`, include a `spans` list of ordered, disjoint `[start, end, label]` arrays using zero-based character offsets and exclusive ends. A target and its entire context must map to one class. An unlabeled or ambiguous span stays out of binary metrics. Set `unit` to `article` for a full paper and give all linked records the same `paper` ID. Optional `authors` is a list of shared contributor identifiers.
- The command runs public records through temporary UTF-8 TXT extraction and the production scan pipeline. Longer records contribute every eligible target. Omission counts and the unscored word fraction include structural, language, local-evidence and ambiguous-label exclusions. If present, set `language` to `en` for English. Other supplied languages are withheld. Unknown sections are grouped as other. Short means under 100 target words.
- Run `& $py tools/evaluate.py data/study.jsonl --prevalence 0.10` with an explicit assumed prevalence. The example 10% is a scenario, not a population estimate. A disjoint calibration set containing human controls and a test set are required. Results go to stdout without passage strings, IDs or paths.
- At each target, sort calibration human scores descending and take the value at zero-based index floor(target × count). Flag only values strictly above the frozen cutoff. Ties can reduce empirical false alarms. Report realized test rates, sample precision and prevalence-adjusted precision, counts, F1, balanced accuracy, false flags per human paper, and section, label and short-text breakdowns. A fixed-seed 1,000-draw paper-cluster bootstrap gives exploratory 95% percentile intervals conditional on the cutoff. Metrics without sufficient denominators are null. Intervals require at least two groups and 90% defined draws. Pilot results are exploratory and the near-saturated tail is especially sensitive to corpus and length changes.
- The command never installs an app profile. A production uncertainty band, human-passage specificity study, paired ensemble bootstrap, logistic regression and either-positive comparison remain pending suitable weights and independent data.

## What a percentage would mean

For complete calibrated scans, flagged share is 100 × unique flagged eligible words divided by all eligible words. Uncertain and unflagged words stay in the denominator. Excluded words stay outside. The arithmetic test has 180 flagged, 120 uncertain and 700 unflagged out of 1,000 eligible, plus 200 excluded. Its 18%, 12% and 70% are illustrative calculations only. The reader uses disjoint target spans. The aggregator deduplicates identical targets and refuses conflicting overlaps. Zero qualifying words, incomplete scans and raw-only results have no percentage.

## CPU measurements

Development machine running Windows x64, Ryzen 5 3400G, eight logical processors, Python 3.12.16 and CPU-only PyTorch FP32. Each run repeats the synthetic fixture to exactly the requested word count. Startup is wall time from entry to tools/benchmark.py through validation and model construction, excluding Python process creation. Timed scans include tokenization and inference with a loaded model. Peak is Windows process peak working set since process start. Each row is a measured configuration. Nearest-rank p95 with n=3 equals the slowest observation and is not a stable latency estimate.

| Words | Threads / batch | n | Startup s | Median s | p95 s | Words/s | Peak MiB |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000 | 4 / 1 | 3 | 9.46 | 11.20 | 12.00 | 89.28 | 1,711 |
| 10,000 | 4 / 1 | 3 | same process | 125.33 | 134.25 | 79.79 | 1,738 |
| 1,000 | 2 / 2 | 3 | 13.51 | 21.39 | 22.24 | 46.75 | 1,980 |
| 100,000 | 4 / 1 | 1 | 10.35 | 1,271.38 | — | 78.65 | 1,714 |

The 100,000-word run completed in 213 windows. The only observation is shown in the median column. No meaningful p95 estimate is possible with one observation. The benchmark asserts the eligible word count on every scan and never reports raw detector scores as performance.

Other development work ran on this machine, including overlapping CPU jobs. These measurements are descriptive. Do not attribute differences to a single setting. No speedup claim or optimized desktop release.

```powershell
& $py tools/benchmark.py --words 1000 10000 --runs 3
& $py tools/benchmark.py --words 1000 --threads 2 --batch 2 --runs 3
& $py tools/benchmark.py --words 100000 --runs 1
```
