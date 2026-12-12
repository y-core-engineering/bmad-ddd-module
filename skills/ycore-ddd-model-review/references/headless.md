# Headless

No person present, typically an unattended run of a storming skill or a persona writing a document with nobody at the keyboard: ask nothing, wait for no yes, invent nothing. The review itself is unchanged; the questions to the human and the decisions fall away. Config, `{skill-root}` and the report path come from the skill's activation.

Take mode, context folder, planning documents and `since` from the first message. Without a mode, use `model`, or `planning` when documents are named, and record that as an assumption. `planning` without named documents ends the run `blocked`: proposing documents needs a yes. `all` without named documents runs the model part and lists Check 7 under "Not checked" with that reason. Run `review_scan.py` as the skill describes.

Hand the review to a fresh-context subagent exactly as the skill describes; without a subagent tool, run it inline and mark the report "not independent of the author". Run `uv run "{skill-root}/scripts/check_review.py" --report <report path> --scan <scan JSON>` and send its gaps back to the subagent once; the check of the report is never skipped. Gaps that remain go into `open_questions`.

Decisions need the user: the report stays `status: draft`, and every `high` and `medium` finding whose `Decides` is `user` is listed in `decisions_pending` for whoever reads this output.

End with JSON only, leaving out keys for what was not produced:

```json
{
  "status": "complete | partial | blocked",
  "mode": "model | planning | all",
  "report": "<report path>",
  "scan": "<path of the scan JSON>",
  "tally": {"total": 0, "by_check": {}, "by_severity": {}, "by_cause": {}},
  "high": ["MR-<n>: <finding in one sentence>"],
  "module_gaps": ["MR-<n>: <gap in one sentence>"],
  "decisions_pending": ["MR-<n>"],
  "independent": true,
  "assumptions": [],
  "open_questions": [],
  "reason": "<one line, only when blocked>"
}
```

`complete` means the report passed its check; `partial` means it was written but gaps remain; `blocked` means no report.
