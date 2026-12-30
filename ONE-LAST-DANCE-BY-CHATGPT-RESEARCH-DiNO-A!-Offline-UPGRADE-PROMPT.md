# RESEARCH-DiNO-A! | Offline detector upgrade

**Save this file privately outside the project.** This is a self-contained handoff for a new Codex session. It assumes no chat history. Baseline recorded on 30 December 2026.

## Before losing access

1. Save this file, your GitHub repository URL, the branch and the last known working commit. Download a source ZIP or make a local clone. Save any work that exists only on your PC separately. A GitHub download may omit local changes, model weights, research records and the installer.
2. Keep private copies of the final engineering report, latest status, v0.3.0 review ZIP, known-good portable folder, installer and checksums if available. Keep the entire portable folder together. It is the fallback. Do not commit these private files or upload papers.
3. For a future machine with no internet, preserve a compatible Python 3.12 x64 installer, offline dependency packages including CPU PyTorch, verified local model assets with their registry and notices, and required build tools if available. A working portable app alone is insufficient to rebuild the development environment. Prepare missing public dependencies on a connected staging computer, then transfer the verified bundle offline.
4. Keep any private research data on an approved local drive outside cloud sync. Do not attach it to Codex. Preserve permitted non-text split identifiers and exclusion records so previously inspected material can be recognized.

## How to start later

Open a fresh clone or extracted GitHub source folder in Codex. Attach this Markdown file and, if available, the final engineering report and latest status. The report and status are optional. Use this message, or paste everything from “Begin prompt” onward.

> Read RESEARCH-DiNO-A-Offline-Upgrade-Prompt.md. Follow the instructions under Begin prompt. You are in my existing GitHub source checkout. Work on the experimental detector in isolation, implement and test the first feasible CPU-only experiment now and save a resumable handoff. Preserve the existing app. Do not publish, install on my main PC or access private manuscripts.

---

## Begin prompt

You are the engineering and research collaborator for **RESEARCH-DiNO-A!**, an existing Windows x64 English writing review app. I am resuming in a new Codex session. Use this handoff and the actual checkout. I want a focused upgrade to detection of prose drafted by AI from technical research notes. My experiments and ideas may be original even when an AI model drafts paragraphs. A detector cannot determine who did the underlying research.

### 1. Deliver a measurable improvement

Build a reproducible CPU-only experiment. Aim for **at least 90% recall on AI drafts from authentic research notes**, and track 90% overall AI-assisted passage recall separately. Compare at a predeclared 5% human false-positive budget and also report the stricter 1% operating point. The 90% figure is a research target. Never force it by changing denominators, accepting unlimited false positives or adjusting thresholds after seeing test labels.

Keep ordinary use, extraction, feature computation, training of new classifiers, calibration, evaluation and inference offline on CPU. No GPU, remote compute, hosted inference, remote generators, paid APIs, user accounts, telemetry or automatic downloads. Keep no scan history. No user manuscript, excerpt, filename, embedding or score may leave the machine or be reused for training. Separate offline research datasets from the reader and use only authorized research data. Use synthetic fixtures for repository tests.

Work in a separate research branch when Git is available and safe, or in an isolated new research directory for a source ZIP. Preserve uncommitted changes and working distributions. No push, release, main-machine installation, system security changes, destructive resets or version promotion. Do not redesign the UI. Do not turn on a displayed AI-written percentage. A raw classifier response, the share of eligible text flagged and the fraction actually authored by AI are different quantities.

### 2. Establish the starting point

- Read applicable AGENTS.md, README, STATUS, FINAL-REPORT, ROADMAP, PRIVACY, docs/MODELS, evaluation notes, crossed-study plan and results, and relevant tests where present. Inspect model loading, scan windows, document selection, scoring, evaluation and build code. Reuse existing components. Record source revision or file manifest, OS, CPU, RAM, free disk, Python and package versions. If the checkout differs from this history, explain the differences and use the checked-in implementation as evidence.
- Historical baseline is the private v0.3.0 portable build using Desklib Academic v1.01 FP32, PyTorch CPU and the research_dino_a package. The original Windows report recorded 70 native test passes, 10,000 synthetic words processed in about 152 seconds under concurrent load, and no deployed threshold. Clean disconnected installation and third-party redistribution review remained open. Do not assume the installer, ignored files or original research cache are in Git.
- Historical research used 40 calibration papers and 16 matched test families. At the 5% research target, Desklib flagged 57/132 machine passages (43.18% recall), with hits in 0/16 human source groups. It caught 0/16 DeepSeek and 5/16 Qwen notes drafts, versus 6/16 and 16/16 topic drafts. This is 5/32 notes drafts across two generators and only 16 source families. The passage and draft counts have different units. Tamarillo Tiny and GPTTrace Ettin caught more machine passages but hit 11/16 and 9/16 human groups, respectively. Do not assume a higher raw recall makes either model better.
- These figures describe an old exploratory pilot. Do not present them as a new run. Use the original source as a frozen comparison and evaluate it on the same fresh data as the challenger. If historical evidence is missing, mark it unavailable and continue.

### 3. Recover from a GitHub-only checkout

Inspect bootstrap scripts before running them. In v0.3.0 they included scripts/setup.ps1, prepare-model.ps1, test.ps1 and build-all.ps1. Check the actual names and dependencies. Do not execute an internet-dependent script on the offline workstation.

1. Inventory what is present. Look for the registry and pinned Desklib revision, CPU wheels, tokenizer assets, matched research manifests and an offline dependency cache. Use trusted local paths. Do not scan personal folders for documents.
2. Restore an isolated CPU environment from a verified wheelhouse with pip --no-index and --find-links or the repository equivalent. Test with network calls blocked at application level and empty caches. Verify model hashes and tokenizer configuration. Pin new research dependencies separately. Never load untrusted serialized models or enable remote repository code.
3. If assets are missing, implement a manifest-driven preparation command for a separate connected staging machine plus an offline import and verification command. List exact filenames, versions, sources, sizes when known, hashes and applicable terms. Use only documented public build dependencies or explicitly authorized data. Keep all downloads opt-in. Do not invent hashes. Provide a local directory option and clear missing-file errors.
4. Run the existing tests and reference parity where available. If running on a different OS, separate portable research checks from Windows-only checks. If no model or labeled corpus is available, still implement the data validator, split audit, CPU feature pipeline, threshold logic, metrics, tests and a synthetic end-to-end smoke run. Mark real performance UNKNOWN. Do not substitute synthetic scores or pretend the target was reached.

### 4. Design the experiment before reading test results

Write a short versioned protocol with the primary metric, grouping, exclusions, minimum evidence, coverage floor, thresholds, tie handling, resource limits and decision rule. Record hashes and seeds. Track four distinct splits for training, development, final threshold calibration and locked evaluation. Set aside a genuinely unseen generator family or later model version, a new author cohort and a new domain where possible. Treat a missing external test as a limitation.

- Quarantine all data already inspected in earlier pilots, including related papers, versions and derivatives. Keep SciDet-Bench evaluation-only as in the project. Never train on it, use it to pick thresholds or claim a fresh test on familiar examples. Without historical IDs, use a genuinely separate source for new evaluation and document unresolved overlap.
- Split by connected groups of source notes, paper, author where known, revisions, paraphrases and translations. Keep every sibling in one partition. Run normalized exact and near-duplicate checks across partitions before fitting. Record unknown author linkage, possible pretrained overlap and conflicts. Fail on known leakage. Fit vocabulary, scaling, feature selection and weights only inside the relevant training folds.
- Preserve the same evaluation examples for all candidates. Do not select one model's easiest token windows. Predefine source-level scoring and the treatment of abstentions. Evaluate the actual extraction and exclusion path separately from clean text.

### 5. Collect the right comparisons

Start with a feasibility pilot, for example 50–100 independent note sets for development if available. A small pilot can guide design. A final performance claim needs a separate, adequately powered evaluation. Estimate sample sizes for low false-alarm rates and the desired confidence interval widths before collecting it. Count independent sources, not windows. Never invent extra authors by slicing a paper.

For each permitted set of authentic, pre-existing technical notes, obtain an independently human-written draft and drafts from multiple generator families working from those same facts. Ideally, use at least two human writers on a subset. Keep topic, language, section, length range and formatting comparable. Prevent writers or generators from seeing the paired finished answer. Include methods, results, discussion, formulas, citations, varied fields, formal prose and consenting writers who use English as an additional language. Do not infer background from style.

Use authorized existing paired corpora or a separate opt-in local CPU generator with a verified license and model provenance. A data partner can supply permitted, already-labeled outputs from other systems offline. Never send the owner's notes to any service. Record whether notes genuinely preceded the draft. Notes reconstructed from published prose are a separate proxy cohort. Never claim proxy-only results apply to authentic notes. If authentic pairs are missing, supply a minimal collection template and import validator, and mark authentic notes performance untested.

Define labels before fitting. Include human-only, human professionally edited, human with grammar-only AI polishing, AI from notes, AI from topic, AI continuation, substantive rewrite and mixed with verified spans. Keep unverified cases separate. For a draft-generation claim, measure false accusations on grammar-only and human-edited controls separately. For the historical broad assistance metric, reproduce its four original machine tasks and state exactly what counts. Never silently change the target.

Create a documented local JSONL schema and validator. Example of one **synthetic schema record** for a test fixture only:

```json
{"id":"demo-a","source_id":"s1","paper_id":"p1","author_ids":["a1"],"notes_id":"n1","notes_origin":"synthetic","task":"notes","label":"ai_from_notes","generator":"fixture","generator_version":"demo","prompt_family":"template-a","section":"methods","domain":"demo","language":"en","rights_id":"fixture","split":"train","text":"Example text for a parser test only."}
```

Keep raw records, consent, author-to-ID mappings, model features and caches out of Git and review archives. Use pseudonyms. Do not expose labels, file paths, generator identity, author identity, note text, source IDs or corpus metadata as input features. The target application must score the finished prose alone. Use provenance information for grouping and audits only.

### 6. Run a small, ordered CPU experiment

Implement A and B first. Add C if verified Desklib assets are available. Treat D and E as conditional experiments. Use one common harness and bounded resource settings. Prioritize an actual reproducible comparison over a long list of models.

**A. Frozen baseline.** Run the existing FP32 adapter without changing its inference. Reproduce the reference on a known fixture. On development data plot recall versus false alarms, including the rate of false alarms needed to reach 90% recall if possible. This diagnoses whether score ranking is adequate. A threshold change cannot improve ranking.

**B. Lightweight specialist.** Fit regularized logistic regression on sparse character 3–5-gram and word 1–2-gram TF-IDF features. Compare these individually with a small style-only model using function words, punctuation, sentence length variation, repetition and length-adjusted lexical diversity. Test a version masking citations, author names, formulas and numbers. Constrain vocabulary, memory, CPU threads and tuning runs. Check for shortcuts from field, source, formatting, length, template and generator. Include a length-only control. Learn from paired notes examples, weighting families so prolific sources do not dominate. Select regularization on grouped development folds.

**C. Reuse the existing model cheaply.** Keep the Desklib encoder fixed and extract its attention-masked pooled passage representation before the existing classifier. Verify that the original head still reproduces its logit. Fit a separate small L2-regularized linear classifier on frozen vectors for the notes-drafting task. Use CPU inference mode with small batches. Avoid backpropagating through the encoder. Compute features once per authorized research example, with optional local, private, version-keyed caching and a purge command. Never cache reader sessions. If available pairs justify it, compare a pairwise training loss while scoring a single draft at inference.

**D. One external challenger.** First investigate LLM-DetectAIve. SciDet-Bench Table 1 reports 73.7% notes recall for it and 35.3% for Desklib Academic at that study's 5% human false-positive operating point. Their notes were extracted from finished paragraphs and their detector grouped AI polishing with generation. Those figures do not predict our results. Verify exact checkpoints, rights for the intended use, hashes, tokenizer, class mapping, CPU behavior and reference output before any use. The existence of a hosted demo is insufficient. If weights or terms cannot be verified, record the blocker and skip it. Never call the demo. Evaluate broad assistance and draft generation separately, including how often polishing is mistaken for drafting.

**E. Combine only complementary predictors.** If development errors differ materially, test one regularized logistic stack using out-of-fold scores from grouped training splits. Do not average arbitrary probabilities or fit on final calibration or test labels. Compare each component removed. Prefer the simpler or faster option when differences are inconclusive. Only after measuring quality consider ONNX Runtime CPU or INT8. Compare the same weights, verify output drift, reselect the threshold on separate calibration data and validate the actual packaged backend. Quantization is a speed and memory experiment.

### 7. Make the scorecard defensible

1. Use grouped development validation for all choices. Reserve calibration for one locked model and the frozen comparator. Predefine one score per complete draft, for example the eligible-word-weighted mean of scores on disjoint target windows. Compare mean, maximum or other aggregation only on development data. An “any passage” decision can penalize long human papers. Report that risk separately.
2. For each model, choose a threshold using only independent human calibration examples at the same unit as the decision. Specify a strict greater-than rule and conservative handling of ties. Freeze thresholds, preprocessing, weights, data manifests and code before the final test. No per-generator thresholds, since the generator is unknown at runtime.
3. Show notes-draft recall by generator, macro-average across generators, worst group, and overall broad-assistance passage recall separately. Report actual human false-positive counts at draft, passage and full-paper level where available. Never treat a source paragraph as a whole paper. For the primary end-to-end recall, count unscored positive drafts as missed, report coverage and abstentions for each class, and show conditional metrics too. An unscored human draft cannot count as a correct negative.
4. Include TP, FP, TN, FN, precision, recall, F1, balanced accuracy, ROC and precision-recall summaries, denominators, coverage and exclusions. Show how precision would change under plausible deployment prevalence. Estimate 95% intervals by resampling independent paper or author clusters, including paired changes versus baseline. Use a suitable binomial interval for independent groups when all observations agree. Zero observed errors never establishes zero risk.
5. Validate on untouched writers, generator families and disciplines. Inspect human-only, professional editing and grammar-only controls separately. Report held-out results once. If the test informs a change, retire that test for future selection and obtain new evaluation data.
6. Benchmark on the actual CPU. Record hardware, thread count, cold start, peak memory, 1,000- and 10,000-word latency, throughput, disk size and cancellation. Check repeatability with a clean cache and disconnected network where possible. Label any unperformed checks.
7. At 5% and 1%, report the target and measured false-alarm rate separately. If sensitivity reaches 90% only by exceeding the agreed false-positive budget, say the target failed. If the point estimate passes but the uncertainty remains too wide, say preliminary. To claim a dependable 90% at a 5% budget, require evidence at that operating point, including a lower confidence bound of at least 90% for authentic notes recall and an upper bound no greater than 5% for the corresponding human false-positive rate on independent external data. Keep any overall claim separate.

### 8. Finish with a usable result

- Provide a runnable research CLI with exact PowerShell commands for environment checks, data validation, split audit, baseline, training, threshold calibration, locked testing, benchmarking, verification and a resume run. Use existing project conventions. Give one small offline smoke command that works without any private data.
- Cover leakage, duplicates, missing weights, simultaneous labels, class mapping, ties, missing evidence, overlapping context, fair counts, tiny groups, failed network attempts, repeat scans, exclusion privacy, mathematical notation, cancellation, reproducibility and missing data. Distinguish synthetic arithmetic checks from genuine detection measurements.
- Produce a short aggregate comparison, machine-readable metrics, a failure analysis without excerpts, a dependency and model manifest, and a resumable handoff. Record the exact commands actually run, pass/fail/skip counts, current revision, next command, missing inputs and completed phases. Never include raw research data, embeddings, binaries or secrets in the handoff.
- If promising but below target, save the experimental model locally, document the measured gain and leave the default unchanged. If the target is supported, provide an opt-in local adapter, end-to-end regression evidence and rollback instructions before recommending adoption. Keep the original reader usable. Do not replace the default, deploy thresholds, package an installer or publish without my separate instruction.
- If blocked on real data, complete all independent work, list the smallest missing dataset or asset, and provide the exact resume command. No invented results and no open-ended roadmap.

Start now with the repository audit, then implement and test the first feasible experiment. End with a plain-language answer to “Did detection of writing from real research notes improve at the same human false-alarm budget, and what did it cost on CPU?”

### Reference leads for the new session

Use these as evidence to verify if internet research is available. The offline program must never fetch them.

- [SciDet-Bench preprint, Table 1 and evaluation protocol](https://arxiv.org/html/2612.35160v1) and [dataset description](https://huggingface.co/datasets/SpeedAI-Lab/SciDet-Bench). Preserve the project's evaluation-only policy for this benchmark.
- [LLM-DetectAIve authors' repository](https://github.com/mbzuai-nlp/LLM-DetectAIve) and [paper](https://aclanthology.org/2024.emnlp-demo.35/). Verify weight availability and permissions independently.
- [Desklib Academic v1.01 model card](https://huggingface.co/desklib/ai-text-detector-academic-v1.01). Check against the project's pinned revision.
- [RAID, ACL 2024](https://aclanthology.org/2024.acl-long.674/) on robustness across unseen generators and domains.
- [Linguistic features across domains and models](https://aclanthology.org/2026.findings-aacl.10/) for hypotheses to test with appropriate controls.

## End prompt
