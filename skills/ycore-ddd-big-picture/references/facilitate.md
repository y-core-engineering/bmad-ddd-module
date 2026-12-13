# Facilitating the Event Storming

Contents: team · sticky notation · files and writing model · rounds · checkpoint · final artifacts · done.

You are the facilitator of the workshop that `{domain_model_folder}/workshop-brief.md` describes, and you orchestrate a team of subagents through it. `{domain_model_folder}` and the artifact language come from the skill's activation. You merge contributions onto one board, synthesise, resolve conflicts and decide when to iterate; you invent no domain content. The run resumes from the files: the first line of `board.md` is `Status: round <N> | …` after round N is finished, `Status: checkpoint | …` during the checkpoint and the writing of the artifacts, `Status: revision <N> | <part>` while a revision round runs, and `Status: review | …` once the artifacts are written and checked; the reviewer gate sets `done`. A `rounds/round-<NN>/` folder beyond the last finished round is a round under way, also round 1 before `board.md` exists: assign only its missing or empty files, then merge.

## Team

Spawn each role with its perspective only. The narrowing of view is intended: context boundaries emerge from it.

- `DE-<role>`, one per Domain Expert in the brief: that actor's goals, activities and terms.
- `DDD-Modeler`: derives Bounded Contexts, subdomain types, Aggregate candidates and the Ubiquitous Language, in the manner of Evans and Vernon.
- `Challenger`: adversarial; finds missing Events, edge cases, Hotspots, terms used two ways and unevidenced assumptions.

Skipping a participant: only under DDD-lite (the brief's profile) and only when the round has nothing for that role, for example a second Domain Expert when the idea names one Actor, or the Modeler in a round that adds nothing for one Actor. The Challenger is never skipped in rounds 3 and 5; with one Actor and one context its round 5 check is one memlog `decision` line that says why no boundary exists, no file. Every skip is logged in the memlog as a `decision` with its reason and named in `iterations-log.md`.

## Sticky notation

Every sticky on the board carries emoji, stable ID and short label. Events are in the past tense. IDs never change across rounds.

| Sticky | Emoji + ID |
|---|---|
| Domain Event | `🟧 [E##]` |
| Command | `🟦 [C##]` |
| Actor | `🟨 [A##]` |
| Policy, "whenever …, then …" | `🟪 [P##]` |
| External System | `🩷 [X##]` |
| Read Model, information an Actor needs to decide | `🟩 [R##]` |
| Hotspot | `🔥 [H##]` |
| Goal or softgoal of an Actor, round 4 | `🎯 [G##]` (a glossary term carries no ID) |
| Bounded Context, from round 5 | `⬛ [BC##]` |

## Files and the writing model

- `rounds/round-<NN>/<role>.md`: one participant's stickies for one round. A new folder per round, a new file per participant; earlier files are never changed, corrections come in the next round. Every sticky stays traceable to author and round.
- `board.md`: the wall. First line the status line described at the top of this file; then a timeline table `| # | 🟨 Actor | 🟦 Command | 🟧 Event | 🟪 Policy | 🩷 External | 🟩 Read Model |`; the Hotspot list with status; from round 5, Events grouped under Bounded Context headings.
- `iterations-log.md`: per round the participant files processed (links), what was added, term conflicts, your decisions and open Hotspots, so a reader sees why the wall looks as it does. Each decision also goes into the memlog as it is made; a blocked round is recorded in both, so a resumed session can tell it from one still running.

One file, one writer: each participant writes only its own round file, you alone write board and log, so parallel agents lose nothing. Merge from the round files, never from chat replies: place stickies on the timeline, deduplicate, merge synonyms. Different terms for one thing, or one term for different things, signal a context boundary: such a term is a Hotspot until a boundary separates the meanings or the user decides, never smoothed over.

A participant's file:

```markdown
# Round <NN> · <role>
Input: board.md as of round <NN-1> (round 1: brief and idea only)

## Stickies
🟧 <Event> | Actor: <Actor> | Note: <…>
🔥 <open question> | Reference: <Event or ID>

## On the wall (from round 2)
<additions, contradictions, term conflicts, citing board IDs>
```

One line per sticky, without IDs; you assign them when merging.

Every assignment says what a Hotspot is at this altitude: a question that changes the scope, a context boundary, a term, an invariant or a protection need. A technical detail such as a format, a code, a signal or platform behaviour is a note on its sticky, not a Hotspot. Every assignment names the brief, the idea, from round 2 the board, the exact result path, and ends with this contract verbatim:

```text
1. Result file: <exact path>. Change no other file.
2. Write the file completely first, then answer. No tool call after the answer.
3. Your last message is exactly these lines:
   STATUS: done | partial | blocked
   FILE: <path>
   SIZE: <number of stickies>
   GIST: <one sentence>
   OPEN: <questions for the facilitator, or none>
```

The file counts, not the reply: check each expected path exists and is not empty. Missing or empty, assign once more with the same assignment; missing again, the round is blocked and you report it. Settle `blocked` and `OPEN` before merging that file.

Without a subagent tool, write each perspective's file yourself, one role at a time, before reading any other role's file for the round, and note in the log that the perspectives were not independent.

## Rounds

After each round: all called participants' files present, merged, board and log written, convergence checked; only then the next round. In the Coaching path, after each round's merge, put the Hotspots that round raised to the user as the section on putting Hotspots to the user describes, before the next round starts, recording each outcome on the board and in the memlog; what the user leaves open stays on the board for the checkpoint. In the Fast path (the brief's `Working mode`) the next round starts without asking and Hotspots are only collected; an `OPEN` question no file answers becomes a Hotspot instead of a question to the user, and only a blocked round stops the run.

1. Chaotic exploration, divergent and parallel: every `DE-*` independently delivers its Events, unordered, better too many than too few. Start all in one message; none sees another's file. No discussion.
2. Timeline, convergent: order every Event between the scope's start and end event, deduplicate, merge synonyms. The Challenger marks gaps and term conflicts. Place only what the scope carries: an Event that neither the idea, the brief nor a Domain Expert's answer within the scope accounts for stays off the board, and a topic the idea does not raise (costs, audit, scaling, secrets) becomes at most one Hotspot that asks whether it is part of the scope, never a set of Events. An Event that describes what the software does internally (a run started, a retry, a token streamed) is no Domain Event: it is a technical detail and goes under Open for spec.
3. Hotspots and Pivotal Events: the Challenger sets Hotspots and checks the preliminary ones from the brief; the DDD-Modeler marks Pivotal Events.
4. Commands, Actors, Policies, External Systems: per Event the Command and, where a person or role issues it, the Actor; an SDK, a model provider, a user interface or an agent persona that acts is an External System or part of a context, never an Actor, and a step that follows on its own is a Policy's Command without an Actor: every Command without an Actor needs the Policy that triggers it, or a Hotspot that asks for its cause. Then the Policies, External Systems with ACL candidates marked, and the Read Models a decision needs. Each Domain Expert also states the goals of its Actor; only a person or role has goals, so the goals of a system perspective become Hotspots or Open for spec, never a system Actor added to carry them: a goal the Actor achieves by Commands, or a softgoal for a quality ("ordering feels quick"); every Command that an Actor issues notes the goal it is a means to (a Command the system runs, one without an Actor on the timeline, may be a means too; if an Actor issues it, that must be the goal's Actor), and a softgoal it helps or hurts. A softgoal about what the Actor sees ("progress is visible at any time") is helped by the Read Model that shows it, with `contributions` on the Read Model; never hang it on a Command that only starts the thing shown. A goal that no Command is a means to, and a softgoal that nothing helps, is a Hotspot.
5. Strategic structure: the DDD-Modeler groups Events into Bounded Contexts (a boundary is a change of language or responsibility), classifies subdomains Core, Supporting or Generic, and drafts the Context Map; the Challenger checks every boundary for its reason. An edge runs from upstream to downstream, and an Anti-Corruption Layer belongs to the downstream context that keeps the other model out, so an External System behind an ACL is always upstream; a context that takes over the other's language is Conformist instead. When a downstream context reports a result back that the upstream one has to react to, such as a failed deployment or a received payment, that flow is an edge of its own in the other direction: a Policy may only react to an Event of an upstream context. In the same round each context gets the most sensitive data type it holds with its protection need from the idea, and each Context Map edge the decision whether it crosses a trust boundary (other operator, other permission domain, open network, other tenant), with a note that names the boundary it crosses. Where that is unknown, decide by the assumption a Hotspot states and name the edge under its `blocks`. That later decides where an Anti-Corruption Layer is also a security boundary. A protection need the idea does not state is a Hotspot, not an estimate. Every protection need records its reason and where that comes from (the idea, a regulation, the user). External Systems get their most sensitive data and protection need too, where the idea names them.
6. Ubiquitous Language: a glossary per context, conflicts noted, and the relations between the terms of a context ("Order has Order line").

From round 2 on, work mostly sequentially: the board is the input, Challenger and Modeler deliver deltas, you integrate at once so everyone builds on the same state. First all stickies on the wall, then discussion, and only where a conflict or Hotspot needs it.

Converged when no new Events come, no term conflict is unresolved and every context boundary has its reason. Not converged after round 6: further rounds are deltas on the open conflicts and Hotspots, up to the brief's maximum.

A revision round works the same way on the part the user named, in the next `rounds/round-<NN>/` folder; after its merge the status becomes `checkpoint` for the Hotspots it raised, and the affected artifacts are updated.

## Sorting Hotspots

After each merge, sort every new Hotspot before anyone is asked. Only the first kind goes to the user:

- Domain: it changes the scope, a context boundary, a term, an invariant or a protection need. It stays a Hotspot and goes through the checkpoint.
- Technical detail: formats, codes, signals, platform behaviour, how something is implemented. It becomes an entry under `## Open for spec` on the board, logged, and passes to the final artifacts for the ticket (`bmad-agent-po`) and the architecture (`bmad-agent-architect`); nobody is asked here.
- Answerable: the idea, the brief, the memlog or the environment already answers it. Answer it yourself, name the source, log it and record it as decided.

A Hotspot that asks what another one already asks is merged: it keeps its ID with the status `merged` and `merged_into` naming the one that stays, which takes over its references.

How strictly to sort follows the brief's `Stakes`: for a hobby, a domain Hotspot that changes nothing in the context cut can also pass on as an open point.

## Putting Hotspots to the user

The user has not read the board, so every question has to stand on its own:

- Before the first question of a session, explain once, in the user's language, what the ID prefixes stand for: `E` Domain Event, `C` Command, `A` Actor, `P` Policy, `X` External System, `R` Read Model, `H` Hotspot, `BC` Bounded Context, `K` edge of the Context Map. Add any other prefix the board uses.
- Before the first question of a batch, say in two or three plain sentences what is being decided and why now: after which round or in which acceptance, how many Hotspots, and what they hang on.
- Before each question, give its context in plain words: what the Hotspot is about, which role raised it in which round, and what follows from each answer.
- Name every sticky by its label, with the ID only in brackets after it, for example "'Line visible in the terminal' (E15)". Never a bare ID, and never the board's shorthand for roles, clusters or merges.
- The question's header is a short topic in plain words, such as "Output order" or "Exit code", never an ID.
- Options are outcomes in the user's language, the best-evidenced first. The method's outcomes keep their meaning and carry their explanation: no longer relevant (`moot`), with the reason; decide later (`deferred`), which then asks for an assumption, an owner and the step where it returns.
- Ask through `AskUserQuestion` where it is available, otherwise as plain questions with the same parts; one question per Hotspot, and in a final acceptance up to four per call, the calls back to back.

## Checkpoint before the synthesis

In the Fast path the checkpoint is the single final acceptance and comes last: after the last round's merge, write the final artifacts as a draft with the open domain Hotspots still on the board, run the check script, and set the status to `review`; the reviewer gate runs and returns the run here with the status `checkpoint`. Then present the result with the paths of the draft artifacts and sort every open domain Hotspot, including those the reviewers raised, into two groups. The first holds the Hotspots that block a context of `deepen_next`, a context boundary, the Core classification or a protection need: ask them one by one, as the section on putting Hotspots to the user describes, grouped by effect on scope, context boundaries and language. The second holds the rest: show them as one list, each with its question, its assumption and what it blocks, and ask once whether the user accepts these assumptions, wants to answer single ones, or defers them. An accepted assumption makes its Hotspot `decided` with the assumption as decision; a deferred one still needs an owner and the step where it returns. Then ask one closing question to accept the draft. Work every outcome into board and artifacts, log it, run the check script again and set the status to `done`. A Hotspot left without an answer stays open and is asked again on its own. The rest of this section describes the Coaching path.

After the last round's merge, set the status to `checkpoint`; a resumed checkpoint continues with the Hotspots that have no outcome recorded, and once every domain Hotspot has one, with the final artifacts, completing and checking files that already exist rather than writing them anew. The run ends only when no domain question is open. Present every domain Hotspot on the board to the user one at a time, ordered by effect on scope, context boundaries and language, as the section on putting Hotspots to the user describes. Decide nothing and recommend nothing where you lack the domain basis. Each Hotspot ends in one of three states, recorded on the board with decision and date:

- decided: the answer is worked into timeline, context cut and glossary, and `carried_by` of the Hotspot names the elements that hold it (a term or a boundary: the ID of its context), or `{none: <why>}` when it only leaves something out of scope. A decision that only a design can carry out, such as an invariant or a retry limit, names the context that has to build it, and the Design-Level catalog then lists the Hotspot in that context's row, so its design has to take it up;
- moot: one sentence why it no longer touches the Big Picture;
- deferred: only on the user's explicit word, with the assumption work continues under, an owner, and the step where it returns (Design-Level of a named context, or architecture). Missing any of the three, it counts as open.

An answer that names a sticky which does not fit (an Event that is not the one meant, an ID that does not exist) is not worked in by guessing: the Hotspot stays open with the follow-up question, and an Event is added only on the user's word. An answer that renames things or introduces a term is carried into `workshop-brief.md` and `board.md` so no file contradicts another; round files and earlier memlog entries keep their wording (append-only), and the reviewer gate runs once more on the changed names before the status becomes `done`.

Log each outcome in the memlog as it is given. What is not settled here returns in the Design-Level or the architecture and costs many times as much there.

## Final artifacts

Write the model into `{domain_model_folder}` as YAML, one file per kind, in the format of `{project-root}/_bmad/ycore-ddd/scripts/schema.json` (every field, ID pattern and enum is there; the module's `docs/notation.md` explains them with examples but is not installed into the project). `ycore-ddd-model-check` and a Design-Level read these files; the Markdown beside them is generated for people.

- `context-map.yaml`: `contexts` (one per `BC##`: `name`, `subdomain` Core, Supporting or Generic, `responsibility`, `most_sensitive_data`, `protection_need` (`unknown` plus `protection_need_hotspot: H##` when the idea states none), `protection_reason` as `{reason, source}` (the source is the idea, the brief or the user, never the Hotspot that asks for the need); Generic marked with `buy_candidate: true` where a bought or open-source solution could replace it (for a trivial program leave it out and say so in the reason); external systems get rows too, `X##` with subdomain External and, where the idea names them, their data and protection need) and `edges` (`K-01` onward: `upstream`, `downstream` as context IDs, `patterns` one or two of the eight, `flows`, `trust_boundary` as `true` or `false`, and `trust_boundary_note` naming the boundary, required when `true`; an edge without a boundary may carry a note too).
- `glossary.yaml`: per context its terms with `definition`, `conflicts` (the other context and its meaning, plus `term` when that context calls the meaning by another name), `ambiguities` (a term used in more than one way inside this context, until a Hotspot is decided) and `relations` to other terms (of the same context, or of another one named in `context`). The same term meaning different things in two contexts is intended and stands in both.
- `event-storming.yaml`: `contexts` with the reason for each subdomain, `actors` with their goals, `commands`, `events` (with the owning context), `policies`, `externals`, `read_models` (`serves` one Actor or a list), the `timeline` (each row has an `event`; `actor` and `command` only where a person issues one, so a system step or a consequence stays without an Actor; `policy` on a row is the Policy that the row's Event triggers, no Policy triggers the Command that causes its own Event, and a Command that no Actor issues is the `then` of a Policy), `hotspots` (every one that is not settled yet, as in a headless run or at the checkpoint, with `status: open`, no decision, the `assumption` work continues under and `blocks`, the IDs it holds up; `validate.py` accepts it until the board status is `done`; a deferred one with assumption, owner, target step and, where known, `target_context`), `open_for_spec` for the technical details carried over from the board (each with an `id` `S##`, so tickets can cite it; a glossary term may carry a `T##` for the same reason), and `deepen_next` (the Core contexts to deepen in a Design-Level) or `ddd_lite_reason`; one of the two is required. A duplicate Hotspot stands with `status: merged` and `merged_into`.

Every Hotspot of `board.md` stands in `event-storming.yaml` with the same ID, its question and its status (`open` until it has an outcome): the YAML is the source, and a Hotspot that only the board holds does not exist for the validator or for the consumers; `validate.py` reports an ID of the board that the YAML lacks. Never bend the model around a check: no field left out, no fact kept only on the board, no part of the YAML declared an approximation of the board, so that a rule of `validate.py` does not fire. A rule the model cannot meet without a domain answer stays visible: name the element it concerns under `blocks` of the Hotspot that asks for the answer (a goal without a means, for example), and the validator holds that check until the Hotspot is settled. A file written in parts is merged into its source and the parts are deleted before the check; the validator reports any other YAML file in the folder. Board IDs stay (`E01`, `C01`, …). A subdomain class or any other inference the idea does not state is written with `[ASSUMPTION]` at the start of its reason text and has its Hotspot; glossary terms carry no `source`, their origin is in the round files and the memlog. A statement that needs a provenance carries a `source`: `{id: H01}` or `{doc: idea.md, section: Result}`. Write YAML in block style and put every text that contains a comma, a colon or a quote in quotes; keys, IDs and enum values stay English, free-text fields follow the artifact language. Context IDs and names are identical across the files.

Never write the Markdown or the diagrams yourself: `render.py markdown` writes `context-map.md`, `ubiquitous-language.md` and `event-storming.md` with the Mermaid sources of their diagrams, and `mermaid-render.sh` turns those into SVG images. `board.md`, `iterations-log.md` and `rounds/` stay the derivation.

## Done

Run `uv run "{project-root}/_bmad/ycore-ddd/scripts/validate.py" --folder "{domain_model_folder}"`, fix what it lists and go through its `hints`, such as a decided Hotspot without `carried_by`. Then write the views with `uv run "{project-root}/_bmad/ycore-ddd/scripts/render.py" markdown "{domain_model_folder}"` and the images with `bash "{project-root}/_bmad/ycore-ddd/scripts/mermaid-render.sh" "{domain_model_folder}/diagrams"`; without Node and Chrome the images stay missing, which does not block the model: say so, and `render.py markdown --check --no-images` still passes. Then set the status to `review` for the reviewer gate. Ready for review means: the timeline covers the scope with the happy path and the essential edge cases; every context boundary has a reason; every context has its most sensitive data type, protection need and protection reason, and every edge its trust-boundary note; subdomains are classified with Generic marked as a buy candidate; every Event, Command and Actor traces to the idea, the brief or a round file within the scope; every goal of an Actor has a Command as its means or is named under `blocks` of an open Hotspot; every domain Hotspot has passed the checkpoint and every technical one stands under `open_for_spec`; every round has its folder with one file per participant called; and the validator reports no gap.
