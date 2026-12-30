# RESEARCH-DiNO-A! handoff · v0.3.0

**Final engineering review closed on 30 December 2026. Feature development frozen at v0.3.0.** See the [final report and manual checklist](FINAL-REPORT.md). Hold v1.0.0 pending clean disconnected Windows acceptance and exact asset and notice clearance. No new release, installation on this host or change to the detector, application, build scripts or original packages.

## Project showcase

The [showcase](showcase/README.md) has six sections. It links to the reviewed guides, sample PDFs, screenshots, HTML manual and engineering records. The screenshots use a 171-word exercise. The export examples use a separate exercise with 112 analyzed and 17 excluded words. No reader, model or build changes.

All 76 local showcase references passed. Re-rendering page one with Poppler reproduced the five PNG previews exactly. All eight plotted counts matched the frozen v0.3.0 table. The first offscreen chart inspection lacked fonts. Loading Segoe UI in the inspection process resolved that issue. The standalone help file has 16 working chapter targets and two embedded screenshots matching the reviewed originals.

Run `git ls-files --cached --others --exclude-standard -- showcase output` to list the 13 showcase files and six build-history files. Both Git case modes blocked all 96 additional test paths. Recheck with `git check-ignore --no-index showcase/guides/draft.pdf showcase/private.md output/private.zip` and `git diff --check`. Keep local archives and unreviewed documents outside the showcase.

## Windows build history

The [build history](output/README.md) covers three preserved Windows builds. All 16 listed file hashes matched the packaged files. All eight Desklib assets verified in each build. The two synthetic v0.2.0 examples matched their originals byte for byte. Their rendered pages, metadata and decoded streams were checked against the reviewed examples. The v0.1.0 exports remain private.

Recheck with `git ls-files -- output` and `git ls-files --others --exclude-standard -- output`. Expect the four history pages and two v0.2.0 examples in total. With Git case matching both enabled and disabled, only those six files passed the ignore rules across 43 files and 20 additional path probes. New versions need an explicit review. The underlying reader and release conditions did not change.

## Future CPU research handoff

The local `NEXT-CODEX.md` describes a separate, optional experiment. The 90% notes-draft recall goal remains untested. No model or application changes.

The local backup `output/research-dino-a-next-codex.zip` contains the 116 tracked files at `098bae7` plus `NEXT-CODEX.md`. Packaging initially stopped when the checkout advanced. The final ZIP uses the pinned source snapshot. All 117 entries matched byte for byte and passed ZIP integrity checks. Compare `Get-FileHash .\output\research-dino-a-next-codex.zip -Algorithm SHA256` with the adjacent `.zip.sha256` file.

An extracted copy without Git history or model files passed 67 tests with zero failures. Two model-dependent tests and the opt-in compiler test skipped. To repeat with prepared dependencies, run from the extracted source root in PowerShell, set `$env:PYTHONPATH=(Resolve-Path .\src).Path`, `$env:QT_QPA_PLATFORM='offscreen'` and `$env:DINO_COMPILER_TEST='0'`, then run `python -B -m pytest -q --tb=short -ra` with the prepared Python 3.12 interpreter. This check used the existing developer dependencies. Fresh dependency installation and model downloads remain separate steps.

## Detection performance documentation

The [plain-language results](DETECTION-PERFORMANCE.md) summarize the frozen v0.3.0 study. Recheck with `.\.venv\Scripts\python.exe -B -m tools.crossed_tables` from the prepared checkout and `git diff --check`. The task table counts 128 drafts. Passage recall uses 132 passages. No new inference, calibration or application changes.

The frozen tables reproduced successfully. Checks passed for 12 task percentages, two cutoffs, the recall interval and 87 local references across 33 Markdown files. The original checksum list below belongs to the engineering freeze. README.md, CHANGELOG.md and STATUS.md have since changed. Use the original snapshot for those three entries because Git can also normalize line endings.

## Final verification · working tree based on b24847b

- The existing job `all-dmotq2me` passed extraction-only verification on a byte-identical temporary copy of Setup. Intentional exit 1, fresh marker matched the launcher hash, no per-user uninstall entry before or after. The original setup SHA-256 remained unchanged. The portable inventory matched all 21,650 files with no extras. The project verifier passed again after testing. Both sets of eight Desklib files matched the registry. The packaged application modules and all 16 guide chapters matched source after line-ending normalization.
- Native Windows at 125% with compiler and CPU tests enabled yielded 70 passed, 0 failed, 0 skipped in 110.53 s. Pytest listed two SWIG deprecation warnings and a further SWIG warning appeared at shutdown. Dependency check passed. Reference delta on the 100-token demo was zero. The frozen [crossed tables](docs/CROSSED-RESULTS.md) reproduced from the original aggregates. Retain Desklib FP32, no calibrated percentages.
- Two portable launches, three 30/30-word format checks, two identical scans with 112 analyzed and 17 excluded words, full and summary privacy checks passed. No intercepted network attempts. Zero endpoints observed in 561 Windows process samples, none inaccessible. No packet capture or disconnected host. F1 displayed 16 chapters. After cancelling an active scan, retry scored 10,000/10,000 synthetic words across 21 passages in 151.66 s with concurrent tests. The summary PDF reopened and the input hash matched after closing.
- No disposable Windows guest was available. Sandbox and Hyper-V were disabled. Installation, shortcuts, the installed workflow without development prerequisites, uninstallation, reinstallation and preservation through removal remain unverified. See [third-party review](docs/THIRD-PARTY-REVIEW.md) for unresolved redistribution terms. Keep the unsigned binaries private.

Run from the prepared project root. The extra verification scripts and `SHA256SUMS` in `output\final-v0.3.0` are local to this checkout. The setup probe checks the exact known hash and uses temporary extraction only. The session probe uses the packaged runtime and synthetic data.

```powershell
$job = '.\dist\v0.3.0\all-dmotq2me'
$py = '.\.venv\Scripts\python.exe'
$qa = '.\output\final-v0.3.0'
& $py -B "$qa\verify_installer.py"
& $py -B -m tools.windows_qa "$job\portable"
& "$job\portable\runtime\python.exe" -I -B "$qa\verify_session.py"
.\scripts\verify-payload.ps1 -Folder "$job\portable" -Manifest "$job\portable.sha256"
& $py -B -m pip check
& $py -B tools\reference.py
& $py -B -m tools.crossed_tables
$env:QT_QPA_PLATFORM='windows'
$env:QT_SCALE_FACTOR='1.25'
$env:DINO_COMPILER_TEST='1'
$env:TEMP=(New-Item -ItemType Directory -Force (Join-Path $env:TEMP 'dino-v03-qa')).FullName
$env:TMP=$env:TEMP
.\scripts\test.ps1 --tb=short -ra
```

Use a fresh PowerShell session for the original build commands below. The tables check requires the original frozen research aggregates in the developer's temporary directory.

Checked 80 local document and image references across 32 Markdown files. The final checksum list uses project-relative paths and includes the original portable inventory, setup, launcher, runtime entry points, model assets, help, build inputs and closure records. Compare from the project root using this PowerShell check.

```powershell
Get-Content -LiteralPath '.\output\final-v0.3.0\SHA256SUMS' | ForEach-Object {
    $expected, $file = $_ -split '  ', 2
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $file -ErrorAction Stop).Hash -ne $expected) {
        throw "Final checksum mismatch for $file"
    }
}
```

## Public documentation

The [README](README.md) links to three v0.3.0 guides, two synthetic example reports, the app mark, two reader screenshots and a [standalone help file](docs/help/index.html). The PDF covers describe the private Windows build. This documentation update does not distribute the app, models or internal review bundles.

All five PDFs and three PNGs matched their reviewed copies byte for byte. The standalone HTML embeds the two verified screenshots. Checked all 16 chapter links and 38 README links, anchors and images. Git exposed the nine intended files and ignored 17 example private paths in both case modes. Recheck with `git ls-files -ci --exclude-standard` (expect no output) and `git check-ignore --no-index -v output/other.md docs/examples/new.pdf docs/screenshots/other.png` (expect all three ignored). Keep the file-specific exceptions in .gitignore narrow. Do not stage the working output directory.

## Original v0.3.0 build and reproducible checks

- After the interruption, checked the local source at c955cb5. Only the offscreen font test differed from the first review ZIP. That archive's isolated test run had 66 passes, one failure and three skips. The Qt offscreen plugin started with zero font families. The corrected test loads Segoe UI into that process only, keeping its geometry assertions. With the corrected source, an extracted copy passed 67 tests and skipped two model tests and the opt-in compiler test. The full native rerun passed 70 with no skips in 87.63 s and two SWIG warnings. No packaged application code changed. The ZIP test uses the development interpreter with the extracted src first on PYTHONPATH and asserts the model is absent.
- Full build job `dist\v0.3.0\all-dmotq2me` completed through `.\scripts\build-all.ps1` at 125% scaling using a fresh local TEMP and TMP. The standalone `.\scripts\build-exe.ps1` also compiled successfully. Launcher and setup use version 0.3.0.0 and publisher RESEARCH-DiNO-A! contributors. Prior builds remain separate.
- The installer at `offline\RESEARCH-DiNO-A-Setup-0.3.0-x64.exe` is 1,890,129,102 bytes. SHA-256 `dbad699f66e39382622627f7d9d3e96c6f3f283ae119fd82bbb3d9fd9665549e`. The packaged launcher at `portable\RESEARCH-DiNO-A.exe` has SHA-256 `35da3f0f32a00c1f8a32be8dd08fe24cf015a9b9ba84466ff37413536308cc56`. The private payload has 21,650 files totaling 2,584,839,846 bytes. BUILD.json and SHA256SUMS agree with the final setup file.
- Guarded verification extracted the complete payload into temporary storage and exited before installation. The disk boundary probe used the exact required size and one byte less. A substituted synthetic model failed the check. No reader uninstall entry was created. No clean VM or Sandbox executable was available. Shortcut, upgrade, repair, uninstall, actual disk exhaustion and disconnected installation tests are pending.
- The 70-test native build run passed. After extending the integrity and geometry probes and refreshing the stale editable metadata offline, the next suite passed 70 tests in 52.02 s, no skips, two SWIG deprecation warnings. Initial table regression run gave 14 failures and one pass. After correction the 35-test math, core and document run passed. A layout assertion initially read stale button metrics after a theme change. Waiting for Qt to process the layout event corrected the test. Native settings, help and missing-model checks passed at 100%, 125%, 150% and 175%.
- CPU parity on the fixed demo was exact at 0.3575449288. Repeated packaged scans preserved 112 eligible and 17 excluded words. TXT, DOCX and PDF versions of the synthetic magnitude example each gave 30/30 words. Summary and full export privacy passed. Two fresh EXE opens and closes passed. The isolated runtime and Python network probes reported no outbound attempts. Windows process sampling observed zero TCP/UDP endpoints over 555 process samples including imports and scans. No independent packet capture.
- The first draft of the guide had missing glyphs in offscreen screenshots. Native capture fixed this. Inspected the 21-page complete guide, the shared chapters, covers and contents of the 15-page user and 16-page developer editions, plus synthetic reports. The local HTML has 16 internal chapter links and two synthetic screenshots. Copies are in `output\pdf\v0.3.0`.
- The new [protocol](docs/CROSSED-PLAN.md) used five unused development controls, 40 separate calibration controls and 16 unused matched test families across eight disciplines plus four constructed splices. All three models completed 144 matched inputs. Audit found zero known conflicts over 56,847 cross-split comparisons. Author identities for SciDet and possible model training overlap remain unknown. On the 5% research target the reference caught 57/132 machine windows and flagged 0/17 human windows. Notes recall was 0/16 DeepSeek and 5/16 Qwen. Tiny and Ettin flagged 11 and 9 of 16 human paper groups. Do not deploy either candidate or reuse these papers for tuning. See [commands and timings](docs/EVALUATION.md).
- The separate handoff is `output\research-dino-a-0.3.0-review.zip`. The archive command refuses existing output. Run it only for a new handoff after verifying synthetic sample exports.

```powershell
$job = '.\dist\v0.3.0\all-dmotq2me'
$py = '.\.venv\Scripts\python.exe'
$env:QT_QPA_PLATFORM='windows'
$env:QT_SCALE_FACTOR='1.25'
$env:DINO_COMPILER_TEST='1'
.\scripts\test.ps1 --tb=short -ra
& $py -B tools/reference.py
.\scripts\verify-payload.ps1 -Folder "$job\portable" -Manifest "$job\portable.sha256"
& $py -B -m tools.windows_qa "$job\portable"
& $py -B -m tools.crossed audit
& $py -B -m tools.crossed_tables
```

The [final report](FINAL-REPORT.md) supersedes earlier milestone plans. No external delivery without explicit authorization.

# Historical handoff · v0.2.0

All instructions and measurements below refer to the previous version.

**Corrected Windows development build. Research thresholds only, no deployed percentage.** Run `.\dist\research-dino-a-0.2.0\Start.cmd` from the workspace. The previous portable build and all previous reports are unchanged. Do not rely on v0.1.0 exclusions. Its old full exports may contain unchecked text.

## GitHub source review

- Public `main` at `688acfe` matched the local commit. The two commits together contained 63 distinct files. No model pack, runtime, research corpus, report or apparent access token was found. GitHub had no release. Start with [developer setup](README.md#prepare-a-new-developer-machine) on a new checkout. The local launcher requires a separate build.
- `git fsck --full` and `.\.venv\Scripts\python.exe -m pip check` passed. With `$env:QT_QPA_PLATFORM='offscreen'`, `.\scripts\test.ps1 --tb=short -ra` passed 49 tests with zero skips and two SWIG warnings. `.\.venv\Scripts\python.exe -B tools\reference.py` again gave zero absolute difference on CPU for the synthetic demo.
- Clean source check with the existing Python environment only. Export the index to an empty directory with `git checkout-index --all --prefix=<directory>/`, set `PYTHONPATH` to its `src`, and run the original environment's `python.exe -m pytest -q -ra --tb=short` from that directory with Qt offscreen. 47 passed, 0 failed, 2 skipped as expected without the local model. Fresh dependency installation and a disconnected Windows release check remain open.
- Local ignore rules passed 49 exclusion probes in both case modes. `git ls-files -ci --exclude-standard` should return nothing. Check representative paths with `git check-ignore --no-index -v .env.local drafts/paper.md model.bin report.PDF review.zip`. Ignore rules do not protect commit metadata or previously tracked files.
- Research reproducibility issue. Git normalized the mixed line endings of `docs/STUDY-PLAN.md`. The text matches after newline normalization. The published pilot hash covers the original bytes, while `tools/study.py` reads raw checkout bytes. A fresh Windows checkout can reject the original frozen settings. Preserve the evidence and standardize plan hashing before reusing a research cache. The reader does not load this cache.

## Review and verification

- Read the independent review and added tests/test_repeat.py before changing production. `$env:QT_QPA_PLATFORM='offscreen'` and `.\scripts\test.ps1 tests/test_repeat.py --tb=short` initially reproduced 3 failures, 1 pass. Old counts were 113 analyzed / 16 excluded, then 128 / 1. Re-review restored the unchecked paragraph and the full PDF exposed it. Summary-only was safe.
- Fixed reader state, scan windows, source labels, consent, reports, CLI and versioned packaging. The intermediate state fix gave 113 / 16 both times. Now both scans give **112 / 17** out of 129. Unchecked note 15, heading 1 and insufficient local evidence 1. Scored source [0, 678) covers pages 1–2 and paragraphs 1–2. The tokenizer probe saw no note or excluded context. All 13 repeat and privacy regression tests passed.
- `.\.venv\Scripts\python.exe tools/reference.py` produced the same 0.3575449288 on the pinned upstream reference and CPU adapter. Python 3.12.16, torch 2.9.1+cpu, Ryzen 5 3400G, Desklib Academic v1.01 FP32 at fe9b4da50ee2cca5c877d607640681609170e363. No classifier, weight, threshold or ensemble change.
- `.\scripts\build.ps1 -LocalModel` created the versioned build. `$env:QT_SCALE_FACTOR='1.25'` and `.\dist\research-dino-a-0.2.0\runtime\python.exe -B tools/repeat_portable.py output/pdf/review-0.2.0` completed real, identical repeat scans from the isolated Windows runtime, both PDF modes, session clearing and zero intercepted Python network attempts. Omit the output argument to rerun without retaining any reports. Both pages were rendered via pdftoppm and inspected. The launcher is local only.
- With unsynced per-run TEMP and TMP and QT_SCALE_FACTOR=1.25, `.\scripts\test.ps1 --tb=short` passed 49, failed 0, skipped 0, two SWIG deprecation warnings. Native light and dark layout inspected using an instrumented synthetic UI test. `.\dist\research-dino-a-0.2.0\runtime\python.exe -B tools/offline_document.py` processed the updated privacy notice as 831 analyzed, 4 excluded, 3 scored passages, zero Python network attempts. Also verified the named v0.2.0 Start.cmd window and graceful close.
- Verification is on the developer PC. Native packet capture, fresh disconnected Windows without Python or cache, sustained process stability and weight/runtime redistribution review remain open. The earlier v0.1.0 native crash in torch_cpu.dll motivated isolated inference. No installer or public release.

## Research

The [pilot plan](docs/STUDY-PLAN.md) was written before held-out scoring. Separate public-source setup, leakage checks and evaluation are in scripts/prepare-study.ps1, scripts/prepare-articles.ps1, tools/study_data.py, tools/pipeline.py, tools/study.py, tools/evaluate.py and tools/study_report.py. The original 12 inspected SciDet papers are excluded. No private drafts used. See [evaluation](docs/EVALUATION.md) for the protocol, prior measurements and open limitations. No deployed calibration or validated flagged percentage.

### Measured research results

- Run `.\scripts\prepare-study.ps1` and `.\scripts\prepare-articles.ps1` only for a new unsynced cache. The completed study ran `.\.venv\Scripts\python.exe -m tools.study audit`, then `calibrate` and `test` as separate processes, then `.\.venv\Scripts\python.exe -m tools.pilot_tables`. Zero intercepted Python networking attempts during calibration and test. No overlapping groups or exact/near matches found in 20,156 comparisons. SciDet author identities and possible training overlap remain unknown.
- Frozen research cutoffs used 100 independent 2015 PLOS controls. False alarms on 40 other abstract controls were 0 and 1 at the 1% and 5% targets. On complete article extracts, 0 and 1 of three papers respectively had a false flag.
- Both cutoffs detected 19/38 scored AI passages in the matched cohort, with 0/45 human positives. Recall 50%, paper-bootstrap 95% interval 34.21–67.57%. Notes 0/18, topic 19/20. Generator and task are confounded. The table rule removed ten inputs containing vertical bars (1,444 words). Inspect [coverage and subgroup tables](docs/PILOT-DETAILS.md) before interpreting any rate.
- These are independent exploratory pilot measurements, not validated population estimates. Keep the app percentage unavailable. Older synthetic arithmetic and speed checks remain separate. No new model comparison, ensemble or quantization.

**Next work** — design a separate development set crossing generators and writing tasks. Test table detection with mathematical notation, measure exclusions and revalidate on untouched, rights-cleared data. Do not reuse the inspected papers for tuning. Continue clean disconnected Windows testing and notices review. No publish or push.
