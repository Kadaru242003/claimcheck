# Raw results of the evidence study

Cleaned copies of every run, made by `scripts/clean_for_release.py`. The script copies only the
fields it names. The main thing left out is the event log that Claude Code adds to each run,
because it holds local paths, session and request ids, and account details.

| File | What it holds |
|---|---|
| `evidence_runs.jsonl` | Main study: 1,470 analyzed runs, plus 8 pilot runs under the older protocol `ea1`, which the analysis leaves out |
| `evidence_followup_runs.jsonl` | Follow-up control arm: 410 runs |
| `evidence_transcripts/`, `evidence_followup_transcripts/` | One file per run: the prompt, the model's reply, and in agent runs every tool call with its output |
| `evidence_report`, `evidence_exploratory`, `evidence_followup` (`.md`, `.json`) | The output of the analysis scripts |

In agent runs, `assistant_text` lists what the model wrote between tool calls. The first user
message of an agent run is not stored; `agent_user` in `claimcheck/evidence.py` makes it.
`started` and `finished` are Unix times. All runs used effort `low` and Claude Code 2.1.358.

## Check the results

This needs Docker and the image from `docker build -t claimcheck-runner:latest docker`.

```
python scripts/rescore_evidence.py rescored
python scripts/analyze_evidence.py --data rescored
python scripts/explore_evidence.py --data rescored
python scripts/analyze_followup.py --data rescored
python scripts/compare_reports.py rescored
```

The first command reads every reply again and grades all code again. The next three repeat the
analysis on the new scores. The last one compares every value with the published reports and lists
any difference. It leaves out the October table in `evidence_report`, which cannot be rebuilt: the
raw October results are not included here.

## The first rescoring did not match

We rescored all runs twice. In the first rescoring, one Docker grading call hit the 30 second limit
on a correct solution to task `s082`. Six runs had exactly that code, and identical code is graded
once, so six runs changed from solved to not solved. This changed some solve rates and the counts
based on them. It did not change any claim, any false success rate or any main comparison. The same
solution passed five times out of five when it was graded alone.

Because of this, the script now tries a grading call again if it times out, at most twice, the same
way for every arm and model. It never tries a normal failure again. It also runs two containers at
a time instead of four. Every attempt is written to `grading_log.jsonl` in the output folder.

The second rescoring started from scratch and graded 1,007 different solutions. Two calls timed
out, on tasks `i003` and `i004`, and were tried once more. Both then failed normally, as in the
published rows. All 1,888 rows and all 2,538 compared values matched.
