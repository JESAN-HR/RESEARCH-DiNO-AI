# v0.2.0 · Repeat scans and report privacy

[← v0.1.0](../v0.1.0/README.md) · [All builds](../README.md) · [v0.3.0 →](../v0.3.0/README.md)

This portable build kept manual exclusions across repeated scans of the same draft. It withheld unchecked text from exports by default. Including excluded excerpts required a separate choice for each export.

## Compare the two reports

These PDFs came from the same synthetic classroom exercise. Two consecutive scans each analyzed 112 words and excluded 17. Open both to see what changes when the reader chooses a summary.

| Example | What it shows |
| --- | --- |
| [Full report](full.pdf) | Analyzed excerpts, source locations and reasons for exclusions. The manually unchecked paragraph stays hidden. |
| [Summary only](summary.pdf) | Word counts by section without manuscript excerpts or original section names. |

**What we checked.** The native test suite passed 49 tests. The packaged CPU check repeated the scan, verified both PDF modes and cleared the session. The [pilot](../../docs/EVALUATION.md#v020-independent-pilot) also exposed a problem with vertical bars in mathematics. The next build addressed that exclusion.

## Selected files in the preserved build

| File | SHA-256 |
| --- | --- |
| `Start.cmd` | `ef16d186d86420a75f602ace1e4a6f741efbdf25dd1e1fb7e34100d4ef83b45d` |
| `research_dino_a/__init__.py` | `5cda1c2ec4c1864d6f13b1cf046426537246ae8c96854c90af946b472f333b30` |
| `research_dino_a/scan.py` | `5290bbf1b81f9fb6ed8bb4ec3f6df2b0b99fb6ff8aba59e39e4419c9a99221ac` |
| `research_dino_a/report.py` | `58811ec52c4335a3603bfab407eea48297590f8eac264ee86d8574f77687303b` |
| `research_dino_a/prose.py` | `8291cacbddb2b0f75329abfb0359ac9110fb27da30e936993041d398656331e9` |
