<p align="center">
  <img src="docs/assets/brand.png" width="88" height="88" alt="">
</p>
<h1 align="center">RESEARCH-DiNO-A!</h1>
<p align="center">
  An experimental AI writing detector for English drafts, papers and research notes.<br>
  <strong>Windows x64 · CPU only · Offline after setup</strong>
</p>
<p align="center">
  <a href="showcase/README.md"><strong>Showcase</strong></a> ·
  <a href="docs/01-QUICK-START.md">Quick start</a> ·
  <a href="docs/guides/User-Manual.pdf">User manual</a> ·
  <a href="docs/examples/full.pdf">Sample report</a> ·
  <a href="output/README.md">Build history</a> ·
  <a href="DETECTION-PERFORMANCE.md">Detection performance</a> ·
  <a href="PRIVACY.md">Privacy</a>
</p>

Review a draft on your own computer. Choose which paragraphs to analyze, see the model's response beside the original text and export a PDF. No account, subscription, API key, dedicated GPU or usage quota is required.

**v0.3.0 is available as source code.** The Windows installer and model weights are outside this repository. [Set up the source](#prepare-a-new-developer-machine) or [explore the guides](#guides-and-example-reports) without installing anything.

Feature development is frozen at v0.3.0. The private portable build passed checks on the development PC. Clean, disconnected Windows installation and removal still need verification. See the [final engineering report](FINAL-REPORT.md).

**Three Windows builds** · [v0.1.0 · First CPU reader](output/v0.1.0/README.md) → [v0.2.0 · Report privacy](output/v0.2.0/README.md) → [v0.3.0 · Native launcher and offline setup](output/v0.3.0/README.md)

![Dark mode results showing two analyzed passages, two excluded headings and no flagged percentage](docs/screenshots/analysis.png)

*The screenshots and reports use synthetic classroom examples. Amber marks analyzed text and gray marks exclusions. Neither color establishes authorship.*

## Review a draft

1. **Import or paste.** Open a UTF-8 TXT file, a DOCX document or a PDF with selectable text. Check that paragraphs, formulas and columns appear in the right order.
2. **Review selection.** Uncheck any paragraphs to omit them from the model input and its surrounding context. Repeating a scan preserves your choices. Editing the draft, opening a file or clearing the session starts a new selection.
3. **Analyze.** Follow progress or cancel at any time. Select a result to jump to its source. An isolated passage needs at least 20 words of eligible local context. Withheld passages show a reason.
4. **Export or clear.** Full reports include analyzed excerpts. Excluded excerpts stay out unless you explicitly include them for that export. **Summary only** omits all excerpts and original headings. **Clear** discards the session.

<details>
<summary><strong>See paragraph selection in light mode</strong></summary>

![Light mode preview with prose selected and the Methods and Results headings unchecked](docs/screenshots/selection.png)

Choose **Reset selection** to restore the automatic exclusions. Press **F1** for offline help or open **Settings** to change the text size and theme for this session.

</details>

## Guides and example reports

Choose a PDF to preview it on GitHub. Use the download button in the file view to keep a copy.

| Guide | What it covers |
| --- | --- |
| [User manual · 15 pages](docs/guides/User-Manual.pdf) | Opening a document, checking exclusions, reading results and protecting drafts |
| [Developer guide · 16 pages](docs/guides/Developer-Guide.pdf) | Preparing the environment, verifying the model, running tests and building for Windows |
| [Complete guide · 21 pages](docs/guides/Complete-Guide.pdf) | All 16 chapters, illustrated walkthroughs, architecture and troubleshooting |
| [Offline help · HTML](docs/help/index.html) | Download the raw file and open it locally in a browser. The screenshots are embedded. |

Compare the [full PDF report](docs/examples/full.pdf) and the [summary-only PDF](docs/examples/summary.pdf) from the same synthetic scan. Both account for 112 analyzed and 17 excluded words. Only the full report includes analyzed excerpts.

## What the detector can tell you

The reader uses **Desklib Academic v1.01 FP32** on the CPU. A raw value measures how strongly a passage activates the model's AI-generated label. It cannot establish who wrote the text or how much AI assistance was involved. **Flagged percentages remain unavailable** because the research thresholds have not been independently validated for everyday use.

In the v0.3.0 pilot, two generators performed the same four tasks on 16 matched source papers across eight disciplines. At the research cutoff targeting a 5% false-positive rate on a separate calibration sample, the detector flagged the following numbers of source groups.

| Task | DeepSeek | Qwen |
| --- | ---: | ---: |
| Draft from notes | 0 / 16 | 5 / 16 |
| Generate from a topic | 6 / 16 | 16 / 16 |
| Rewrite a passage | 1 / 16 | 4 / 16 |
| Continue a passage | 9 / 16 | 16 / 16 |

Each group counts once if any analyzed passage in that condition crossed the cutoff. Across all tasks the model flagged **57 of 132 AI-assisted passages (43.18% recall)** and **0 of 17 human passages**. The human sample is too small to establish a reliable false-alarm rate. The model missed 27 of 32 drafts written from research notes. Never use a response alone to make an academic or disciplinary decision.

[How much AI writing did RESEARCH-DiNO-A! detect?](DETECTION-PERFORMANCE.md) See percentages by writing task and generator, and learn why the app cannot estimate the AI-written share of a paper.

Read the [study design](docs/CROSSED-PLAN.md), [results and confidence intervals](docs/CROSSED-RESULTS.md), [methodology](docs/10-DETECTION-METHODOLOGY.md) and [evaluation history](docs/EVALUATION.md).

## Privacy and offline use

The reader processes text locally without manuscript uploads, telemetry, scan history or training on your drafts. The complete preview goes to a local worker to preserve source positions. Only selected text reaches the classifier. After the initial developer downloads, the reader works with verified local files and never fetches replacements.

Keep sensitive drafts and reports outside OneDrive and other synchronized folders. Clipboard utilities, operating system backups and exported files have their own privacy implications. **Older v0.1.0 reports may contain unchecked text.** Read the [privacy limits](PRIVACY.md) and [offline instructions](docs/07-OFFLINE-USAGE.md).

## Prepare a new developer machine

Use Windows x64, Python 3.12 x64 and PowerShell. The first two commands need internet access. Run them from the project root. See [developer setup](docs/04-DEVELOPER-SETUP.md) for prerequisites and the optional interpreter path.

```powershell
.\scripts\setup.ps1
.\scripts\prepare-model.ps1
.\scripts\test.ps1
.\scripts\run.ps1
```

Wait for **Verified** before analyzing. If the model is unavailable, use **Model folder** to select a trusted, complete local `desklib` folder. See [model management](docs/08-MODEL-MANAGEMENT.md) and [troubleshooting](docs/13-TROUBLESHOOTING.md).

<details>
<summary><strong>Run a synthetic example and verify CPU inference</strong></summary>

```powershell
.\scripts\run.ps1 fixtures\demo.txt
.\.venv\Scripts\python.exe tools\reference.py
```

The first command prints a synthetic scan. Add `--pdf review.pdf` for a new report, `--summary-only` to omit excerpts or `--exclude-paragraph 3` to omit a preview paragraph. Only `--include-excluded` includes excluded excerpts in a full CLI report. Use `-` for UTF-8 standard input. A terminal can retain results. The CLI warns about recognized sync folders and continues.

The reference command checks implementation agreement on a fixed example. It does not measure detection accuracy.

</details>

<details>
<summary><strong>Build or open a private Windows package</strong></summary>

Run `.\scripts\prepare-compiler.ps1` once while online. After preparation, double-click `BUILD-WINDOWS.cmd` or run `.\scripts\build-all.ps1`. Each job creates a new folder under `dist\v0.3.0`. Check `BUILD.json` before using the results.

For a completed private build, keep the entire portable folder together and open `portable\RESEARCH-DiNO-A.exe`. The fallback is `portable\Start.cmd`. The unsigned installer in the offline folder still needs clean-machine testing and redistribution clearance.

See [executable builds](docs/05-BUILD-EXECUTABLE.md), [installer builds](docs/06-BUILD-INSTALLER.md), [installation](docs/02-INSTALLATION-GUIDE.md), [updates and removal](docs/14-UPDATE-AND-UNINSTALL.md) and the [release checklist](docs/15-RELEASE-CHECKLIST.md).

</details>

## Project information

[Architecture](docs/09-ARCHITECTURE.md) · [FAQ](docs/16-FAQ.md) · [Status](STATUS.md) · [Roadmap](ROADMAP.md) · [Changelog](CHANGELOG.md)

The original application code uses the [MIT license](LICENSE). Models, normalization material, libraries and runtime components retain their own terms. See the [model registry](docs/MODELS.md) and [third-party review](docs/THIRD-PARTY-REVIEW.md).
