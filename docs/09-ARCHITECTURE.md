# Architecture and repository

## Application boundary

The windowed launcher starts runtime/pythonw.exe in isolated mode. The packaged search path points to the bundled libraries and application. The GUI owns the preview, selection map and current findings. Background work reports progress through Qt signals. Large file parsers and model inference run in separate processes.

1. extract.py reads UTF-8, Word body XML or PDF text. The preview defines source offsets. Review the extracted layout.
2. prose.py identifies lines, possible exclusions and bounded targets. scan.py applies manual choices before tokenization. Nearby context cannot cross an excluded paragraph.
3. worker.py sends the preview and choices over a local pipe to the CPU process. model.py validates the pack and loads the classifier. Scoring sees only selected text.
4. scoring.py accounts for disjoint source words. desktop.py displays results. report.py writes a new PDF only when requested. storage.py checks local paths and sync hints.

## Repository map

| Area | Responsibility |
| --- | --- |
| src/research_dino_a | Reader, CLI, worker, extraction, registry and scoring |
| windows and scripts | Launcher source, setup wizard and PowerShell wrappers |
| tools | Packaging, guides, reference, studies and verification |
| tests and fixtures | Automated checks and synthetic examples |
| docs and root Markdown | Guides, evidence, roadmap, change log and operating rules |
| showcase | Reader tour, guide covers, sample report previews, evaluation chart and technical review |
| output | Selected build history and synthetic examples. Other local outputs stay ignored. |
| pyproject.toml and requirements lists | Package identity, installation and dependency pins |
| models, data, .venv | Ignored local packs, research data and dependencies |
| build, dist, tmp | Ignored tools, builds and scratch work |

AGENTS.md defines contributor rules. STATUS.md records actual verification. LICENSE covers original project code. Third-party materials keep their own terms.
