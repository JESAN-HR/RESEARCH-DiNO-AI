# Technical review · Windows v0.3.0

[Showcase](../README.md) · [Three Windows builds](../../output/README.md) · [Engineering report](../../FINAL-REPORT.md)

## Follow one unchecked paragraph

1. **Import.** The [extractor](../../src/research_dino_a/extract.py) reads the document locally. The viewer keeps the paragraph visible so the reader can review its position.
2. **Select.** The [desktop reader](../../src/research_dino_a/desktop.py) stores the choice for this revision. The [local worker](../../src/research_dino_a/worker.py) receives the preview and choices to preserve source positions.
3. **Analyze.** The [scan pipeline](../../src/research_dino_a/scan.py) skips the unchecked paragraph and prevents its text from serving as context. Only selected writing reaches the [CPU classifier](../../src/research_dino_a/model.py).
4. **Export.** The [report writer](../../src/research_dino_a/report.py) omits the unchecked text by default. A summary omits all manuscript excerpts. The [repeat-scan regression tests](../../tests/test_repeat.py) cover this behavior.

## What the engineering checks established

| Check | Recorded evidence | Limit |
| --- | --- | --- |
| Windows reader | 70 tests passed. The portable app opened and closed twice. | Tests ran on the development PC. |
| Model integrity | All eight Desklib files matched their registered digests. The CPU adapter matched the reference on the fixed demo. | Implementation agreement cannot establish detection accuracy. |
| Cancellation | After cancelling, the reader completed a retry on 10,000 synthetic words. | One workload cannot establish a speed guarantee. |
| Network activity | No intercepted Python attempts and no TCP/UDP endpoints observed across 561 process samples. | Sampling can miss short connections. The host remained connected. |
| Packaging | All 21,650 portable files matched the inventory. Setup passed temporary extraction. | Clean offline installation, shortcuts, removal and reinstallation still need testing. |

The Windows packages remain private and unsigned. The [dependency review](../../docs/THIRD-PARTY-REVIEW.md) records outstanding redistribution checks.

[Architecture](../../docs/09-ARCHITECTURE.md) · [Verification commands](../../STATUS.md) · [Release checklist](../../docs/15-RELEASE-CHECKLIST.md) · [Detection results](../evaluation/README.md)
