# RESEARCH-DiNO-A! · Windows build history

We built three Windows versions. The first ran a local detector on a CPU. The second fixed what happened to unchecked paragraphs. The third added a native launcher, an offline installer and built-in help.

| Build | What changed for the reader | Evidence |
| --- | --- | --- |
| [v0.1.0](v0.1.0/README.md) | Open a document, review paragraphs, run a CPU scan and save a report. | [Original CPU comparison](../docs/EVALUATION.md#local-observations) |
| [v0.2.0](v0.2.0/README.md) | Repeat a scan without losing selections. Withhold unchecked excerpts by default. | [Full report](v0.2.0/full.pdf) · [Summary](v0.2.0/summary.pdf) |
| [v0.3.0](v0.3.0/README.md) | Launch from an EXE, read help offline and analyze mathematical prose with vertical bars. | [Desktop screenshot](../docs/screenshots/analysis.png) · [Final checks](../FINAL-REPORT.md) |

![RESEARCH-DiNO-A! v0.3.0 showing analyzed and excluded passages in a synthetic classroom example](../docs/screenshots/analysis.png)

## What stayed the same

All three builds used Desklib Academic v1.01 FP32 on the CPU. Each build's eight local model files matched the pinned hashes. The application changed while the model stayed fixed. The version numbers do not indicate increasing detection accuracy. See [what the benchmark measured](../DETECTION-PERFORMANCE.md).

## About these records

Each version page includes SHA-256 checksums computed from selected files in the corresponding preserved Windows build. The PDFs use synthetic text. The application binaries, model weights and working archives remain private. The latest installer still needs a full installation and removal test on a clean, disconnected Windows system.

[Project overview](../README.md) · [Changelog](../CHANGELOG.md) · [Model registry](../docs/MODELS.md)
