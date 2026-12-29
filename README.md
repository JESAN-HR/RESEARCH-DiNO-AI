# RESEARCH-DiNO-A!

Review English writing on your Windows computer. The reader has no account, subscription, word quota or daily limit. It processes text locally on CPU and keeps scan history off.

**Experimental.** The detector can be wrong in either direction. A raw value measures how strongly a passage triggers the model's AI-generated label. It cannot tell you how much of a paper was written by AI or prove authorship, originality or misconduct. Flagged percentages remain unavailable. The research pilot does not provide a validated decision threshold.

## Start here for v0.3.0

**Source repository.** The private Windows package is built separately. Its runtime and model are intentionally absent from Git. New developers should start with [setup](docs/04-DEVELOPER-SETUP.md). For a prepared package see the [quick start](docs/01-QUICK-START.md), [installation guide](docs/02-INSTALLATION-GUIDE.md), [user manual](docs/03-USER-MANUAL.md) and [offline operation](docs/07-OFFLINE-USAGE.md).

The [crossed diagnostic](docs/CROSSED-PLAN.md) tests two generators on identical writing tasks. Drafting from notes remains particularly difficult. Never make an academic decision from these responses. See [evidence](docs/11-EVALUATION-RESULTS.md) and [methodology](docs/10-DETECTION-METHODOLOGY.md).

## Open the local test build

1. In the completed build folder under `dist\v0.3.0`, double-click `portable\RESEARCH-DiNO-A.exe` or use `portable\Start.cmd`. Keep the whole portable folder together. Setup in the offline folder is a separate option for a disposable test machine. The private build is unsigned and has not been cleared for redistribution.
2. Wait for **Verified**. Paste an English draft or choose **Open file** for UTF-8 TXT, DOCX or a PDF with selectable text. The file chooser accepts a local folder address. Double-click a folder to enter it.
3. Choose **Review selection**. Check reading order, columns, paragraph breaks and exclusions. Checked paragraphs are candidates for analysis. Unchecked text stays out of the model, including neighboring context. Repeat scans keep your choices. **Reset selection** restores defaults. Editing text, opening a file or clearing starts a new selection.
4. Choose **Analyze**. The first scan may take a while as the CPU model starts. Use **Cancel** to stop. Amber marks analyzed passages, gray marks exclusions. Select a row to jump to its source. Neither color establishes authorship. Locations span the original preview pages and paragraphs. An isolated passage needs at least 20 words of eligible local context. Very short passages may be withheld, with a reason.
5. Use **Export PDF** with a new filename. The default full report leaves out excluded excerpts. **Include excluded excerpts this time** explicitly adds them back, including manually unchecked text, for one export. **Summary only** omits all excerpts and original headings. Choose **Clear** to discard the session.

**Older reports may contain unchecked text.** The v0.1.0 and v0.2.0 folders are preserved. Treat v0.1.0 reports as sensitive. The app never edits existing reports. Press F1 for the guide or use Settings for session-only preferences.

**Protect your draft.** Use a local folder outside OneDrive or other sync services for sensitive work and reports. The app cannot prevent an operating system, clipboard manager or cloud service from copying files. Read [privacy limits](PRIVACY.md).

If **Model unavailable** appears, choose **Model folder**, enter the complete `desklib` folder from a trusted local copy or USB drive, and select **Use model folder**. Keep the drive connected. This selection lasts for the session. For subsequent launches place the verified folder under `models\desklib` beside Start.cmd. The app never downloads replacements.

## Run from this workspace

In PowerShell at the project root with the environment already set up, run `.\scripts\run.ps1`. Use Ctrl+O to open, Ctrl+R to review, Ctrl+Enter to analyze, Esc to cancel, Ctrl+S to export and Ctrl+Shift+Delete to clear. A− and A+ scale the manuscript text.

```powershell
.\scripts\run.ps1 fixtures\demo.txt
.\scripts\test.ps1
.\.venv\Scripts\python.exe tools\reference.py
```

The first command prints a synthetic scan to the console. For a new PDF add `--pdf review.pdf` and optionally `--summary-only`. Use `--exclude-paragraph 3` to omit the third nonblank preview paragraph. Repeat the option for more selections. Only `--include-excluded` enables excluded excerpts in a full CLI report. The GUI asks for confirmation before saving to a recognized sync folder. The CLI warns on stderr and continues. Use `-` for UTF-8 standard input. The terminal can retain results.

## Prepare a new developer machine

Windows x64, Python 3.12 x64 and PowerShell. These setup steps need internet access. They are separate from the reader. Use `-Python` with an interpreter path if the Python launcher is unavailable.

```powershell
.\scripts\setup.ps1
.\scripts\prepare-model.ps1
.\scripts\test.ps1
.\scripts\run.ps1
```

For a new private build, first run `.\scripts\prepare-compiler.ps1` once online. Then double-click `BUILD-WINDOWS.cmd` or run `.\scripts\build-all.ps1`. Each job creates a fresh folder in `dist\v0.3.0`. Look for BUILD.json before using the results. The [executable](docs/05-BUILD-EXECUTABLE.md) and [installer](docs/06-BUILD-INSTALLER.md) guides explain the separate commands.

See also [models](docs/08-MODEL-MANAGEMENT.md), [architecture](docs/09-ARCHITECTURE.md), [security](docs/12-PRIVACY-AND-SECURITY.md), [troubleshooting](docs/13-TROUBLESHOOTING.md), [updates](docs/14-UPDATE-AND-UNINSTALL.md), [release checks](docs/15-RELEASE-CHECKLIST.md) and [FAQ](docs/16-FAQ.md).

Original application code uses the [MIT license](LICENSE). External models, normalization material, runtime and libraries keep their own terms. See [models and notices](docs/MODELS.md), [evaluation evidence](docs/EVALUATION.md), [status](STATUS.md), [roadmap](ROADMAP.md) and [changes](CHANGELOG.md).
