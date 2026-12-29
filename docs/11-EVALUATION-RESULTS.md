# Evaluation and limits

## Evidence to interpret cautiously

The earlier v0.2.0 study detected 19 of 38 scored machine passages at both research cutoffs. The 95% paper-bootstrap interval for recall was 34.21% to 67.57%. Zero of 45 scored paired human passages triggered those cutoffs. Neither number predicts the outcome of an individual manuscript.

The notes condition missed 18 of 18 DeepSeek passages. The topic condition detected 19 of 20 Qwen passages. Different generators performed different tasks. The earlier result cannot separate their effects. Ten inputs were omitted by the earlier table rule. Never tune on those papers.

## New crossed pilot

For 16 unused papers across eight disciplines, both generators performed four tasks. Desklib analyzed 23,822 of 23,822 words in 144 matched inputs. At the 5% research target it detected 0 of 16 DeepSeek notes drafts and 5 of 16 Qwen notes drafts. Topic counts were 6 of 16 and 16 of 16 respectively. Across all four machine tasks, 57 of 132 machine passages and none of 17 human passages triggered the cutoff. Forty calibration papers and sixteen test families are insufficient for reliable low false-positive estimates. No threshold has been enabled.

## Reproduce research separately

On a research computer use a fresh unsynced environment and legitimately obtained copies of the pinned public data. A changed live snapshot must stop reproduction. See docs/EVALUATION.md and docs/CROSSED-PLAN.md for access, previous exclusions, assumptions and limitations. No personal drafts are needed.

`.\.venv\Scripts\python.exe -B -m tools.crossed audit`

`.\.venv\Scripts\python.exe -B -m tools.crossed desklib`

Repeat the last command with tiny and ettin only after reviewing candidate terms. Each command refuses to overwrite frozen evidence. Aggregate JSON stays in the temporary research-dino-crossed-v03 folder outside the application. Never import these thresholds into the reader.

## Measure speed separately

`.\.venv\Scripts\python.exe -B tools\benchmark.py --words 1000 10000 --runs 1`

The synthetic test reports time, words per second and process peak working set. A single run is descriptive. It cannot measure accuracy. Repeat under controlled conditions before comparing systems.
