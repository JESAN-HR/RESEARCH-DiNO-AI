# v0.3.0 crossed diagnostic

Private pilot, no deployed cutoff. See the [locked design](CROSSED-PLAN.md). The same 16 sources were used across two generators and four tasks. The benchmark has eight machine variants per human source. This makes precision, accuracy and AUPRC highly sensitive to the artificial prevalence. Different tokenizers divide the same documents into different numbers of passages. No causal effect or deployment accuracy is established.

## Main results

All machine conditions count as assistance. FPR targets were set on a separate 40-paper calibration set. FPR in these tables is the observed rate on held-out human passages. Neither target is guaranteed. Precision and recall use the observed sample mix. A dash or n/a denotes an unavailable estimate.

| Model | Target | TP | FP | TN | FN | Accuracy | Precision | Recall | F1 | Balanced | FPR | FNR | AUROC | AUPRC |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Desklib FP32 | 1.00% | 51 | 0 | 17 | 81 | 45.64% | 100.00% | 38.64% | 55.74% | 69.32% | 0.00% | 61.36% | 0.8409 | 0.9776 |
| Desklib FP32 | 5.00% | 57 | 0 | 17 | 75 | 49.66% | 100.00% | 43.18% | 60.32% | 71.59% | 0.00% | 56.82% | 0.8409 | 0.9776 |
| Tamarillo Tiny ONNX | 1.00% | 22 | 0 | 16 | 108 | 26.03% | 100.00% | 16.92% | 28.95% | 58.46% | 0.00% | 83.08% | 0.4817 | 0.9084 |
| Tamarillo Tiny ONNX | 5.00% | 68 | 11 | 5 | 62 | 50.00% | 86.08% | 52.31% | 65.07% | 41.78% | 68.75% | 47.69% | 0.4817 | 0.9084 |
| GPTTrace Ettin INT8 | 1.00% | 77 | 7 | 9 | 53 | 58.90% | 91.67% | 59.23% | 71.96% | 57.74% | 43.75% | 40.77% | 0.6091 | 0.9409 |
| GPTTrace Ettin INT8 | 5.00% | 81 | 9 | 7 | 49 | 60.27% | 90.00% | 62.31% | 73.64% | 53.03% | 56.25% | 37.69% | 0.6091 | 0.9409 |

| Model | Target | Strict cutoff | Calibration hits | Human papers with a hit | Notes + topic recall |
| --- | --- | --- | --- | --- | --- |
| Desklib FP32 | 1.00% | 0.9996657371520996 | 0 | 0/16 | 40.62% |
| Desklib FP32 | 5.00% | 0.9987475872039795 | 2 | 0/16 | 42.19% |
| Tamarillo Tiny ONNX | 1.00% | 0.5346848739126484 | 0 | 0/16 | 14.06% |
| Tamarillo Tiny ONNX | 5.00% | 0.021442868439770394 | 2 | 11/16 | 48.44% |
| GPTTrace Ettin INT8 | 1.00% | 0.0020450825498267854 | 0 | 7/16 | 56.25% |
| GPTTrace Ettin INT8 | 5.00% | 0.0012352231166793065 | 2 | 9/16 | 59.38% |

Paper hits refer only to sampled source paragraphs. No new full-article trial. With only 16 independent human paper groups, even zero events allows a Wilson 95% upper limit of about 19.36%. No low-risk claim is justified.

## Coverage and CPU cost

| Model | Inputs | Passages | Scored / total words | Coverage | Load s | Test s | Words/s | Peak MiB | Pack bytes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Desklib FP32 | 144 | 149 | 23822/23822 | 100.00% | 8.92 | 378.76 | 62.9 | 1827 | 1747231135 |
| Tamarillo Tiny ONNX | 144 | 146 | 23822/23822 | 100.00% | 1.40 | 12.74 | 1869.4 | 502 | 131959559 |
| GPTTrace Ettin INT8 | 144 | 146 | 23822/23822 | 100.00% | 2.26 | 94.70 | 251.5 | 564 | 154944333 |

Load includes model initialization and validation after the corpus audit. Test seconds cover the 144 matched inputs only. Peak working set spans the whole process, including the data audit. The reference ran four threads and ONNX ran two. Other tasks overlapped. These observations are not a controlled backend speed comparison.

## Generator and task

Each count below is the number of complete source families with at least one positive response in the indicated condition. Use this table to compare matched sources. Passage-level numbers below can be larger when one source produces multiple windows.

| Model | Target | Task | Complete | DeepSeek | Qwen | Qwen minus DeepSeek |
| --- | --- | --- | --- | --- | --- | --- |
| Desklib FP32 | 1.00% | notes | 16 | 0 | 5 | 5 |
| Desklib FP32 | 1.00% | topic | 16 | 5 | 16 | 11 |
| Desklib FP32 | 1.00% | direct_rewrite | 16 | 0 | 2 | 2 |
| Desklib FP32 | 1.00% | continuation | 16 | 7 | 16 | 9 |
| Desklib FP32 | 5.00% | notes | 16 | 0 | 5 | 5 |
| Desklib FP32 | 5.00% | topic | 16 | 6 | 16 | 10 |
| Desklib FP32 | 5.00% | direct_rewrite | 16 | 1 | 4 | 3 |
| Desklib FP32 | 5.00% | continuation | 16 | 9 | 16 | 7 |
| Tamarillo Tiny ONNX | 1.00% | notes | 16 | 0 | 1 | 1 |
| Tamarillo Tiny ONNX | 1.00% | topic | 16 | 0 | 8 | 8 |
| Tamarillo Tiny ONNX | 1.00% | direct_rewrite | 16 | 1 | 3 | 2 |
| Tamarillo Tiny ONNX | 1.00% | continuation | 16 | 0 | 9 | 9 |
| Tamarillo Tiny ONNX | 5.00% | notes | 16 | 10 | 6 | -4 |
| Tamarillo Tiny ONNX | 5.00% | topic | 16 | 4 | 11 | 7 |
| Tamarillo Tiny ONNX | 5.00% | direct_rewrite | 16 | 11 | 7 | -4 |
| Tamarillo Tiny ONNX | 5.00% | continuation | 16 | 3 | 14 | 11 |
| GPTTrace Ettin INT8 | 1.00% | notes | 16 | 9 | 8 | -1 |
| GPTTrace Ettin INT8 | 1.00% | topic | 16 | 5 | 14 | 9 |
| GPTTrace Ettin INT8 | 1.00% | direct_rewrite | 16 | 7 | 8 | 1 |
| GPTTrace Ettin INT8 | 1.00% | continuation | 16 | 8 | 16 | 8 |
| GPTTrace Ettin INT8 | 5.00% | notes | 16 | 9 | 8 | -1 |
| GPTTrace Ettin INT8 | 5.00% | topic | 16 | 7 | 14 | 7 |
| GPTTrace Ettin INT8 | 5.00% | direct_rewrite | 16 | 8 | 9 | 1 |
| GPTTrace Ettin INT8 | 5.00% | continuation | 16 | 8 | 16 | 8 |

## Desklib FP32

Paper bootstrap intervals use 1,000 paired resamples conditional on the fitted threshold. Degenerate intervals are not guarantees. No interval accounts for calibration set uncertainty.

| Metric | Lower 95% | Upper 95% |
| --- | --- | --- |
| auroc | 78.58% | 89.84% |
| auprc | 96.80% | 98.66% |
| 0.01/accuracy | 38.96% | 53.29% |
| 0.01/precision | 100.00% | 100.00% |
| 0.01/recall | 30.88% | 47.01% |
| 0.01/f1 | 47.19% | 63.96% |
| 0.01/balanced_accuracy | 65.44% | 73.51% |
| 0.01/fpr | 0.00% | 0.00% |
| 0.01/fnr | 52.34% | 69.12% |
| 0.05/accuracy | 42.18% | 58.00% |
| 0.05/precision | 100.00% | 100.00% |
| 0.05/recall | 34.33% | 52.99% |
| 0.05/f1 | 51.11% | 69.27% |
| 0.05/balanced_accuracy | 67.16% | 76.49% |
| 0.05/fpr | 0.00% | 0.00% |
| 0.05/fnr | 46.97% | 65.62% |

Lengths are under 100, 100 to 199, and at least 200 target words. Groups overlap. Drafting includes only human, topic and notes.

| Group | Human | Machine | FPR at 1% | Recall at 1% | FPR at 5% | Recall at 5% |
| --- | --- | --- | --- | --- | --- | --- |
| deepseek/continuation | 0 | 16 | n/a | 43.75% | n/a | 56.25% |
| deepseek/direct_rewrite | 0 | 17 | n/a | 0.00% | n/a | 5.88% |
| deepseek/notes | 0 | 16 | n/a | 0.00% | n/a | 0.00% |
| deepseek/topic | 0 | 16 | n/a | 31.25% | n/a | 37.50% |
| discipline/cs | 3 | 18 | 0.00% | 38.89% | 0.00% | 38.89% |
| discipline/econ | 2 | 16 | 0.00% | 37.50% | 0.00% | 37.50% |
| discipline/eess | 2 | 16 | 0.00% | 43.75% | 0.00% | 50.00% |
| discipline/math | 2 | 16 | 0.00% | 25.00% | 0.00% | 25.00% |
| discipline/physics | 2 | 18 | 0.00% | 33.33% | 0.00% | 50.00% |
| discipline/q-bio | 2 | 16 | 0.00% | 31.25% | 0.00% | 37.50% |
| discipline/q-fin | 2 | 16 | 0.00% | 50.00% | 0.00% | 50.00% |
| discipline/stat | 2 | 16 | 0.00% | 50.00% | 0.00% | 56.25% |
| drafting | 17 | 64 | 0.00% | 40.62% | 0.00% | 42.19% |
| human | 17 | 0 | 0.00% | n/a | 0.00% | n/a |
| length/long | 4 | 26 | 0.00% | 34.62% | 0.00% | 34.62% |
| length/medium | 12 | 101 | 0.00% | 41.58% | 0.00% | 46.53% |
| length/short | 1 | 5 | 0.00% | 0.00% | 0.00% | 20.00% |
| qwen/continuation | 0 | 16 | n/a | 100.00% | n/a | 100.00% |
| qwen/direct_rewrite | 0 | 19 | n/a | 10.53% | n/a | 21.05% |
| qwen/notes | 0 | 16 | n/a | 31.25% | n/a | 31.25% |
| qwen/topic | 0 | 16 | n/a | 100.00% | n/a | 100.00% |

Constructed check only. 1805 of 1809 words scored across 4 splices.

| Target | TP | FP | TN | FN |
| --- | --- | --- | --- | --- |
| 1.00% | 0 | 0 | 6 | 5 |
| 5.00% | 0 | 0 | 6 | 5 |

## Tamarillo Tiny ONNX

Paper bootstrap intervals use 1,000 paired resamples conditional on the fitted threshold. Degenerate intervals are not guarantees. No interval accounts for calibration set uncertainty.

| Metric | Lower 95% | Upper 95% |
| --- | --- | --- |
| auroc | 37.55% | 57.16% |
| auprc | 87.95% | 92.98% |
| 0.01/accuracy | 19.86% | 32.64% |
| 0.01/precision | 100.00% | 100.00% |
| 0.01/recall | 10.00% | 24.24% |
| 0.01/f1 | 18.18% | 39.02% |
| 0.01/balanced_accuracy | 55.00% | 62.12% |
| 0.01/fpr | 0.00% | 0.00% |
| 0.01/fnr | 75.38% | 89.84% |
| 0.05/accuracy | 40.28% | 59.03% |
| 0.05/precision | 84.06% | 88.46% |
| 0.05/recall | 38.46% | 64.39% |
| 0.05/f1 | 53.26% | 73.68% |
| 0.05/balanced_accuracy | 35.53% | 48.75% |
| 0.05/fpr | 43.75% | 87.50% |
| 0.05/fnr | 35.61% | 61.54% |

Lengths are under 100, 100 to 199, and at least 200 target words. Groups overlap. Drafting includes only human, topic and notes.

| Group | Human | Machine | FPR at 1% | Recall at 1% | FPR at 5% | Recall at 5% |
| --- | --- | --- | --- | --- | --- | --- |
| deepseek/continuation | 0 | 16 | n/a | 0.00% | n/a | 18.75% |
| deepseek/direct_rewrite | 0 | 16 | n/a | 6.25% | n/a | 68.75% |
| deepseek/notes | 0 | 16 | n/a | 0.00% | n/a | 62.50% |
| deepseek/topic | 0 | 16 | n/a | 0.00% | n/a | 25.00% |
| discipline/cs | 2 | 16 | 0.00% | 12.50% | 0.00% | 12.50% |
| discipline/econ | 2 | 16 | 0.00% | 18.75% | 50.00% | 43.75% |
| discipline/eess | 2 | 16 | 0.00% | 37.50% | 100.00% | 75.00% |
| discipline/math | 2 | 16 | 0.00% | 0.00% | 100.00% | 68.75% |
| discipline/physics | 2 | 18 | 0.00% | 22.22% | 100.00% | 72.22% |
| discipline/q-bio | 2 | 16 | 0.00% | 0.00% | 50.00% | 31.25% |
| discipline/q-fin | 2 | 16 | 0.00% | 12.50% | 100.00% | 75.00% |
| discipline/stat | 2 | 16 | 0.00% | 31.25% | 50.00% | 37.50% |
| drafting | 16 | 64 | 0.00% | 14.06% | 68.75% | 48.44% |
| human | 16 | 0 | 0.00% | n/a | 68.75% | n/a |
| length/long | 4 | 26 | 0.00% | 7.69% | 50.00% | 34.62% |
| length/medium | 12 | 101 | 0.00% | 18.81% | 75.00% | 55.45% |
| length/short | 0 | 3 | n/a | 33.33% | n/a | 100.00% |
| qwen/continuation | 0 | 16 | n/a | 56.25% | n/a | 87.50% |
| qwen/direct_rewrite | 0 | 18 | n/a | 16.67% | n/a | 50.00% |
| qwen/notes | 0 | 16 | n/a | 6.25% | n/a | 37.50% |
| qwen/topic | 0 | 16 | n/a | 50.00% | n/a | 68.75% |

Constructed check only. 1805 of 1809 words scored across 4 splices.

| Target | TP | FP | TN | FN |
| --- | --- | --- | --- | --- |
| 1.00% | 0 | 1 | 3 | 4 |
| 5.00% | 3 | 4 | 0 | 1 |

## GPTTrace Ettin INT8

Paper bootstrap intervals use 1,000 paired resamples conditional on the fitted threshold. Degenerate intervals are not guarantees. No interval accounts for calibration set uncertainty.

| Metric | Lower 95% | Upper 95% |
| --- | --- | --- |
| auroc | 52.49% | 68.85% |
| auprc | 92.35% | 95.67% |
| 0.01/accuracy | 50.69% | 66.89% |
| 0.01/precision | 88.42% | 95.77% |
| 0.01/recall | 48.46% | 70.00% |
| 0.01/f1 | 63.92% | 78.92% |
| 0.01/balanced_accuracy | 48.44% | 67.42% |
| 0.01/fpr | 18.75% | 68.75% |
| 0.01/fnr | 30.00% | 51.54% |
| 0.05/accuracy | 51.37% | 68.92% |
| 0.05/precision | 86.67% | 93.98% |
| 0.05/recall | 51.54% | 72.66% |
| 0.05/f1 | 65.33% | 80.51% |
| 0.05/balanced_accuracy | 42.97% | 64.28% |
| 0.05/fpr | 31.25% | 75.00% |
| 0.05/fnr | 27.34% | 48.46% |

Lengths are under 100, 100 to 199, and at least 200 target words. Groups overlap. Drafting includes only human, topic and notes.

| Group | Human | Machine | FPR at 1% | Recall at 1% | FPR at 5% | Recall at 5% |
| --- | --- | --- | --- | --- | --- | --- |
| deepseek/continuation | 0 | 16 | n/a | 50.00% | n/a | 50.00% |
| deepseek/direct_rewrite | 0 | 16 | n/a | 43.75% | n/a | 50.00% |
| deepseek/notes | 0 | 16 | n/a | 56.25% | n/a | 56.25% |
| deepseek/topic | 0 | 16 | n/a | 31.25% | n/a | 43.75% |
| discipline/cs | 2 | 16 | 50.00% | 43.75% | 50.00% | 43.75% |
| discipline/econ | 2 | 16 | 50.00% | 56.25% | 100.00% | 62.50% |
| discipline/eess | 2 | 16 | 50.00% | 68.75% | 100.00% | 68.75% |
| discipline/math | 2 | 16 | 100.00% | 75.00% | 100.00% | 75.00% |
| discipline/physics | 2 | 18 | 0.00% | 55.56% | 0.00% | 55.56% |
| discipline/q-bio | 2 | 16 | 0.00% | 31.25% | 0.00% | 43.75% |
| discipline/q-fin | 2 | 16 | 50.00% | 68.75% | 50.00% | 68.75% |
| discipline/stat | 2 | 16 | 50.00% | 75.00% | 50.00% | 81.25% |
| drafting | 16 | 64 | 43.75% | 56.25% | 56.25% | 59.38% |
| human | 16 | 0 | 43.75% | n/a | 56.25% | n/a |
| length/long | 4 | 26 | 50.00% | 50.00% | 50.00% | 50.00% |
| length/medium | 12 | 101 | 41.67% | 60.40% | 58.33% | 64.36% |
| length/short | 0 | 3 | n/a | 100.00% | n/a | 100.00% |
| qwen/continuation | 0 | 16 | n/a | 100.00% | n/a | 100.00% |
| qwen/direct_rewrite | 0 | 18 | n/a | 55.56% | n/a | 61.11% |
| qwen/notes | 0 | 16 | n/a | 50.00% | n/a | 50.00% |
| qwen/topic | 0 | 16 | n/a | 87.50% | n/a | 87.50% |

Constructed check only. 1805 of 1809 words scored across 4 splices.

| Target | TP | FP | TN | FN |
| --- | --- | --- | --- | --- |
| 1.00% | 2 | 2 | 2 | 3 |
| 5.00% | 2 | 3 | 1 | 3 |

## Evidence identity

Cohort digest 9dcb1336934fc2e3478e65de8d998be4d682e9abca9cfd1764a21cca7f69f877.

Plan digest with LF line endings 45aee0d20d8077fe720e2b229ac2c8fb4cbc4ac701d1b4084707bc1524fb0115.

Source text stays in the local public-data cache. No individual scores are saved. Author linkage for SciDet and detector training overlap remain unknown. Professional editing, grammar-only correction, known writer background and natural mixed writing are unmeasured.
