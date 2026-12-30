# Changelog

## Final engineering review · v0.3.0

- Freeze feature development and retain the existing private build. Record local verification, the disconnected Windows acceptance checklist and the decision to keep Desklib uncalibrated in the [final report](FINAL-REPORT.md). No version change or binary release.

## Documentation for v0.3.0

- Add a [project showcase](showcase/README.md) with a screenshot tour, illustrated guides, side-by-side sample reports, offline help, a chart of the pilot results and a technical review.
- Add a [Windows build history](output/README.md) with package checksums for v0.1.0, v0.2.0 and v0.3.0 and two synthetic v0.2.0 examples.
- Explain the [detection results](DETECTION-PERFORMANCE.md) by task and generator, including the distinction between passage recall and the share of a manuscript written by AI.
- Add downloadable guides, standalone offline help, synthetic PDF examples and reader screenshots to the source repository. The README now shows matched outcomes by writing task and generator. Private builds and working reports remain ignored.

## 0.3.0 · private Windows development build

- Add the x64 windowed launcher, icon, versioned portable and per-user Inno Setup packaging. Verify a temporary extraction without installing the application.
- Generate the offline help center, three illustrated PDF guides, synthetic reports and SHA-256 inventories. Add settings, paste, live counts and offline help to the reader.
- Replace vertical-bar counting with evidence of table structure. Cover inline formulas, Markdown, TSV and retained manual overrides.
- Compare the reference and two ONNX candidates on independent matched tasks. Preserve research-only cutoffs, detector weights and percentage suppression.


- Keep local credentials, model checkpoints, research caches, drafts and build archives out of routine Git adds. Limit TXT exceptions to the two dependency lists and two reviewed synthetic fixtures.

## 0.2.0 · local review build

- Retain manual inclusions and exclusions by revision and source offsets, including repeated scans, re-review, cancellation and retry.
- Withhold excluded excerpts by default, require separate one-export consent, keep summaries free of manuscript text and warn on likely synced destinations. Older exports are untouched.
- Show source ranges, the experimental legend, versions and safe section labels. Withhold tiny isolated findings and count eligible neighboring context only once.
- Build into a versioned destination. Add a portable real CPU repeat-scan check and synthetic regression tests, including two-column PDF extraction.
- Run research evaluation through the desktop scan pipeline, check split leakage and freeze research-only thresholds before testing. No app percentage or model change.

## 0.1.0 · local development

- Added pinned Desklib Academic CPU reference and adapter, local model validation and developer setup.
- Added TXT and stdin scans, incremental token-budget windows, editable paragraph eligibility, unique-word accounting and experimental output without a threshold.
- Added native light and dark readers, local model-folder selection, preview, cancellation, passage navigation, PDF export and session clearing.
- Added isolated PDF and DOCX parsing, malformed file checks and synthetic privacy tests.
- Isolated CPU inference in a child process after a native runtime crash. Added cancellation cleanup and local drive checks.
- Added the local Windows runtime builder, portable smoke test, research-only comparison tools and CPU timing commands.
