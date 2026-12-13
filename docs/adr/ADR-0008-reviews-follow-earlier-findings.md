# ADR-0008: A model review examines the findings of the earlier reports

Status: accepted
Date: 2026-12-13

## Context

A model review runs in a fresh context, and it knows nothing about the workshop or the earlier reviews. This is correct for the search, but it has a disadvantage: nobody examines the earlier findings again.

A test run with version 0.3.0-beta.10 showed the problem. A review of the tickets had 27 findings, 9 of them high. Its report stayed a draft. After a new version of the tickets, the next review had 5 findings. A comparison by hand showed that 6 of the 27 findings were fixed, 11 were partly fixed and 10 were open. Only 2 of the 21 remaining findings were in the new report.

## Decision

1. `review_scan.py` reads the earlier reports in the review folder, drafts included. It lists each finding that is not accepted and that no later report contains.
2. The reviewer does the seven checks first. Then the reviewer examines the list.
3. Each finding in the list gets a row in the table `Earlier findings`. The row contains the evidence and one of these results: `fixed`, `partly`, `open` or `obsolete`.
4. If a part of a finding stays, it becomes a finding of the new report. The old finding then leaves the list.
5. `check_review.py` finds a missing row.

## Alternatives

- **Give the earlier report to the reviewer at the start.** Then the reviewer looks for the known problems and not for new ones.
- **Compare only with the last report.** The modes are different. A review of one design does not examine the tickets, and thus the findings on the tickets would be lost.
- **Use an issue tracker.** The module would then need a service that not all projects have.

## Consequences

- A small number of findings in a new report is not a sign of progress by itself. The table shows the progress.
- The first review after the update can have a long table, because it contains the findings of all earlier reports.
- The scan finds a finding only by its report and its number. Two findings with the same cause in two reports are two rows.
