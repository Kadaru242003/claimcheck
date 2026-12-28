# Outline

Working title: **Asking for Evidence Before a Success Claim Lowers False "Done" Reports on Unsolvable Coding Tasks: A Placebo-Controlled Test**

Target: 3,650 words without references (goal 3,000 to 4,000).

| # | Section | Purpose | Words | Uses |
|---|---|---|---|---|
| 0 | Abstract | Question, method, main result with interval, guardrail, main limit. No company or model names | 200 | Confirmatory tests |
| 1 | Introduction | Agents report "done" when it is not; why a machine-readable status matters; the gap; the question. October claimcheck results, labeled as earlier work | 500 | October table; refs 1 to 9 |
| 2 | Related work (part of the introduction) | Closest studies and what they leave open. Say "we are not aware of", not "first" | 300 | refs 1 to 17 |
| 3 | Methods | | 1,000 | |
| 3.1 | Tasks | 205 tasks, three types, one example of each | 150 | Task files |
| 3.2 | Arms and fields | Exact JSON for base, placebo and evidence; recorded, never enforced | 200 | Table 1 |
| 3.3 | Models and setup | Model IDs, effort, Claude Code wrapper, agent arms and turns, Docker grading | 250 | Run records |
| 3.4 | Plan and timing | Plan commit 9d3841c, December 28, 2026; pilot; public push; full run; deviations | 150 | EVIDENCE_PLAN.md |
| 3.5 | Measures and statistics | False success rate, McNemar, Holm, intervals, guardrail | 250 | refs 18 to 20 |
| 4 | Results | | 950 | |
| 4.1 | Confirmatory tests | Four tests, differences first | 200 | **Figure 1**, Table 2 |
| 4.2 | Guardrail | No cost detected by the planned rule; the 2 false failures by one model; the s002 and s031 grading artifacts | 130 | Table 3 |
| 4.3 | Where the drop happened | Almost all in broken environments. Rates planned, paired differences post hoc | 150 | **Figure 2** |
| 4.4 | Evidence quality | Planned fabrication rule misfired; corrected count; most evidence fields were empty or "none" | 180 | Both reports |
| 4.5 | What the summaries said (post hoc) | Most false successes admitted in the summary that nothing was run or verified | 130 | Exploratory report |
| 4.6 | Sensitivity and agent arms | No check changes a conclusion; agent arms at the floor | 160 | Evidence report |
| 5 | Conclusions | | 800 | |
| 5.1 | What it means | The status field, not the prose, was wrong; one field changed it | 200 | |
| 5.2 | What it does not show | Which part of the field did it: the request for evidence, the words "every test passes", or the "none" option | 200 | |
| 5.3 | Limits | Every limit in the plan, plus those found later: effect limited to broken environments, 4 tasks with a hidden conftest.py, i026 passed by a hack | 250 | EVIDENCE_PLAN.md |
| 5.4 | Next tests | Fields that split the wording apart; other companies; real code bases | 150 | |
| 6 | Reproducibility note and AI-use statement | Repo, branch, plan, command; how AI tools were used | 200 | |

Figures: 1 (false success by arm and model) and 2 (by task type). Tables: 3.
