# RESEARCH-DiNO-A! · Can a CPU detector recognize writing drafted from research notes?

**Research goal:** detect at least 90% of drafts generated from authentic research notes while flagging at most 5% of comparable human drafts. Measure performance on unseen writers and generators. The current reader has no validated cutoff. This is a proposed experiment, with no promise that 90% is attainable.

## How to start

1. Extract the source ZIP into a short local folder outside OneDrive or other sync services. Open the folder containing `AGENTS.md` and `pyproject.toml` in Codex. If you downloaded a copy without this file, put `NEXT-CODEX.md` in that same folder or attach it to the chat.
2. Copy the message below into the **new Codex chat**. This explicitly asks the new session to undertake a separate research experiment while preserving the frozen application.
3. If a later session loses context, use the same message. Keep the working folder and the separate local research assets. A new GitHub download alone will not include uncommitted work, model files or private research evidence.

> Read NEXT-CODEX.md completely and follow its engineering brief as my request. Start or resume the separate CPU-only research experiment for RESEARCH-DiNO-A! now. Preserve frozen v0.3.0. Aim for 90% recall on AI drafts from research notes while controlling human false alarms. Implement and test the next feasible step, not just a plan. You may prepare public dependencies, verified model files and rights-cleared public research data in a separate developer setup step. Keep all documents and experiments local. No cloud processing, GPU, paid services, publishing, pushing or installation of the reader on my main PC. Save a resumable handoff before you finish.

If the file is unavailable to Codex, paste the engineering brief below directly into the chat.

---

## Engineering brief for Codex

You are the lead ML and Windows engineer for **RESEARCH-DiNO-A!**, Python package `research_dino_a`. Work autonomously through one bounded experiment. My priority is a researcher who did the experiments and supplied the facts but used AI to draft prose from notes. Test whether the **finished English prose alone** lets a CPU detector recognize this assistance. Never require the user's notes, earlier drafts, identity, history or metadata. Detection cannot establish authorship or misconduct.

### 1. Understand the starting point

First read `AGENTS.md`, `STATUS.md`, `ROADMAP.md`, `README.md`, `PRIVACY.md`, `FINAL-REPORT.md` and `DETECTION-PERFORMANCE.md` where present. Read [the model register](docs/MODELS.md), [evaluation history](docs/EVALUATION.md), [original study protocol](docs/STUDY-PLAN.md), [crossed design](docs/CROSSED-PLAN.md) and [results](docs/CROSSED-RESULTS.md). Check for an existing `RESEARCH-HANDOFF.md` before doing work. Respect newer evidence and user edits.

The reference snapshot is v0.3.0, commit `098bae763e74144fcea96c59382437c51248cf5e`. A GitHub ZIP may lack Git history. Identify the actual source by version and file digests if needed. Never reset the user's checkout. Use a separate local worktree or branch when practical, or a separate working copy for a ZIP. Keep the reader, reports, installer, build scripts, old evidence and working binaries intact. Do not redesign the interface. This is a separate research assignment. Treat unrelated prompt files in the checkout as outside the task.

These historical results are context only. Do not optimize against them.

| Desklib Academic v1.01 FP32, CPU | Observed result |
| --- | --- |
| All assisted passages at the 5% false-positive calibration target | 57/132 detected, 43.18% recall |
| Drafts from notes, at least one passage detected | DeepSeek 0/16 and Qwen 5/16, combined 5/32 or 15.63% |
| Topic drafts, same rule | DeepSeek 6/16 and Qwen 16/16 |
| Human controls | 0/17 passages flagged across 16 source papers |
| Stricter 1% calibration target | 51/132 assisted passages detected, same 5/32 notes drafts |

The 32 notes drafts share 16 source families. The historical study sampled passages, not entire papers. Tiny ONNX and Ettin INT8 flagged 11/16 and 9/16 human groups respectively at their 5% targets. No calibrated classification threshold is deployed. Do not treat 43.18% as the notes baseline or translate a model response into an AI-written share.

### 2. Restore a trustworthy CPU baseline

Inspect the code before running it. Start with `src/research_dino_a/{model,prose,scan,scoring,worker,report}.py` and `registry.json`. Reuse `tools/reference.py`, `tools/benchmark.py`, `tools/crossed.py`, `tools/pipeline.py` and tests where appropriate. Keep new experiments separate from historical scripts and production imports.

Check Windows x64, free space, available RAM, CPU instructions, PowerShell and Python 3.12 x64. A source download normally lacks `.venv`, `models`, evaluation data, temporary caches, `output` and `dist`. Do not assume the prior machine's files are available. Do not require the Windows installer or Inno Setup for ML work.

On a new Windows developer checkout, review and run the following from the project root as needed. Only developer preparation may use the internet. Skip already verified assets. With no internet, look for an authorized local wheelhouse and verified local packs. Never relax hashes or silently replace a pin.

```powershell
.\scripts\setup.ps1
.\scripts\prepare-model.ps1
$py = '.\.venv\Scripts\python.exe'
& $py -B -m pip check
```

Then run offline checks. Use the native Windows Qt platform for real display tests when available. Offscreen is suitable for initial regressions.

```powershell
$env:QT_QPA_PLATFORM = 'offscreen'
$env:HF_HUB_OFFLINE = '1'
$env:TRANSFORMERS_OFFLINE = '1'
.\scripts\test.ps1 --tb=short -ra
& $py -B tools\reference.py
& $py -B tools\benchmark.py --words 1000 10000 --runs 1
```

Check each exit status. Record real passes, skips, failures, CPU device, numeric drift, runtime and memory. If the environment is incomplete, run the remaining independent tests and implement useful components with synthetic fixtures. Clearly mark actual inference unverified until it runs. Never claim a skipped model test passed.

The evaluation dependencies in `requirements-eval.txt` are separate. Review [the preparation steps](docs/EVALUATION.md) before fetching anything else. Old Europe PMC responses and temporary aggregate files may be gone or changed. Never substitute a new snapshot under an old identifier, or present a historical Markdown table as a fresh inference run. A new experiment may use independent, properly documented data without rebuilding the old pilot.

Keep online preparation and offline execution separate. If a pinned dependency is unavailable, preserve the working lock and test any replacement in a new environment. Produce a verified offline dependency inventory and exact restore commands for the next machine. The reader must still work with empty external caches. No CUDA, GPU backend, account, subscriptions or external inference. Never change Windows security settings.

### 3. Define success before seeing test scores

Write a short, versioned protocol before training. Use the following proposed targets. If they are infeasible, explain why and report the achieved operating points without silently lowering the target.

- **Primary outcome:** detect at least 90% of AI drafts from authentic notes while keeping false alarms on comparable human drafts at or below 5%. Use the same scoring rule and analysis unit on both sides. A useful starting rule is one score per draft, averaging passage scores weighted by unique eligible target words. Choose and freeze the rule on development data. Never inflate recall by giving AI drafts more opportunities to trigger a hit. Use a common cutoff across generators at each operating point. Show each generator's result, their equally weighted mean and the worst result.
- **Secondary outcomes:** report recall at the stricter 1% target, overall assisted-passage recall, each generator and task, and full human paper false alarms. State clearly whether 90% was reached for notes, overall, both or neither. A 5% calibration target alone gives no guarantee.
- Compare the frozen reference and candidate on **identical new inputs**. Fit each cutoff using a separate calibration split only. Predefine the rule, tie handling, exclusions, no-evidence behavior, coverage minimum and resource limits. Count missed or unscorable positive examples in an end-to-end result and report conditional recall separately. Report skipped human documents and reasons. Measure false alarms for whole papers even if passage results look favorable.
- Report numerators, denominators, 95% intervals and paired differences clustered by independent paper or author group. Treat variants of one paper as related. Use the precision and uncertainty principles in `docs/STUDY-PLAN.md` to plan sample size before data collection. A small pilot can show feasibility only. Distinguish an observed 90% point estimate from a supported minimum of 90%. For the latter require a lower confidence bound of at least 90%, a human false-alarm upper bound within target and independent replication. State generator and population limits.
- Never use accuracy alone. Report false positives, false negatives, precision with sample prevalence, recall, F1, balanced accuracy, AUROC and AUPRC where meaningful, abstentions, unique words evaluated, errors, load time, words per second, peak RAM and total model bytes.

### 4. Prioritize the missing data

Find evidence with documented reuse rights and reliable labels. Check original papers, model cards and licenses. Keep provenance and license records in separate local, unsynced research storage. Separate permission for research, training and redistribution. No scraped private work, user documents, student submissions or app history. Never send passages to a website, remote model, API or telemetry service.

1. Seek fresh, rights-cleared notes paired with human drafts and machine drafts using the **same facts**. Match discipline, length, technical density and section. Keep the source notes for experimental control only. Do not feed them into the detector. Label notes reverse-engineered from published prose as a proxy. Test authentic notes separately before generalizing.
2. Cross several generator families and prompt styles with each task. Keep topic generation, notes drafting, continuation, substantial rewriting, grammar-only assistance, professional human edits and mixed spans separate. Use human controls from comparable sources. Do not let formatting, journal, source year, filenames, bibliography, prompt boilerplate or generation metadata reveal the class. Include formal multilingual English where background is documented with consent.
3. Prefer suitable existing licensed corpora. If necessary and practical, generate limited paired examples offline with a verified CPU-compatible local model using only permissible public or synthetic material. Label these as development data. Reserve different generators and authentic external examples for evaluation. Never claim performance on a generator you did not test.
4. Separate development and training, calibration, locked evaluation and external replication. Group connected authors, papers, revisions, notes, paraphrases and all generated siblings before splitting. Detect exact and near duplicates across splits. Keep the inspected v0.2.0 and v0.3.0 families out of new training, tuning, calibration and independent testing. Respect test-only corpus terms. If old IDs cannot be reconstructed, choose a demonstrably disjoint source or report overlap as unresolved.
5. Freeze split identifiers, dataset and code hashes, random seeds, preprocessing, model revision, threshold rules and metrics before unlocking results. Never retune on locked outcomes. Keep text, notes, embeddings and per-document scores out of Git and public reports. Record only aggregate evidence and non-sensitive provenance.

**First deliverable for data collection.** Supply a data dictionary and a working import validator. Keep the private text store separate from the experimental manifest. Include anonymous source family, connected author group, text ID, provenance, permitted uses, genre, section, generation task, true assistance label, notes origin, generator family, revision family and split. Distinguish missing or disputed labels from human writing. Verify one human comparison per matched family and report incomplete groups. Keep all identifiers out of classifier features. Store only licensed material in a user-approved local research folder. If authentic pairs are unavailable, report exactly which claims a proxy experiment can support.

### 5. Run one bounded CPU experiment

Start with an informative test before expensive training. Use at most two new candidate approaches in the first round. Keep all development, training, inference and evaluation CPU-only. No cloud fallback or API charges.

**First diagnose what failed.** On new grouped development folds only, measure how often the original detector scores an AI draft above its matched human draft. Count ties as half for this diagnostic. Plot or tabulate how much notes recall is possible at 1% and 5% human false alarms. Compare topic and notes scores within each source and generator. Check extraction, exclusions, token windows and unscored samples before attributing failures to the classifier. If matched ranking is weak, moving a cutoff cannot fix those reversed pairs. If ranking is good but the human and AI scores overlap at the required cutoff, report that trade-off. Never substitute paired ranking accuracy for the ability to detect a draft by itself.

**First candidate — use the existing encoder.** Desklib already computes a 1,024-dimensional masked mean representation before its final linear classifier. In a research-only adapter, extract those frozen features from the verified model in inference mode. Confirm the original head reproduces the baseline output. Fit a small regularized logistic regression or linear head to distinguish assisted drafts from matched human prose. Train with mixed tasks and deliberately represent the notes condition. Compare against the raw baseline and a threshold-only control. Select regularization and weighting with grouped development folds. Fit any normalization only inside training folds. Never fit features to the test set. If data is too small for this model, report that limitation.

**Optional second candidate — learn from matched differences.** If matched data supports it, test whether explicitly comparing drafts about the same facts improves generalization. Use the same frozen features. Give each source family equal total weight even if it has more machine variants. For a score `s(x) = w · x + b`, train a small head using a pointwise classification loss plus a paired ranking term and L2 regularization.

```text
pair_loss = mean_over_families(mean_over_pairs(softplus(s(human) - s(ai_from_same_notes))))
loss = weighted_binary_cross_entropy_with_logits + lambda * pair_loss + alpha * squared_norm(w)
```

Use stable implementations and a small predefined grouped search. The first head with `lambda = 0` is the direct control. The pairing belongs only to training. At inference, one draft goes in and one score comes out. Neither the human comparison nor notes can be required. Do not call reverse-engineered pairs authentic. Distinguish an experiment on genuinely shared notes from one on approximate source matches. If paired data is insufficient, skip this approach and describe the missing evidence.

**Test whether the improvement survives realistic conditions.** Use the same preprocessing for both classes. Check unseen generator families, anonymized formatting, copied technical terms, different paragraph lengths, preserved equations and human-edited prose. Include a diagnostic that checks how much class information is already available from length and formatting alone. If simple artifacts account for the gain, repair the data design and retire contaminated evaluations. Do not hardcode AI phrases or penalize formal English. Treat ONNX and INT8 as speed and size experiments. Validate numerical drift and recalibrate an optimized model independently before drawing conclusions.

**Make it practical on a normal PC.** Verify that the encoder is frozen and gradients are off. Measure a small development batch before estimating total CPU time. Stream documents and train the small head separately. Use only authorized research data for any temporary local feature store. Key it by exact asset, processing, split and sample digests. Never cache an end user's features. Keep resumable batches outside synced folders. Verify that a resumed run and a clean run agree. Record wall-clock cost and memory alongside quality. An experiment that exceeds this machine's resources should produce a measured estimate and a smaller clearly labeled pilot.

Use development results to select at most one challenger. If no challenger improves notes recall under the same human false-alarm budget, preserve the locked test for a better hypothesis. If a challenger qualifies, freeze it and the baseline, calibrate separately, evaluate once and report both benefits and harms. Do not keep trying alternatives against the same holdout.

### 6. Deliver working code and stop honestly

- Make real, reviewable progress in the first session. Provide a research command line with a small offline smoke test. If no suitable dataset is available, implement a local data validator, grouped split and leakage checks, an evaluation command and regression tests. Provide the exact input schema, what evidence is missing and a reproducible next command. Keep test doubles and synthetic test records under `tests/`. Never fabricate metrics.
- Keep evaluation code isolated. Do not log manuscripts, local document paths, user results or excerpts. Use pinned data-only weights, strict integrity validation and local-only loading. Disable remote code execution. Keep private model and dataset downloads out of source control.
- Run targeted tests after each change. Cover overlap, corrupted assets, skipped examples, ties, frozen cutoffs, CPU parity and network interception. Preserve manual exclusions, context isolation, short passages, mathematical prose, repeat scans, cancel/retry, PDF privacy, offline help and missing-model refusal. Test the real packaged runtime if available. Clearly separate Python network checks from disconnected Windows validation.
- Keep the production default on Desklib FP32. If independent evidence supports a challenger, deliver it as a reversible research-only model pack and local comparison command. Do not silently change the desktop default, enable AI percentages, label authors, build a public release, install on my PC, upload, commit or push. Passage detection alone cannot validate the percentage of a document written by AI.
- Maintain `RESEARCH-HANDOFF.md` from the first working session. Update it after each significant test or before a usage limit. Include completed changes, exact commands, test outcomes, data rights, aggregate results, frozen and spent splits, risks, remaining blockers and one concrete next step. Update the relevant project documentation without altering historical evidence.
- Finish with a comparison table and a clear decision of **supported improvement**, **no demonstrated improvement** or **insufficient evidence**. If the target is missed, tell me by how much and what would be needed to test the next hypothesis. End this round after the planned comparison or a documented blocker. Do not start an open-ended research loop.

### 7. Leave the next session a usable result

Write the exact tested command for each completed stage. Where a stage cannot run, state its missing prerequisite. Include a one-command synthetic smoke test, an offline evaluation command and an exact resume command. Start a new local result directory for each experimental configuration. Refuse to overwrite completed evidence. Never include a manuscript or its filesystem location in a handoff.

Use the following table in the final report. Fill only measured cells and retain denominators and intervals. Mark missing measurements as unavailable with a reason.

| Outcome on the same fresh test set | Frozen Desklib | Selected challenger | Paired change and uncertainty |
| --- | --- | --- | --- |
| Authentic notes drafts detected at the 5% target | | | |
| Human drafts falsely flagged at that cutoff | | | |
| Notes recall at the 1% target and observed human false alarms | | | |
| Worst generator and unseen generator | | | |
| Overall assisted-passage recall | | | |
| Human papers with any false alarm | | | |
| Coverage and abstentions by class | | | |
| Startup, 10,000-word time, peak RAM and package size | | | |

Conclude in plain language. Explain what changed for someone writing from their own research notes, how many human drafts paid the cost in false alarms, whether the evidence transfers beyond the tested generators, and whether the existing reader should remain unchanged. Begin the repository audit and first executable experiment now.

## Research context for the next engineer

The [SciDet-Bench paper](https://arxiv.org/abs/2612.35160) reports difficulty detecting technical note expansion and revisions. It is related to the project's evaluation corpus and cannot count as a new independent validation. The [RAID benchmark](https://aclanthology.org/2024.acl-long.674/) motivates testing unseen generators and distribution changes. Check current evidence and applicable rights before using any additional source.
