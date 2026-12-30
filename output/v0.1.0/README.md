# v0.1.0 · First offline CPU reader

[All builds](../README.md) · [Next build → v0.2.0](../v0.2.0/README.md)

The first portable Windows build started through `Start.cmd` and its bundled Python runtime. It supported TXT, DOCX and text-based PDFs, paragraph selection, cancellation and local PDF export. A separate process ran the CPU model to isolate the reader from native inference failures.

**What we checked.** On a fixed example, the app and the independent Desklib reference returned the same model response. This was an implementation check. The [original evaluation notes](../../docs/EVALUATION.md#local-observations) explain the limits of the early comparison.

**Why we built v0.2.0.** Repeating a scan could restore a paragraph the reader had unchecked. Full reports could include its text. Treat older exports as sensitive. See the [privacy notice](../../PRIVACY.md).

## Selected files in the preserved build

| File | SHA-256 |
| --- | --- |
| `Start.cmd` | `ef16d186d86420a75f602ace1e4a6f741efbdf25dd1e1fb7e34100d4ef83b45d` |
| `research_dino_a/__init__.py` | `b0400fb49f9a888aff062dcd7f4f098d7135c0fbe88e4d1cc8b15d08e7732670` |
| `research_dino_a/scan.py` | `7fc28177b34b54fdc76cd7e537ede992673b5496424a964133fe266c338210e6` |
| `research_dino_a/report.py` | `ffd7264312106a73e92afaea6caa90bd73a513a2cadb620d86533202f5d6f397` |
| `research_dino_a/prose.py` | `586e4210f52fd4c314955bf18d1c1194718bb2ca3ad818a66b2b2f8ef98eb6c3` |
