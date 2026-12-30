# RESEARCH-DiNO-A! v0.3.0 development report

Historical build record. The [final engineering report](../FINAL-REPORT.md) supersedes the proposed next milestone below.

Private Windows engineering build based on 019d8a9. No commit, push, public release or installation of the reader on this host. The earlier portable folders and v0.2.0 archive remain in place.

## 1. Implemented features

A windowed x64 Windows executable starts the isolated Python runtime. A single Inno Setup wizard includes the launcher, reader, dependencies, verified private model and local help. The setup definition targets a standard Windows account, sets the version and publisher, offers desktop and Start menu shortcuts, registers an uninstaller and offers an optional launch. The default version-specific directory supports side-by-side builds. Setup rejects an existing destination, excessive path length and insufficient space. The runtime keeps the earlier Start.cmd fallback.

The reader adds an original app mark, light and dark controls, Paste, session settings, word and character counts, offline help and a scrollable layout. Settings and choices stay in memory. It preserves cancellation, selections, local model choice, disjoint counts, full and summary PDF privacy and unavailable percentages.

## 2. Corrected behavior

The previous rule dropped whole paragraphs with three or more vertical bars. Separate synthetic development cases first reproduced 14 failures out of 15. The parser now looks for column structure, framed table rows, alignment rules and grouped tabs. It preserves structural Word table exclusions. A selection still overrides automatic choices. The packaged CPU evaluated 30/30 sample words in TXT, DOCX and PDF. This does not establish perfect table detection.

New research bindings normalize line endings before hashing. The original mixed-line-ending protocol and v0.2.0 evidence have not been rewritten. The previous local editable installation identified itself as 0.1.0. The environment was refreshed offline and now reports 0.3.0.

## 3. Implementation map

| Change | Main files |
| --- | --- |
| Packaging | BUILD-WINDOWS.cmd, windows/Launcher.cs, windows/Setup.iss, scripts/build-*.ps1, prepare-compiler.ps1 and verify-payload.ps1 |
| Driver and runtime | tools/build_windows.py, portable.py, branding.py, windows_qa.py, repeat_portable.py, verify_runtime.py |
| Interface and identity | src/research_dino_a/desktop.py, __init__.py, pyproject.toml |
| Eligibility | src/research_dino_a/prose.py and tests/test_mathematical_prose.py |
| Research | tools/study_data.py, crossed.py, crossed_tables.py, tests/test_crossed.py and docs/CROSSED-*.md |
| Documentation | Root project notes, docs/01 through 16, V03-PLAN, MODELS, EVALUATION, THIRD-PARTY-REVIEW, tools/guides.py and capture.py |
| Verification | tests/test_build_windows.py, test_preferences.py, tools/review_bundle.py and .gitignore |

## 4 through 7. Local deliverables

Paths below start at the project root. Job `dist\v0.3.0\all-dmotq2me` contains the following.

| Item | Location inside the job |
| --- | --- |
| Installer | offline\RESEARCH-DiNO-A-Setup-0.3.0-x64.exe |
| Launcher | portable\RESEARCH-DiNO-A.exe |
| Portable distribution | entire portable folder, including runtime, models, help and Start.cmd |
| Uninstaller | created by Setup on successful installation, not a separate portable tool |
| Documentation | guides, guides\help\index.html, three PDF guides and 16 chapters |
| Integrity | BUILD.json, offline\SHA256SUMS and portable.sha256 |
| Synthetic examples | samples\full.pdf and samples\summary.pdf |

The setup executable is 1,890,129,102 bytes. The portable payload is 2,584,839,846 bytes in 21,650 files. This is the sum of staged file lengths. Actual disk allocation and an installed uninstaller cost more. A real installation size was not measured.

Setup SHA-256 `DBAD699F66E39382622627F7D9D3E96C6F3F283AE119FD82BBB3D9FD9665549E`.

Copies of the three guides, screenshots, local HTML and samples are in `output\pdf\v0.3.0`. The separate review archive is `output\research-dino-a-0.3.0-review.zip`. It excludes setup, launcher, model weights, virtual environments, private documents and research data.

## 8 through 10. Launch and build

Use PowerShell from the project root. The native command opens the reader. Close it before changing builds.

`$job = '.\dist\v0.3.0\all-dmotq2me'`

`& "$job\portable\RESEARCH-DiNO-A.exe"`

For a new job, choose one command. Rebuilds generate different directory suffixes. Each complete job contains a machine-readable summary. The procedure is repeatable, with no promise of byte-identical Windows executables or PDF timestamps.

| Task | Command |
| --- | --- |
| Launcher only | `.\scripts\build-exe.ps1` |
| Complete portable folder | `.\scripts\build-portable.ps1` |
| Installer including portable | `.\scripts\build-installer.ps1` |
| Full private build | `.\scripts\build-all.ps1` |
| Double-click equivalent | `BUILD-WINDOWS.cmd` |
| Check the original payload | `.\scripts\verify-payload.ps1 -Folder "$job\portable" -Manifest "$job\portable.sha256"` |
| Observe launched processes | `.\.venv\Scripts\python.exe -B -m tools.windows_qa "$job\portable"` |
| Review package | `.\.venv\Scripts\python.exe -B -m tools.review_bundle $job` |

The launcher-only and full build commands ran here. The portable-only and installer-only PowerShell wrappers share the tested driver and were syntax-checked. The interactive batch file was not double-clicked. The compiler preparation ran with a verified archive. Existing Python and model files were reused. The fresh internet setup steps and new operating system installation were not repeated. See chapters 4 to 6.

## 11. Quality checks

The first review ZIP preceded the headless font test fix. Its isolated check had one geometry failure. Loading the actual Windows UI font in the test process fixed the problem without relaxing the assertion or changing the application. The corrected review source passed 67 tests using the existing Python environment. Two tests require the omitted model and one requires compiler integration, so those three skipped. The native suite with those resources passed all 70 again. The installer, launcher and all three guides still match the verified build.

The full native Windows build run passed 70 tests, zero failures and zero skips, with two non-fatal SWIG deprecation warnings. The CPU adapter and independent reference returned 0.3575449288 on the supplied synthetic example, absolute delta zero. This verifies parity on that input only.

- The packaged repeat check produced 112 analyzed and 17 excluded words on both passes. The source interval [0,678) spans pages 1 and 2, paragraphs 1 and 2. The unchecked 15-word note, one heading and one insufficient-evidence word stayed excluded.
- The full and summary PDFs passed content and metadata checks. Real guide captures used only the reviewed synthetic fixtures. Offscreen Qt initially lacked fonts. Native Windows rendering and a font availability guard replaced it. The final PDFs have 21, 15 and 16 pages respectively for complete, user and developer editions. Contents links, chapter bookmarks and screenshots were checked.
- The native layout probe first measured the previous theme's button width. Waiting for the Qt layout event before measuring resolved it. Three UI tests passed at each scale, 100%, 125%, 150% and 175%. These are process-level scale settings on one host. Physical monitors, high contrast and screen readers remain to be tested.

## 12. Installation evidence

The Inno compiler built a single file. Verification uses a dedicated initialization branch that requests temporary extraction and declines installation before the wizard. It checks the extracted count, model and launcher digests and guide presence. The build checks the installer hash before and after verification. Separately, a PowerShell check matched every expected staged payload file. A synthetic package verified in a path with spaces. A changed synthetic model failed its digest check. The disk comparison accepted the exact required byte count and rejected one byte less, including a simulated multi-gigabyte case.

No clean VM or Windows Sandbox executable was available. No reader installation, shortcut creation, Installed Apps entry, launch after install, upgrade, interrupted installation, uninstaller or reinstall was exercised. No real drive was filled. The script contains no blanket deletion of the application tree. User reports should be stored separately. Follow the checklist in chapter 15 in a disposable VM. Verify the installed files with the external portable.sha256 and verify-payload.ps1, then check separately saved synthetic documents after uninstall.

## 13. Offline and privacy evidence

The executable opened and closed twice. Tests removed the virtual environment and Python search path from the child environment, used the packaged Python without an existing model cache and sampled only processes launched for this job. There were zero observed TCP or UDP endpoints over 69 and 71 launcher process samples, 100 file-import samples and 315 repeat-analysis samples. No process access errors were reported. The exercised Python socket checks observed no outbound attempts.

This is a development computer with connectivity. Process sampling can miss brief sockets, DNS, activity by services or traffic between samples. No packet capture, firewall change, independent OS audit or disconnected Windows certification was performed. The development interpreter was still installed on the computer.

## 14. Independent detection evidence

See [design](CROSSED-PLAN.md), [all metrics](CROSSED-RESULTS.md) and [historical context](EVALUATION.md). Eight disciplines contributed two matched paper groups each. Forty previously unused PLOS abstracts supported separate research-only cutoffs. The audit checked 56,847 cross-partition comparisons. Known group, exact and near-duplicate conflicts were zero. SciDet author identities and possible training overlap are unknown.

| At the 5% calibration target | Recall on machine passages | False alarms on human source groups |
| --- | --- | --- |
| Desklib FP32 | 57/132, 43.18% | 0/16 |
| Tamarillo Tiny ONNX | 68/130, 52.31% | 11/16 |
| GPTTrace Ettin INT8 | 81/130, 62.31% | 9/16 |

The baseline missed all 16 DeepSeek notes drafts and 11 of 16 Qwen notes drafts at both research targets. At the 5% target the respective topic counts detected were 6 and 16. Both task and generator are relevant. Machine-heavy sampling inflates precision. No performance guarantee, model substitution, ensemble or app percentage is justified.

## 15. CPU and memory

Windows x64, Ryzen 5 3400G, PyTorch 2.9.1+cpu, four threads, batch one. One synthetic run per size in the same process. Startup through model load took 13.68 seconds. 1,000 words took 13.19 seconds at 75.8 words/s and 1,710 MiB peak. 10,000 words took 113.52 seconds at 88.1 words/s and 1,714 MiB peak. The separate crossed test reports process costs including the research audit. No comparisons of identical FP32 versus INT8 weights were made.

## 16 through 18. Limitations, licensing and next milestone

The new papers are now spent. The pilot is too small for stable low false-positive guarantees. Grammar-only AI editing, professional editing, confirmed author background, real collaborative writing and full papers under this design remain open. No trained stylometric feature, quantized Desklib variant or ensemble has been validated.

Read [dependency review](THIRD-PARTY-REVIEW.md). Resolve Visual C++ distribution entitlement, Qt obligations, upstream model terms, native dependencies and missing wheel notices. Both launcher and installer are unsigned. A project publisher field is not a verified signature.

For v0.4.0, first perform the disconnected clean-machine and rollback matrix on this exact build. In parallel collect consented, author-linked notes and revisions for genuinely new development and external replication. Keep research thresholds out of the reader and require permission before any publication.
