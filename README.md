# RESEARCH-DiNO-A!

Review English writing on your Windows computer. The reader has no account, subscription, word quota or daily limit. It processes text locally on CPU and keeps scan history off.

**Experimental.** The detector can be wrong in either direction. A raw value measures how strongly a passage triggers the model's AI-generated label. It cannot tell you how much of a paper was written by AI or prove authorship, originality or misconduct. Flagged percentages remain unavailable. The research pilot does not provide a validated decision threshold.

## Open the local test build

1. Open `dist\research-dino-a-0.2.0\Start.cmd` in the prepared project. Keep the runtime, application and models folders together. This local build includes Python and a verified model. It is unsigned and has not been cleared for redistribution.
2. Wait for **Verified**. Paste an English draft or choose **Open file** for UTF-8 TXT, DOCX or a PDF with selectable text. The file chooser accepts a local folder address. Double-click a folder to enter it.
3. Choose **Review selection**. Check reading order, columns, paragraph breaks and exclusions. Checked paragraphs are candidates for analysis. Unchecked text stays out of the model, including neighboring context. Repeat scans keep your choices. **Reset selection** restores defaults. Editing text, opening a file or clearing starts a new selection.
4. Choose **Analyze**. The first scan may take a while as the CPU model starts. Use **Cancel** to stop. Amber marks analyzed passages, gray marks exclusions. Select a row to jump to its source. Neither color establishes authorship. Locations span the original preview pages and paragraphs. An isolated passage needs at least 20 words of eligible local context. Very short passages may be withheld, with a reason.
5. Use **Export PDF** with a new filename. The default full report leaves out excluded excerpts. **Include excluded excerpts this time** explicitly adds them back, including manually unchecked text, for one export. **Summary only** omits all excerpts and original headings. Choose **Clear** to discard the session.

**Older reports may contain unchecked text.** The v0.1.0 build is preserved for comparison. Use v0.2.0 for new reviews. The app never edits existing reports.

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

For a new local folder build use `.\scripts\build.ps1 -LocalModel`. The script requires an unused `dist\research-dino-a-0.2.0` destination. Without the switch it omits model weights. Test the assembled runtime with `.\dist\research-dino-a-0.2.0\runtime\python.exe -B tools\repeat_portable.py`. No clean-machine certification is implied.

Original application code uses the [MIT license](LICENSE). External models, normalization material, runtime and libraries keep their own terms. See [models and notices](docs/MODELS.md), [evaluation evidence](docs/EVALUATION.md), [status](STATUS.md), [roadmap](ROADMAP.md) and [changes](CHANGELOG.md).
