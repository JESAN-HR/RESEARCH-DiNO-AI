# RESEARCH-DiNO-A! · Final engineering report

**30 December 2026 · v0.3.0 · Private Windows x64 build · Feature development frozen**

**Decision — retain v0.3.0.** The existing portable build passed the local checks. Two release conditions remain open. A clean, disconnected Windows installation cycle has yet to pass, and the exact third-party assets and notices still need clearance. No v1.0.0 build was made. The installer, portable folder, application code, models and build scripts remain unchanged.

## 1. Completed features

- Native Windows launcher, bundled Python runtime and CPU libraries, verified local Desklib model, portable fallback and a single offline Inno Setup package.
- English text paste and TXT, DOCX and text-based PDF import. Paragraph preview, manual selection, mathematical prose handling, cancellation, repeat scans and session clearing.
- Passage-level model responses and coverage, full and summary-only PDF reports, local help and a printable manual. No deployed authorship cutoff or AI percentage.

## 2. Verified functionality

The final checks used synthetic documents on the Windows development PC. The packaged tests used the private runtime with isolated Python paths and temporary model caches.

| Check | Observed result |
| --- | --- |
| Files and integrity | All 21,650 files matched the original portable SHA-256 inventory. No missing or extra files. Total size 2,584,839,846 bytes. Both copies of all eight Desklib assets matched the [registry](src/research_dino_a/registry.json). |
| Regression suite | 70 passed in 110.53 seconds, zero failures or skips. Pytest reported two SWIG deprecation warnings. Dependency check passed. |
| CPU reference | PyTorch 2.9.1+cpu, 100-token demo. Reference and reader both returned 0.3575449288, absolute difference zero. This checks implementation parity on one input. |
| Launch and import | Two windowed launches and clean closes. The bundled CPU pipeline analyzed 30/30 words in each of TXT, DOCX and selectable PDF containing absolute values. Missing model rejected. |
| Repeat and export | Two identical results with 112 analyzed and 17 excluded words. Unchecked text stayed out of both PDFs. Summary omitted excerpts and original headings. Clear removed the session. |
| Long session | Cancelled after CPU progress. No partial result or export remained. Retrying the same 100-paragraph synthetic TXT scored 10,000/10,000 words in 21 passages. The scan took 151.66 seconds including worker startup while other tests ran. Source hash unchanged and summary PDF readable after close. |
| Offline help | F1 displayed all 16 distinct chapters with link opening disabled. All chapters matched source. Local HTML had 16 valid chapter targets and two local images. The 15-page user manual parsed successfully and matched the guide in the repository. |
| Network observations | No intercepted Python network attempts in the runtime and repeat probes. Zero TCP/UDP endpoints in 561 process samples over the two launches and those probes. No inaccessible samples. Sampling can miss short connections. The host was not isolated from the network. |

See [STATUS.md](STATUS.md) for commands and test scope. No critical application defect was reproduced.

## 3. Remaining limitations

The reader can miss assisted drafting and respond strongly to human prose. A raw response cannot identify an author. Image-only PDFs need separate text recognition. Check equations, reading order and exclusions against the original before interpreting coverage. A full PDF can expose analyzed excerpts. Keep drafts and exports in a local folder outside sync or backup services you have not approved.

## 4. Actual detection performance and final decision

**Keep Desklib Academic v1.01 FP32 on CPU.** The [v0.3.0 study](docs/CROSSED-RESULTS.md) used 40 separate calibration papers and 16 matched test families across eight disciplines, two generators and four tasks. The final review reproduced the tables from frozen aggregates. No new evaluation data, training or threshold tuning was used.

At the 5% **research target** for false positives, the results were as follows. The target was set on the calibration data. Actual false alarms on held-out material varied greatly.

| CPU model | Machine passages detected | Human paper groups with a hit | Notes drafts detected, DeepSeek | Notes drafts detected, Qwen |
| --- | ---: | ---: | ---: | ---: |
| Desklib FP32 | 57/132 (43.18%) | 0/16 | 0/16 | 5/16 |
| Tamarillo Tiny ONNX | 68/130 (52.31%) | 11/16 | 10/16 | 6/16 |
| GPTTrace Ettin INT8 | 81/130 (62.31%) | 9/16 | 9/16 | 8/16 |

The last three columns count source families with at least one hit. Tokenizers produced different passage counts. Desklib detected 6/16 DeepSeek and 16/16 Qwen topic drafts. Its overall recall interval was 34.33%–52.99% (95% paper bootstrap, fixed cutoff). It missed 75/132 machine passages. Sample accuracy was 49.66% and balanced accuracy was 71.59%. The sample heavily favored machine text. Zero flags among 17 human passages from 16 papers cannot establish a safe false-alarm rate.

At the stricter 1% target, Desklib detected 51/132 machine passages with the same weak notes counts. Tiny dropped to 22/130 with zero human groups flagged. Ettin detected 77/130 but flagged 7/16 human groups. Neither candidate demonstrated an acceptable improvement. Faster inference alone cannot resolve the false alarms. No same-weight quantization test or independent ensemble validation supports a change. Keep thresholds out of the application.

**Separate research only.** Reliable notes-to-draft detection would require a larger, rights-cleared collection of matched notes, human drafts, edited controls and assisted revisions. Keep authors and related papers together, reserve fresh calibration and locked evaluation data, and consider custom training only with that evidence. This work is outside the closed milestone.

## 5. Installation and uninstallation

**Installation, installed launch, shortcuts, uninstall, reinstall and preservation across removal remain unverified.** Windows Sandbox and Hyper-V were disabled. No other disposable Windows x64 environment was available. No reader was installed on the main machine and no Windows protections were changed.

A hash-verified temporary copy of the existing setup ran with `/DinoVerify=1`. It extracted the expected file count, verified the launcher and model weight hashes, checked HTML and manual presence and tested the disk-space calculation at the boundary and one byte below. The success marker matched the expected launcher hash. Setup deliberately exited with code 1 before the wizard. No per-user uninstall entry was present before or after. The original setup hash stayed unchanged. The compiler regression also rejected a substituted model in a synthetic package. Neither check exercised an actual full disk, interrupted installation or rollback.

### Manual acceptance checklist

Use only a disposable Windows x64 snapshot. Leave Windows protections enabled. Record the Windows build, setup hash and pass or failure for each step.

- [ ] Start disconnected with a standard account, no Python, developer tools, model cache or GPU acceleration. Transfer only the trusted installer and synthetic TXT, DOCX, selectable PDF and long TXT samples. Verify the installer hash below and record hashes of the samples outside the install folder.
- [ ] Install to a new local folder containing spaces. Select the desktop shortcut. Check progress, completion and the v0.3.0 entry in Installed apps. Stop if security policy blocks execution.
- [ ] Start from both Start and the desktop, closing between runs. Confirm **Verified**, F1 help, a blank fresh session and no download prompts.
- [ ] Scan each format offline. Uncheck a paragraph and repeat. Cancel and retry the long document. Save full and summary PDFs outside the application folder. Check omissions, reopen the PDFs and record their hashes.
- [ ] Close and uninstall through Installed apps. Check removal of both shortcuts and the app entry. Compare hashes of all separately saved samples and reports.
- [ ] Reinstall offline into an unused folder. Launch, repeat a scan and check the saved files again. Record results before discarding the snapshot. Use the [release checklist](docs/15-RELEASE-CHECKLIST.md) for failure and rollback tests.

## 6. Exact files and checksums

Paths start at the folder containing this report. The private files stay outside source control.

| Item | Location |
| --- | --- |
| Existing setup, 1,890,129,102 bytes | `dist\v0.3.0\all-dmotq2me\offline\RESEARCH-DiNO-A-Setup-0.3.0-x64.exe` |
| Working portable launcher | `dist\v0.3.0\all-dmotq2me\portable\RESEARCH-DiNO-A.exe` |
| Original full inventory | `dist\v0.3.0\all-dmotq2me\portable.sha256` |
| Final SHA-256 list, paths relative to this project | `output\final-v0.3.0\SHA256SUMS` |
| Local user guide | `dist\v0.3.0\all-dmotq2me\portable\help\RESEARCH-DiNO-A-User-Manual.pdf` |

- Setup SHA-256 `dbad699f66e39382622627f7d9d3e96c6f3f283ae119fd82bbb3d9fd9665549e`
- Launcher SHA-256 `35da3f0f32a00c1f8a32be8dd08fe24cf015a9b9ba84466ff37413536308cc56`
- Full inventory SHA-256 `5efd6d42b8aa7137a1da060151b616bd180c43c4dc0d89354580b08d9ade1015`

## 7. Run the existing application

Keep the entire portable folder together. Double-click the portable launcher above or use PowerShell from the project root.

```powershell
& '.\dist\v0.3.0\all-dmotq2me\portable\RESEARCH-DiNO-A.exe'
```

Wait for **Verified**. Choose **Open file** or **Paste**, then **Review selection** and **Analyze**. Use **Cancel** to stop. Check coverage before exporting. Choose **Summary only** to omit excerpts. Press F1 for the manual. See the [quick start](docs/01-QUICK-START.md) for a practice document.

## 8. Rebuild only if needed

Keep the existing job. On a fresh Windows x64 developer machine use CPython 3.12 x64, the Python launcher, .NET Framework 4.8 with its x64 C# compiler and PowerShell. Allow at least 9 GiB for the project build and 4 GiB for temporary extraction. Run the preparation commands once with network access in a separate checkout. Skip them on an already prepared machine. The compiler preparation refuses an existing destination.

```powershell
.\scripts\setup.ps1
.\scripts\prepare-model.ps1
.\scripts\prepare-compiler.ps1
```

From the prepared project root, the full offline build command is `.\scripts\build-all.ps1`. Double-clicking `BUILD-WINDOWS.cmd` runs the same build. Look for **Verified private build** and a fresh `dist\v0.3.0\all-*\` folder. Check its `BUILD.json`, `portable.sha256` and `offline\SHA256SUMS`. For separate targets use `.\scripts\build-exe.ps1`, `.\scripts\build-portable.ps1` or `.\scripts\build-installer.ps1`. A launcher alone needs its companion files. See the [build guide](docs/06-BUILD-INSTALLER.md). This review tested the original binaries without rebuilding them.

## 9. Unresolved release conditions

1. **Clean Windows acceptance.** The installed workflow in section 5 still lacks evidence. The development PC can supply dependencies absent on a clean image.
2. **Exact asset and notice review.** The private runtime contains 32 Python distributions. The [Desklib card](https://huggingface.co/desklib/ai-text-detector-academic-v1.01) lists MIT metadata, but the pinned pack lacks a separate license file and precise base-model attribution remains unresolved. Confirm the [Qt licensing route](https://www.qt.io/development/open-source-lgpl-obligations), applicable source and relinking obligations, and [Microsoft redistribution entitlement](https://learn.microsoft.com/en-us/cpp/windows/redistributing-visual-cpp-files?view=msvc-170) for the actual DLLs. The wheel inventories for [SentencePiece 0.2.1](https://github.com/google/sentencepiece/blob/v0.2.1/LICENSE) and [tokenizers 0.22.2](https://github.com/huggingface/tokenizers/blob/v0.22.2/LICENSE) lacked obvious standalone license or notice files. Check applicable Apache texts and notices along with remaining native libraries and fonts in the [dependency review](docs/THIRD-PARTY-REVIEW.md).

The binaries remain unsigned. Any external release also requires signing, timestamping, fresh verification and explicit authorization. File hashes alone cannot authenticate a publisher.

## 10. Final recommendation

Use the existing portable **v0.3.0 privately for exploratory review of English text only**. Do not use it to certify authorship, calculate an AI-written share or make academic or disciplinary decisions. Keep the installer private for controlled acceptance. Feature development is closed with no version promotion or publication.
