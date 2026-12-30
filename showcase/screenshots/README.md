# Inside the Windows reader

[Showcase](../README.md) · [Compare PDF exports →](../sample-reports/README.md)

These are native v0.3.0 desktop captures of one synthetic draft. The theme changes between views. The document stays the same.

## 1. Select the writing

In the right panel, **Methods** and **Results** are unchecked. The three prose paragraphs are selected. The preview keeps all five paragraphs visible so you can check what the reader skipped.

![Light mode with the 171-word preview and its five selection rows](../../docs/screenshots/selection.png)

## 2. Check the result

The reader grouped the prose into two passages of 78 and 91 words. The two one-word headings account for the difference between 171 preview words and 169 analyzed words. The raw values beside the passages are experimental model responses.

![Dark mode showing two analyzed passages, two excluded headings and no flagged percentage](../../docs/screenshots/analysis.png)

## 3. Decide what to export

**Summary only** leaves out excerpts and replaces section headings with numbers. Leave **Include excluded excerpts this time** unchecked to keep excluded text out of a full report. The [PDF examples](../sample-reports/README.md) use a separate exercise designed to test those choices.

[Capture procedure](../../tools/capture.py) · [Selection and keyboard controls](../../docs/03-USER-MANUAL.md)
