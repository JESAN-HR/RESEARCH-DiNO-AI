# How much AI writing did RESEARCH-DiNO-A! detect?

In the **v0.3.0 pilot**, the model detected **57 of 132 AI-generated or AI-assisted passages (43.18%)** and missed 75. This measure is called *recall*. It tells us how often the model detected known AI assistance in this test. It cannot tell you what percentage of your paper was written by AI.

**Drafting from research notes was especially hard to detect.** When both generators wrote from notes, the model detected only **5 of 32 drafts**. It missed the other 27.

## Results by writing task

The study used 16 source papers across eight disciplines. DeepSeek and Qwen each performed the same four tasks for every source. The detector was Desklib Academic v1.01 FP32 running on a CPU.

| Writing task | DeepSeek detected | Qwen detected | Combined |
| --- | ---: | ---: | ---: |
| Draft from research notes | 0/16 (0%) | 5/16 (31.25%) | **5/32 (15.63%)** |
| Generate from a topic | 6/16 (37.50%) | 16/16 (100%) | **22/32 (68.75%)** |
| Rewrite an existing passage | 1/16 (6.25%) | 4/16 (25%) | **5/32 (15.63%)** |
| Continue an existing passage | 9/16 (56.25%) | 16/16 (100%) | **25/32 (78.13%)** |

**Why are there 128 drafts but 132 passages?** The reader split some longer drafts into multiple passages. The table counts each draft once if any of its passages crossed the research cutoff. The 43.18% figure counts each passage separately.

The same generator could produce very different results across tasks. For example, the model detected all 16 Qwen topic drafts but only 5 of its 16 drafts from notes. With just 16 examples per condition, even a perfect result in one row gives little assurance about a new paper.

## How often did the model flag human writing?

**None of the 17 human passages** from the 16 test papers crossed the cutoff. That sample is too small to establish a low false-alarm rate. The study tested selected passages, so it also cannot establish how often an entire human-written paper would receive a flag.

The researchers set two experimental cutoffs using 40 separate human-written papers. The targets describe the false-positive rates they aimed for during calibration. They do not guarantee those rates on new writing.

| False-positive target | AI-assisted passages detected | Human passages flagged |
| --- | ---: | ---: |
| 5% (used above) | 57/132 (43.18%) | 0/17 |
| 1% (stricter) | 51/132 (38.64%) | 0/17 |

At the 5% target, the estimated 95% confidence interval for recall was **34.33% to 52.99%**. The study calculated this range by resampling papers while holding the cutoff fixed. It does not account for uncertainty in choosing the cutoff.

## What does this mean for my paper?

- **A low score can miss AI assistance.** This was common when a generator drafted text from research notes.
- **A high score cannot establish authorship.** It tells you how strongly the model responded to a passage. Multiplying that score by 100 cannot tell you how many words AI wrote.
- **Coverage tells you how much text the reader analyzed.** It says nothing about who wrote those words.

The desktop app uses neither research cutoff. It displays experimental model responses and keeps AI-written percentages disabled. Use the results to guide a closer reading. Never use them alone to accuse a writer, assign a grade or make a disciplinary decision.

## Study references

Read the [study design](docs/CROSSED-PLAN.md), [full results and confidence intervals](docs/CROSSED-RESULTS.md) and [detection methodology](docs/10-DETECTION-METHODOLOGY.md). The results above summarize the existing v0.3.0 benchmark.

[Back to the project overview](README.md)
