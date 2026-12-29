# Independent CPU pilot · aggregate results

These are research threshold decisions. The reader displays no flagged share. See the [prespecified plan](STUDY-PLAN.md) and [evaluation notes](EVALUATION.md).

## Coverage

| Test population | Inputs | Scored passages | Words | Evaluated | Unscored |
| --- | ---: | ---: | ---: | ---: | ---: |
| Separate PLOS abstracts | 40 | 40 | 7,570 | 7,570 | 0.00% |
| SciDet paired passages | 80 | 83 | 15,828 | 14,384 | 9.12% |
| Constructed mixed inputs | 4 | 8 | 1,434 | 1,430 | 0.28% |
| PLOS articles | 3 | 46 | 11,607 | 8,253 | 28.90% |

SciDet paired passages omitted 1,444 words for possible table.

SciDet paired passages had 10 inputs without evidence.

Constructed mixed inputs omitted 4 words for heading.

PLOS articles omitted 142 words for heading, 3 words for references heading, 3,209 words for references.

The pilot used 100 separate calibration papers. Unavailable full texts numbered 0. The test process recorded 0 intercepted Python network attempts.

## Held-out passage decisions

Each result uses a strict greater-than decision on a frozen research cutoff. The positive cases in this pilot are drafting from notes and generation from a topic. Both tasks have identical labels here. There is no test of grammar-only editing, human professional editing or substantial AI revisions. All inputs are English. A dash indicates unavailable information.

| Population | Target | TP | FP | TN | FN | Human FPR | Recall | Precision | Precision at 10% | Balanced accuracy | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Separate PLOS abstracts | 1% | 0 | 0 | 40 | 0 | 0.00% | — | — | — | — | — |
| Separate PLOS abstracts | 5% | 0 | 1 | 39 | 0 | 2.50% | — | — | — | — | — |
| SciDet paired passages | 1% | 19 | 0 | 45 | 19 | 0.00% | 50.00% | 100.00% | 100.00% | 75.00% | 66.67% |
| SciDet paired passages | 5% | 19 | 0 | 45 | 19 | 0.00% | 50.00% | 100.00% | 100.00% | 75.00% | 66.67% |
| Constructed mixed inputs | 1% | 2 | 0 | 4 | 2 | 0.00% | 50.00% | 100.00% | 100.00% | 75.00% | 66.67% |
| Constructed mixed inputs | 5% | 2 | 0 | 4 | 2 | 0.00% | 50.00% | 100.00% | 100.00% | 75.00% | 66.67% |
| PLOS articles | 1% | 0 | 0 | 46 | 0 | 0.00% | — | — | — | — | — |
| PLOS articles | 5% | 0 | 1 | 45 | 0 | 2.17% | — | — | — | — | — |

Precision at 10% uses an assumed deployment prevalence. The actual positive proportion is (TP + FN) divided by all scored passages in that row. Human FPR is FP / (FP + TN) here. Repeated passages from one article share a paper cluster.

## Paper-cluster intervals

The following 95% percentile intervals resample complete papers 1,000 times, conditional on the frozen threshold. Estimates with fewer than 90% defined draws are omitted. Sparse or unanimous observations can produce point intervals. They do not rule out errors in the population.

| Population | Target | FPR | Recall | Precision | Precision at 10% | Balanced accuracy | F1 |
| --- | ---: | --- | --- | --- | --- | --- | --- |
| Separate PLOS abstracts | 1% | 0.00% to 0.00% | — | — | — | — | — |
| Separate PLOS abstracts | 5% | 0.00% to 7.50% | — | — | — | — | — |
| SciDet paired passages | 1% | 0.00% to 0.00% | 34.21% to 67.57% | 100.00% to 100.00% | 100.00% to 100.00% | 67.11% to 83.78% | 50.98% to 80.65% |
| SciDet paired passages | 5% | 0.00% to 0.00% | 34.21% to 67.57% | 100.00% to 100.00% | 100.00% to 100.00% | 67.11% to 83.78% | 50.98% to 80.65% |
| Constructed mixed inputs | 1% | 0.00% to 0.00% | 0.00% to 100.00% | 100.00% to 100.00% | 100.00% to 100.00% | 50.00% to 100.00% | 0.00% to 100.00% |
| Constructed mixed inputs | 5% | 0.00% to 0.00% | 0.00% to 100.00% | 100.00% to 100.00% | 100.00% to 100.00% | 50.00% to 100.00% | 0.00% to 100.00% |
| PLOS articles | 1% | 0.00% to 0.00% | — | — | — | — | — |
| PLOS articles | 5% | 0.00% to 7.69% | — | — | — | — | — |

### Independent-binomial sensitivity check

Wilson 95% intervals are shown only for classes with one observation per paper. A narrow bootstrap interval at the boundary is not grounds for a release.

| Population | Target | FPR | Recall |
| --- | ---: | --- | --- |
| Separate PLOS abstracts | 1% | 0.00% to 8.76% | — |
| Separate PLOS abstracts | 5% | 0.44% to 12.88% | — |
| Constructed mixed inputs | 1% | 0.00% to 48.99% | 15.00% to 85.00% |
| Constructed mixed inputs | 5% | 0.00% to 48.99% | 15.00% to 85.00% |

## Human article risk

An article counts once if any scored passage exceeded the cutoff. Only extracted article prose is evaluated. A paper with no evidence is omitted and reported above.

| Target | Articles with a false flag | Article rate | Wilson 95% | False flags per article |
| ---: | ---: | ---: | --- | ---: |
| 1% | 0 / 3 | 0.00% | 0.00% to 56.15% | 0.00 |
| 5% | 1 / 3 | 33.33% | 6.15% to 79.23% | 0.33 |

## Subgroups

These descriptive cells overlap across breakdowns and should never be summed across categories. Length means unique target words. SciDet uses the source section for both variants. Full articles carry the body label. The single language gives no cross-language estimate.

### Separate PLOS abstracts

| Subgroup | Human / AI passages | FPR at 1% | Recall at 1% | FPR at 5% | Recall at 5% |
| --- | ---: | ---: | ---: | ---: | ---: |
| section · abstract | 40 / 0 | 0.00% | — | 2.50% | — |
| length · 100-199 | 22 / 0 | 0.00% | — | 4.55% | — |
| length · 200+ | 18 / 0 | 0.00% | — | 0.00% | — |
| language · en | 40 / 0 | 0.00% | — | 2.50% | — |
| label · human | 40 / 0 | 0.00% | — | 2.50% | — |

### SciDet paired passages

| Subgroup | Human / AI passages | FPR at 1% | Recall at 1% | FPR at 5% | Recall at 5% |
| --- | ---: | ---: | ---: | ---: | ---: |
| section · body | 18 / 15 | 0.00% | 33.33% | 0.00% | 33.33% |
| section · conclusion | 1 / 1 | 0.00% | 100.00% | 0.00% | 100.00% |
| section · discussion | 2 / 1 | 0.00% | 100.00% | 0.00% | 100.00% |
| section · introduction | 9 / 8 | 0.00% | 50.00% | 0.00% | 50.00% |
| section · methods | 5 / 5 | 0.00% | 60.00% | 0.00% | 60.00% |
| section · results | 10 / 8 | 0.00% | 62.50% | 0.00% | 62.50% |
| length · 100-199 | 24 / 23 | 0.00% | 39.13% | 0.00% | 39.13% |
| length · 200+ | 14 / 14 | 0.00% | 71.43% | 0.00% | 71.43% |
| length · <100 | 7 / 1 | 0.00% | 0.00% | 0.00% | 0.00% |
| language · en | 45 / 38 | 0.00% | 50.00% | 0.00% | 50.00% |
| label · generated | 0 / 20 | — | 95.00% | — | 95.00% |
| label · human | 45 / 0 | 0.00% | — | 0.00% | — |
| label · notes | 0 / 18 | — | 0.00% | — | 0.00% |

### Constructed mixed inputs

| Subgroup | Human / AI passages | FPR at 1% | Recall at 1% | FPR at 5% | Recall at 5% |
| --- | ---: | ---: | ---: | ---: | ---: |
| section · body | 1 / 1 | 0.00% | 0.00% | 0.00% | 0.00% |
| section · discussion | 1 / 1 | 0.00% | 100.00% | 0.00% | 100.00% |
| section · methods | 2 / 2 | 0.00% | 50.00% | 0.00% | 50.00% |
| length · 100-199 | 2 / 3 | 0.00% | 33.33% | 0.00% | 33.33% |
| length · 200+ | 2 / 1 | 0.00% | 100.00% | 0.00% | 100.00% |
| language · en | 4 / 4 | 0.00% | 50.00% | 0.00% | 50.00% |
| label · generated | 0 / 2 | — | 100.00% | — | 100.00% |
| label · human | 4 / 0 | 0.00% | — | 0.00% | — |
| label · notes | 0 / 2 | — | 0.00% | — | 0.00% |

### PLOS articles

| Subgroup | Human / AI passages | FPR at 1% | Recall at 1% | FPR at 5% | Recall at 5% |
| --- | ---: | ---: | ---: | ---: | ---: |
| section · body | 46 / 0 | 0.00% | — | 2.17% | — |
| length · 100-199 | 11 / 0 | 0.00% | — | 9.09% | — |
| length · 200+ | 19 / 0 | 0.00% | — | 0.00% | — |
| length · <100 | 16 / 0 | 0.00% | — | 0.00% | — |
| language · en | 46 / 0 | 0.00% | — | 2.17% | — |
| label · human | 46 / 0 | 0.00% | — | 2.17% | — |

## Reproducibility

Protocol SHA-256 `9251c5888b4c6f0d353bacdfe022af58761b8c07323fb531e6c6859024d67fac`.

The three article XML digests in sampling order are recorded below.

- `2d7d34dc27e3b5e42062a03a7c77d0876b0585f7d2c397ce438e15f8d8998adb`
- `a92e1c86bef4c745522cb0a22b8d6cc1a0cf1b3b8d633d566b4da7d8dae23adb`
- `0e658110fd18a141549e16daba0023d174f16713a2bdb92bc6d216e99759b087`
