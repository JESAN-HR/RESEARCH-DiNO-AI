# How the writing task changed detection

[Showcase](../README.md) · [Technical review →](../technical-review/README.md)

In the v0.3.0 pilot, Desklib detected **22 of 32 drafts generated from a topic** and **5 of 32 drafts generated from research notes**. Each generator worked on the same 16 source papers across eight disciplines.

![Drafts detected out of 16 for DeepSeek and Qwen respectively. Notes 0 and 5, topic 6 and 16, rewriting 1 and 4, continuation 9 and 16.](drafts-by-task.svg)

The chart counts a draft once if any passage crossed the experimental cutoff. Some drafts spanned more than one passage. Each generator contributed 16 drafts per task, so a single example changes its rate by 6.25 percentage points.

## What the numbers mean

| Question | Observation |
| --- | --- |
| How often did the detector find known AI assistance? | Across all four tasks, 57 of 132 assisted **passages** crossed the cutoff. Recall was 43.18%. |
| How often did human text trigger it? | Zero of 17 human passages crossed the cutoff. With just 16 source papers, the study cannot establish a reliable false-alarm rate. |
| Where did the 5% target come from? | The study used 40 separate human papers to choose a cutoff. The target does not guarantee the false-alarm rate on future work. |
| What does this tell me about my own paper? | A low response can miss assistance. A high response cannot establish authorship. The desktop app leaves the research cutoff and AI percentages disabled. |

The examples in the [screenshot tour](../screenshots/README.md) and [PDF comparison](../sample-reports/README.md) demonstrate how the interface works. They did not supply the benchmark results.

[Plain-language findings](../../DETECTION-PERFORMANCE.md) · [Study design](../../docs/CROSSED-PLAN.md) · [Counts and confidence intervals](../../docs/CROSSED-RESULTS.md)
