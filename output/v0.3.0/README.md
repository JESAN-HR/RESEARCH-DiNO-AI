# v0.3.0 · Native Windows launcher and offline setup

[← v0.2.0](../v0.2.0/README.md) · [All builds](../README.md) · [Final engineering report](../../FINAL-REPORT.md)

This build added a windowed executable, a single offline setup package and 16 local help chapters. The portable folder retained `Start.cmd` as a fallback. The reader also learned to distinguish mathematical notation from table structure.

![Paragraph selection in the v0.3.0 reader using synthetic text](../../docs/screenshots/selection.png)

## Verification on the development PC

- All 70 native regression tests passed. All 21,650 portable files matched the build inventory.
- The reader analyzed all 30 words in a mathematical example imported as TXT, DOCX and PDF.
- After cancellation, retrying a synthetic 10,000-word draft analyzed all 10,000 words.
- Setup passed temporary extraction. The wizard, shortcuts, removal and reinstallation still need clean Windows testing. The unsigned binaries remain private.

[Full example](../../docs/examples/full.pdf) · [Summary example](../../docs/examples/summary.pdf) · [User manual](../../docs/guides/User-Manual.pdf) · [Performance and limitations](../../DETECTION-PERFORMANCE.md)

## Selected files in the preserved build

| File | SHA-256 |
| --- | --- |
| `RESEARCH-DiNO-A.exe` | `35da3f0f32a00c1f8a32be8dd08fe24cf015a9b9ba84466ff37413536308cc56` |
| `research_dino_a/__init__.py` | `3b85a18403c32e45e866d550f997bd5b344d08bc60ebeaba542e03dcedfc232b` |
| `research_dino_a/scan.py` | `5290bbf1b81f9fb6ed8bb4ec3f6df2b0b99fb6ff8aba59e39e4419c9a99221ac` |
| `research_dino_a/report.py` | `58811ec52c4335a3603bfab407eea48297590f8eac264ee86d8574f77687303b` |
| `research_dino_a/prose.py` | `6b5fce159a9b3341b9358524c0185e49cb1e4dc49425fd4fa2e38ad672fd7948` |
| `RESEARCH-DiNO-A-Setup-0.3.0-x64.exe` | `dbad699f66e39382622627f7d9d3e96c6f3f283ae119fd82bbb3d9fd9665549e` |
