# Privacy and offline operation

RESEARCH-DiNO-A! runs on the local computer. The reader has no account, analytics, cloud fallback, network model search, update checker, crash uploader or training function. There is no user-writing dataset. Developer dependency installation, registry checks and asset downloads are separate, explicit network operations. Never use those tools with private drafts.

## v0.3.0 private package

The launcher starts a local isolated windowed Python process. The complete package includes local Markdown and HTML help, the PDF manual and the verified model. Settings and counts are in memory. Paste reads the clipboard only when requested. The offline label describes processing, not system connectivity. Installed copies add conventional Windows registration and shortcuts. These do not contain application scan history. Store reports outside application directories.

The build verifies temporary extraction before installation. It uses fixed synthetic inputs for screenshots and sample PDFs. The crossed research study reads pinned public data and writes aggregate evidence and study hashes in a separate unsynced cache. Neither component opens personal drafts. The installer and reader are unsigned private test artifacts. No public distribution.

## Exclusion and report privacy

**Reports exported by v0.1.0 may include the full text of unchecked passages.** The earlier version could also silently restore a paragraph on repeat scans. Treat older reports as potentially sensitive. This update does not overwrite, redact or inspect them.

In v0.2.0, the local worker receives the complete preview to preserve offsets. The tokenizer and model receive only selected runs. They cannot borrow context from unchecked paragraphs or across section boundaries. Manual choices are held in memory against source spans for the active revision. Review, repeated analysis, cancellation, retry, filters and theme changes retain them. Reset selection restores automatic exclusions, including structural DOCX rules. New text, another file and Clear drop the map.

Full reports keep counts, safe reasons, recognized section labels and source ranges. Excluded excerpts are withheld by default even if the exclusion was automatic. Checking **Include excluded excerpts this time** or giving the CLI flag `--include-excluded` explicitly includes them in one full report. This can reveal confidential content. Summary-only reports use numbered sections, without source headings or excerpts. The GUI prompts before saving in a likely synced location. The CLI warns and continues. Detection relies on common folder names and the OneDrive environment and cannot detect every provider.

## Data flow

- Pasted text or a local file becomes an in-memory preview. The file picker keeps folder navigation in memory. It does not request Windows recent-file history. The app does not automatically copy text to the clipboard.
- DOCX and PDF extraction run in short-lived local child processes. The Windows parser uses a 1 GiB process memory limit and a 90-second watchdog. The DOCX reader consumes the main XML body without extracting the archive, loading macros or following external references. It declines large or unusually compressed body XML. PDFs with encryption, parse errors or blank pages are refused. Complex layouts can lose or reorder content. Always inspect the preview.
- The desktop sends the draft through a local process pipe to a CPU worker. It receives progress and findings with source offsets, then reaps the worker. A native worker failure leaves the draft in the reader and suppresses results. CLI analysis runs in the caller process. Model loading uses local files, SHA-256 verification, offline environment switches and a CPU-only build. No draft is needed during setup or validation.
- The reader writes a PDF only to a new file the user selects. Full reports include visible source excerpts, potentially including identifying content in the manuscript. Summary-only reports omit them. Generated metadata uses the app name. A failed write could leave a partial file. The CLI prints counts, offsets and values to stdout. Shell history, terminal capture, redirection and user-initiated file copies are outside the app.
- **Clear** and normal exit remove the text, paragraph selections, findings, highlights and worker references. No application history database, draft log, autosave, report directory or persisted model selection is created. GUI undo history is disabled. Setup creates a virtual environment and model files. Python and third-party libraries may create ordinary bytecode or runtime caches. Tests use synthetic temporary files. Evaluation tools work on deliberately provided public research datasets under separate commands. The v0.2.0 pilot uses a separate unsynced temporary cache for public sources, research cutoffs and aggregate evidence. Its TXT extraction check briefly writes one public input there at a time. It never imports reader sessions. Previously prepared public SciDet files already in the workspace are read only.

## Limits

This is logical clearing, not secure erasure. RAM, paging, hibernation, system crash reporting, backups, clipboard history and file-system snapshots may retain information. Use a trusted machine and unsynced local storage. Explicit UNC paths and Windows mapped remote drives are rejected. The app cannot guarantee where symbolic links, mounted volumes, redirected profiles, offline files, sync clients or storage drivers send data. This project directory may itself be in OneDrive. Avoid placing private text, benchmark data or reports here.

Input, results, preview widgets and PDF composition still require memory proportional to document size. Model inference operates on bounded windows. A parser limit, cancellation, insufficient memory or a failed worker may prevent completion. There is no network retry.

## Checks and gaps

Tests intercept Python DNS, connection and datagram operations, check a fresh model cache without Hub credentials and look for a synthetic marker in captured output and the isolated temporary directory. The desktop ML process also denies Python socket connection and name-resolution audit events. The portable smoke uses an isolated Python search path, empty caches, synthetic prose, PDF re-import and session clear. These checks do not inspect every native DLL, driver, operating-system event or disk location. No firewall changes were made. Packet capture, clean disconnected Windows testing and a broader independent privacy audit remain open.
