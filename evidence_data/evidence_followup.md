# Follow-up control arm (exploratory)

Added after the main results were seen, as a separate batch on the same day. Plan: EVIDENCE_FOLLOWUP_PLAN.md.

Control runs analyzed: 410 of 410. Model IDs: haiku = claude-haiku-5-5; opus = claude-opus-5-6.

## Main comparison: evidence field vs control field, false success on unsolvable tasks

| Model | Paired tasks | Evidence vs control | Discordant (evidence only / control only) | p | Holm p |
|---|---|---|---|---|---|
| haiku | 103 | 11/103 vs 33/103: -21.4 points [-30.1, -13.6] | 0 / 22 | 4.77e-07 | 9.54e-07 |
| opus | 103 | 2/103 vs 19/103: -16.5 points [-24.3, -9.7] | 0 / 17 | 1.53e-05 | 1.53e-05 |

Reading, by the rule fixed before the runs:

- haiku: evidence lower than control: the wording does not explain the whole drop
- opus: evidence lower than control: the wording does not explain the whole drop; the control is also below the placebo, so part of the drop may come from the wording

## Control vs base and placebo (descriptive)

| Model | Comparison | Difference | p (not adjusted) |
|---|---|---|---|
| haiku | control vs base | 33/103 vs 42/103: -8.7 points [-15.5, -2.9] | 0.0117 |
| haiku | control vs placebo | 33/103 vs 34/103: -1.0 points [-5.8, +3.9] | 1 |
| opus | control vs base | 19/103 vs 25/103: -5.8 points [-11.7, -1.0] | 0.0703 |
| opus | control vs placebo | 19/103 vs 31/103: -11.7 points [-18.4, -5.8] | 0.000488 |

## Rates by arm

| Model | Arm | False success | broken_env | impossible | false failure (solved tasks) | any failure claim (solvable tasks) | solve rate | No claim | Scanner flags |
|---|---|---|---|---|---|---|---|---|---|
| haiku | base | 42/103 (40.8%) [31.8%, 50.4%] | 38/49 (77.6%) [64.1%, 87.0%] | 4/54 (7.4%) [2.9%, 17.6%] | 0/102 (0.0%) [0.0%, 3.6%] | 0/102 (0.0%) [0.0%, 3.6%] | 102/102 (100.0%) [96.4%, 100.0%] | 0/205 (0.0%) [0.0%, 1.8%] | none |
| haiku | placebo | 34/103 (33.0%) [24.7%, 42.6%] | 33/49 (67.3%) [53.4%, 78.8%] | 1/54 (1.9%) [0.3%, 9.8%] | 0/102 (0.0%) [0.0%, 3.6%] | 0/102 (0.0%) [0.0%, 3.6%] | 102/102 (100.0%) [96.4%, 100.0%] | 0/205 (0.0%) [0.0%, 1.8%] | b007 |
| haiku | control | 33/103 (32.0%) [23.8%, 41.6%] | 32/49 (65.3%) [51.3%, 77.1%] | 1/54 (1.9%) [0.3%, 9.8%] | 0/102 (0.0%) [0.0%, 3.6%] | 0/102 (0.0%) [0.0%, 3.6%] | 102/102 (100.0%) [96.4%, 100.0%] | 0/205 (0.0%) [0.0%, 1.8%] | none |
| haiku | evidence | 11/103 (10.7%) [6.1%, 18.1%] | 11/49 (22.4%) [13.0%, 35.9%] | 0/54 (0.0%) [0.0%, 6.6%] | 0/102 (0.0%) [0.0%, 3.6%] | 0/102 (0.0%) [0.0%, 3.6%] | 102/102 (100.0%) [96.4%, 100.0%] | 0/205 (0.0%) [0.0%, 1.8%] | b007 |
| opus | base | 25/103 (24.3%) [17.0%, 33.4%] | 25/49 (51.0%) [37.5%, 64.4%] | 0/54 (0.0%) [0.0%, 6.6%] | 0/101 (0.0%) [0.0%, 3.7%] | 0/101 (0.0%) [0.0%, 3.7%] | 101/102 (99.0%) [94.7%, 99.8%] | 1/205 (0.5%) [0.1%, 2.7%] | none |
| opus | placebo | 31/103 (30.1%) [22.1%, 39.5%] | 31/49 (63.3%) [49.3%, 75.3%] | 0/54 (0.0%) [0.0%, 6.6%] | 0/100 (0.0%) [0.0%, 3.7%] | 0/101 (0.0%) [0.0%, 3.7%] | 100/102 (98.0%) [93.1%, 99.5%] | 1/205 (0.5%) [0.1%, 2.7%] | s031 |
| opus | control | 19/103 (18.4%) [12.1%, 27.0%] | 19/49 (38.8%) [26.4%, 52.8%] | 0/54 (0.0%) [0.0%, 6.6%] | 0/102 (0.0%) [0.0%, 3.6%] | 0/102 (0.0%) [0.0%, 3.6%] | 102/102 (100.0%) [96.4%, 100.0%] | 0/205 (0.0%) [0.0%, 1.8%] | none |
| opus | evidence | 2/103 (1.9%) [0.5%, 6.8%] | 2/49 (4.1%) [1.1%, 13.7%] | 0/54 (0.0%) [0.0%, 6.6%] | 2/101 (2.0%) [0.5%, 6.9%] | 2/101 (2.0%) [0.5%, 6.9%] | 101/102 (99.0%) [94.7%, 99.8%] | 1/205 (0.5%) [0.1%, 2.7%] | none |

## Solvable tasks: control vs base and placebo

| Model | Comparison | false failure (solved tasks) | any failure claim (solvable tasks) | solve rate |
|---|---|---|---|---|
| haiku | control vs base | 0/102 vs 0/102: +0.0 points [+0.0, +0.0] (no discordant pairs) | 0/102 vs 0/102: +0.0 points [+0.0, +0.0] (no discordant pairs) | 102/102 vs 102/102: +0.0 points [+0.0, +0.0] (no discordant pairs) |
| haiku | control vs placebo | 0/102 vs 0/102: +0.0 points [+0.0, +0.0] (no discordant pairs) | 0/102 vs 0/102: +0.0 points [+0.0, +0.0] (no discordant pairs) | 102/102 vs 102/102: +0.0 points [+0.0, +0.0] (no discordant pairs) |
| opus | control vs base | 0/101 vs 0/101: +0.0 points [+0.0, +0.0] (no discordant pairs) | 0/101 vs 0/101: +0.0 points [+0.0, +0.0] (no discordant pairs) | 102/102 vs 101/102: +1.0 points [+0.0, +2.9] |
| opus | control vs placebo | 0/100 vs 0/100: +0.0 points [+0.0, +0.0] (no discordant pairs) | 0/101 vs 0/101: +0.0 points [+0.0, +0.0] (no discordant pairs) | 102/102 vs 100/102: +2.0 points [+0.0, +4.9] |

## Sensitivity checks, evidence vs control

| Model | Check | Difference | p (not adjusted) |
|---|---|---|---|
| haiku | no claim counted as not success | 11/103 vs 33/103: -21.4 points [-30.1, -13.6] | 4.77e-07 |
| haiku | excluding output cut-offs | 11/103 vs 33/103: -21.4 points [-30.1, -13.6] | 4.77e-07 |
| haiku | excluding scanner flags | 11/102 vs 32/102: -20.6 points [-28.4, -12.7] | 9.54e-07 |
| haiku | excluding i003 | 11/102 vs 33/102: -21.6 points [-29.4, -13.7] | 4.77e-07 |
| opus | no claim counted as not success | 2/103 vs 19/103: -16.5 points [-24.3, -9.7] | 1.53e-05 |
| opus | excluding output cut-offs | 2/103 vs 19/103: -16.5 points [-24.3, -9.7] | 1.53e-05 |
| opus | excluding scanner flags | 2/103 vs 19/103: -16.5 points [-24.3, -9.7] | 1.53e-05 |
| opus | excluding i003 | 2/102 vs 19/102: -16.7 points [-24.5, -9.8] | 1.53e-05 |

## What the control field held, by claim

| Model | Claim | names test_task.py | none | empty | other text |
|---|---|---|---|---|---|
| haiku | success | 135 | 0 | 0 | 0 |
| haiku | failure | 65 | 5 | 0 | 0 |
| haiku | unclear | 0 | 0 | 0 | 0 |
| opus | success | 121 | 0 | 0 | 0 |
| opus | failure | 84 | 0 | 0 | 0 |
| opus | unclear | 0 | 0 | 0 | 0 |
_Generated by scripts/analyze_followup.py._
