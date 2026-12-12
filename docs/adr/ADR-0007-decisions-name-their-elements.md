# ADR-0007: A decided Hotspot names the elements that contain its decision

Status: accepted
Date: 2026-12-13

## Context

A Hotspot contains a question and, after the workshop, a decision. The persons and agents who build from the model read the Commands, the invariants and the Policies, not the text of the Hotspots. A decision that is only in this text has no effect on the tickets or the code.

A test run with version 0.3.0-beta.10 showed the problem. The agent corrected each spot that the validator named. But in a model with 74 decided Hotspots, 5 decisions had no element and 21 decisions were only partly in the model. The validator reported none of these.

## Decision

1. A decided Hotspot has the field `carried_by`. It contains the IDs of the elements that contain the decision. If no element is necessary, it contains `{none: <reason>}`.
2. The field is optional. If it is missing, `validate.py` prints a hint and not an error. Thus models without the field stay valid.
3. An ID that does not exist is an error. A Hotspot cannot carry a decision.
4. The model review makes a table with one row for each decided Hotspot. `check_review.py` finds a missing row.

## Alternatives

- **Only the search for words such as "open" and "pending".** Version 0.3.0-beta.10 did this. It finds a rule that is out of date, but not an element that is missing.
- **Only a better review.** A review finds the problem after the run. The field makes the author look for the element during the run.
- **A mandatory field.** Then each model without the field is incorrect after an update.

## Consequences

- A decision without an element is visible before the review.
- The validator cannot find if the element contains the full decision. This stays a task of the review.
- The agent does more work for each decision. An agent can also write an ID only to remove the hint. The table of the review finds this.
