# v0.2.0 frozen pilot protocol

Written before evaluating held-out scores. This protocol is a research diagnostic. No outcome of this pilot enables percentages. The original 12-pair protocol is unchanged in EVALUATION.md. Never reuse the inspected papers or pilot holdout for model selection or calibration.

## Populations and separation

Use only public English research material and no student manuscripts. The January 2015 [PLOS ONE](https://journals.plos.org/plosone/s/licenses-and-copyright) search returned 648 Europe PMC records. Retain English MED articles marked CC BY with the journal DOI prefix, 80–220 whitespace words in the abstract, named authors and an available PMC identifier. The date is a negative-control proxy for modern generative AI, not proof of the editorial history. Retain author credit, DOI and original license in the unsynced source cache. Do not distribute the text. Sort by SHA-256 of DOI, reserve 8 independent records for development checks, then take 100 for threshold fitting and 40 separate abstract controls for testing. Reserve the next three available full articles as a whole-document pilot. No tuning on development examples or reading test scores to select thresholds.

Use the pinned SciDet-Bench test tables only for evaluation. Remove all 12 previously selected papers, including the skipped pair. Normalize paper version suffixes. In SHA-256 paper order, take the first eligible original by ID per paper, alternating DeepSeek notes and Qwen topic generations, 40 distinct matched paper pairs. Keep the independent control and paired populations separate. If possible, take four further pairs and concatenate original and generation with a section break for a separate constructed span-label check. Never present constructed examples as naturally mixed writing.

Group by paper, version family, and ORCID or normalized full author names where supplied. Reject conflicting groups and duplicate passages across splits, including against prior material. Check exact normalized text and overlapping five-word shingles. Reject Jaccard similarity of at least 0.80 or containment of at least 0.90 for 30 or more shingles. Metadata-based separation cannot detect every pseudonym, unattributed revision or overlap with model training. SciDet does not supply authors in the local tables. Use one deterministic sample, without resampling based on model performance.

## Labels and outcomes

| Source label | Assistance positive | Draft generation positive |
| --- | --- | --- |
| Unassisted proxy or human-only professional editing | No | No |
| Grammar-only AI edits or substantial revision of human writing | Yes | No |
| Draft from notes or full generation from topic | Yes | Yes |
| Mixed | Use known spans | Use known spans |

Mark unsupported classes unavailable. No assumption about a student's language background. Compare known source language only where available. Track short passages under 100 target words, 100–199 and 200+, section, source label and language. Any target with ambiguous labels or conflicting context is withheld from binary metrics and accounted separately.

Run desktop UTF-8 extraction and scan logic on public text in isolated temporary storage. Use Desklib Academic v1.01, FP32 PyTorch CPU with 4 threads, batch 1, 512 tokens and the v0.2.0 local 20-word evidence rule. No truncation. For full papers, use the extractable English abstract and body, with section headings and references. Record omitted non-prose, missing full texts and language limits. Explicitly distinguish articles, abstracts and paired fragments. Human-document false alarm means at least one positive passage in a scored human article. Report no-evidence documents separately.

## Inference and decision rules

Freeze each cutoff strictly before test inference. From human calibration passage scores sorted descending use the value at zero-based floor(target × N). Only scores strictly above it are positive. Targets are 1% and 5% passage false positives. Report TP, FP, TN, FN, recall, sample precision, precision at assumed 10% prevalence, F1, balanced accuracy, actual human false alarms and unscored words. Use 1,000 paper-cluster bootstrap replicates with seed 447, conditional on the frozen cutoff. Use Wilson 95% limits as a small-sample check for independent per-document proportions. A degenerate bootstrap with no observed errors does not imply zero risk.

One hundred calibration groups give roughly one observation per 1% tail. Forty matched groups give an exploratory recall margin of about 15 percentage points near 50%. The pilot is scoped to establish feasibility on this CPU. A release study would require independent populations, representative editing conditions, and 95% interval half-widths no greater than 0.5 percentage points at 1% false alarms, 1 point at 5%, and 5 points for recall. Simple independent-binomial planning suggests approximately 1,522, 1,825 and 385 independent examples respectively before clustering or stratification. Require the upper bound to meet the stated false-positive target, independent uncertainty-band validation and external replication. Abstain if evidence is insufficient. No calibration profile is installed in the app.
