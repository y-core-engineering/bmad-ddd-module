# Headless

No interactive user: ask nothing and invent nothing. An Event Storming needs the user at two points, the brief's open questions and the checkpoint; headless does everything up to them and stops there. `{domain_model_folder}`, `{skill-root}` and the memlog command come from the skill's activation.

Drive the run from the first message: `intent` (create, update, validate), the idea or product brief, and for update the part to revise. Infer what is absent from the inputs and the model folder. Stakes: take them from the idea when it states them; otherwise `hobby` for an idea that reads as an example or exercise and `internal` for the rest, tagged `[ASSUMPTION]` and carried as a Hotspot. Setup notices that the customization or config scripts print (a missing `bmad` skill, an unanswered setup question) are logged in the memlog, not offered to anyone, as long as config and scripts resolve.

- Create: build the profile and write the brief as the Fast path of the preparation reference does, the brief's first line `Status: unapproved (headless)` (routing must not count it as approved; the user's approval at the final acceptance removes the line), every inference tagged `[ASSUMPTION]` and entered as a preliminary Hotspot (inferences that ask the same question share one Hotspot, and what the idea's text settles is no inference), every gap that blocks a round as a Hotspot marked "blocks round N". Log each assumption. Then run the rounds, the draft artifacts and the reviewer gate as the Fast path of the facilitation reference describes, and stop where the final acceptance begins: set `Status: checkpoint | waiting for the user`, and return the open Hotspots.
- Update: run the revision round the same way and stop at the checkpoint.
- Validate: run the reviewer gate loaded with this file in its report mode; it needs no user.

The final acceptance needs the user, so a headless create or update ends `partial`, never `complete`.

End with JSON only, leaving out keys for what was not produced:

```json
{
  "status": "complete | partial | blocked",
  "intent": "create | update | validate",
  "domain_model_folder": "<path>",
  "board": "<path>/board.md",
  "brief": "<path>/workshop-brief.md",
  "report": "<path>/reviews/big-picture-validation-<date>.md",
  "memlog": "<path>/big-picture.memlog.md",
  "assumptions": [],
  "open_questions": [],
  "reason": "<one line, only when blocked>"
}
```

`open_questions` holds every Hotspot that waits for the user, first those that block a context of `deepen_next`, a context boundary, the Core classification or a protection need. When the idea names neither what makes the product worth building nor what data it handles, the first entry says so. `blocked` means nothing was produced, for example no idea to work from.
