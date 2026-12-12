# 5. How to run a Design Level

The Big Picture shows the contexts. The Design Level examines one context at a time. It answers these questions:

- Which Aggregates does the context have, and which invariants do they obey?
- Who has permission to issue each Command?
- Which Policies react to which Events?
- Which Read Models are necessary for an Actor?
- What is behind an Anti-Corruption Layer?
- How can a person misuse the feature?

The result is one `design.yaml` for each context. Before that, the skill makes a plan, `design-level-catalog.yaml`.

You must have a completed Big Picture first. If `board.md` of the domain model folder says `Status: done`, `validate.py --status` reports `big_picture_done: true`. If the value is `false`, the skill recommends that you complete the Big Picture before the start.

## 1. Start

```text
Run the design level event storming
```

The skill runs `validate.py --status` and uses the result to find the next step. If there is no catalog, the first step is to make one with you.

## 2. The catalog: plan before you design

The catalog gives these data for each context of the Context Map:

- The depth: a `full` run (a team, seven rounds) or a `lean` note (a draft of the design without a team)
- The sequence
- The data that each run must have before it starts.

```text
Claude: Proposed catalog, from the Big Picture:
        BC01 Ordering (Core, MVP)      full, order 1
        BC02 Billing (Supporting, MVP) lean: invoices follow the order
        Constraint CON01: orders must be traceable for ten years (from the idea).
        One open point blocks round 1 of Ordering: ...
```

| Field | Meaning |
|---|---|
| `depth` | `full` or `lean`. Generic, simple Supporting and postponed contexts are usually lean. For a hobby, all contexts are usually lean. |
| `order` | the sequence of the full runs, by risk and by the needs of the MVP |
| `mvp` | shows if the context is part of the first release |
| `aggregate_candidates` | names from the board of the Big Picture, as the first input |
| `constraints` | technical and legal rules for each context, each with a source. An invariant must refer to each of them. |
| `team` | the Domain Experts for each full context |
| `blocking_hotspots` | open Big-Picture Hotspots that stop a run |
| `working_mode`, `rounds` | Coaching or Fast, and the maximum number of rounds for each run, which is seven or more |

After your approval, the skill writes the catalog as `design-level-catalog.yaml`. A headless run writes it as `design-level-catalog.draft.yaml`. This draft is only a proposal, and a run does not start from it. Tell the skill to go through its assumptions with you. Each one gets an answer or stays as a Hotspot. After your approval, the skill changes the file name and renders the views.

The sequence in the catalog can be different from `deepen_next` in `event-storming.yaml`. Then the sequence of the catalog is applicable, because it uses the risk. The list of the Big Picture is only a recommendation. The skill records a different sequence as a decision.

## 3. Pick the target

The target is the context that you name. If you do not name one, the target is `next_target` from `--status`. This is first the full contexts in their sequence, and then the lean contexts. The skill tells you which context it uses. In the Coaching path, it waits for your approval.

```bash
uv run _bmad/ycore-ddd/scripts/validate.py --folder docs/ddd --status
```

For each context, the JSON shows these fields:

- `board_status`: The value is `null` if there is no board. Other values are `round N`, `checkpoint`, `review`, `done` and `revision N`. The value is `unreadable` if the first line is not a correct status.
- `design_ok`: The validator finds no gaps in the design file.
- `done`: The context is complete.

Use these fields to see the status of a run. The skill uses the same data to find the next step.

## 4. A full run: seven rounds

The team has these roles:

- One `DE-<role>` for each Domain Expert in the catalog
- The `DDD-Modeler`, who makes small Aggregates as consistency boundaries. Each Aggregate has a root, and access is possible only through the root.
- The `Constraint-Keeper`, who makes invariants from the constraints of the catalog
- The `Challenger`, who tries to break each invariant
- The `Red Team`, from round 6.

| Round | What happens |
|---|---|
| 1 | Commands and Actors, in parallel. For each Event of the context, the team finds its Command, its Actor and the permission (`may`). |
| 2 | Aggregates. The team puts Commands and Events into groups (one transaction, one Aggregate). If an Aggregate has a lifecycle, the team names its states. Each Command gets the states in which it is permitted, and the subsequent state. |
| 3 | Invariants of each Aggregate. The Challenger tries to break each invariant. An invariant gets a security mark if its violation has an effect on the protection need (tenant separation, permissions). |
| 4 | Policies and Read Models: the reactions from Events to subsequent Commands, and the information that an Actor uses to make a decision. |
| 5 | External Systems and ACLs. For each interaction, the team finds what the ACL translates and what it keeps out of the context. The Challenger adds paths for errors and concurrency. |
| 6 | The view of the attacker: one to three abuse cases along STRIDE for each Aggregate and each outward edge. Each abuse case names the element that prevents it. |
| 7 | Synthesis: the facilitator writes the design. |

The folder of the context contains the state of the run:

- `bc01-ordering/board.md` (the first line is `BC: BC01 Ordering | Status: round 3 | …`)
- `rounds/round-NN/<role>.md`
- `iterations-log.md`
- `design.memlog.md`.

### Policies and domain Hotspots

A Policy is part of the context that reacts. It has two fields:

- `when` is an Event of the same design, or the Big-Picture ID of an Event of an upstream context. The Context Map must have an edge from that context to this one. If a downstream context sends a result back, the Context Map must have a second edge in the opposite direction.
- `then` is a Command of the same context.

A sender does not call a different context. The transport of the Event between the contexts is a technical question. It goes into `open_for_spec` with the ID of the Policy. Thus the architecture finds each hand-over.

At the checkpoint, the skill asks you about each domain Hotspot of the context. The sequence depends on the effect on the Aggregate boundaries, the invariants and the integration. Each Hotspot gets the status `decided`, `moot` or `deferred`. The status `deferred` is possible only if you tell the skill to defer the Hotspot. It must have an assumption, an owner and the step in which the question comes back.

The skill does not ask about technical data (storage, formats, protocols, frameworks). They become entries in `open_for_spec`.

## 5. A lean run

A lean context gets no team. The skill makes a draft of the design from the catalog row, the Big-Picture files and the Events of the context. Then it asks you about the open Hotspots of the context. The design contains these fields:

- `depth: lean`
- `why_lean`: the responsibility, why there is no team run, and the MVP status
- `aggregates`, `commands`, `externals` and `hotspots`, which are always necessary.

A lean design is done only after your approval. If you want a full run for a lean context, tell the skill. It sets the catalog row to `full` with a sequence number. Then it starts at round 1, with the lean design as input.

## 6. Read and review the design

The skill writes, validates and renders the design:

```bash
uv run _bmad/ycore-ddd/scripts/validate.py --folder docs/ddd --context bc01-ordering
uv run _bmad/ycore-ddd/scripts/render.py markdown docs/ddd
bash _bmad/ycore-ddd/scripts/mermaid-render.sh docs/ddd/bc01-ordering/diagrams
```

`--context` examines one design and the cross-references that it uses. It ignores the findings in other files. The output also contains `hints`: spots where a decision is possibly not in the design. The skill examines each hint.

Then the reviewer gate runs with fresh-context reviewers for invariants, security and consistency. For a lean context, the gate runs only when you ask for it.

The gate writes `reviews/<bc>-review-<lens>.md`. It makes only corrections that agree with the sources. Each point that must have a domain answer becomes a Hotspot. In the Fast path, you get all these Hotspots in one final acceptance for each context.

Read `design.md` and the pictures. A full design has a flow picture. Each Aggregate with states has a state diagram. For the important points, refer to [the running example page](03-running-example.md#step-3-a-design-per-context).

### The fields that need a word

| Field | Notes |
|---|---|
| `aggregates[].invariants[]` | `{id, rule, security, source}`. `source` is a Big-Picture ID (`{id: C02}`), a constraint (`{id: CON01}`) or a document. |
| `commands[].may` | `{rule: …}` shows who has permission to issue the Command. As an alternative, a Hotspot keeps the permission open. |
| `commands[].allowed_in`, `moves_to`, `creates` | In an Aggregate with states, each Command must create the Aggregate or have a list of the states in which it is permitted. `moves_to` gives the next state, or one state for each Event: `{E14: accepted, E48: rejected}`. |
| `externals[]` | `{id, system, acl_translates, kept_out}` |
| `abuse_cases[]` | `{id, abuse, stride, prevented_by, protection_need}`. `prevented_by` is an invariant, Command, Hotspot, Read Model, External System or edge. A Hotspot is permitted only when it is open or deferred. |
| `hotspots[]` | `from` connects a Hotspot that the catalog gave to this context. `open` is permitted at the checkpoint. A decided Hotspot names in `carried_by` the elements that contain the decision, for example `[BC01-C02, BC01-INV02]`. If no element is necessary, it contains `{none: <reason>}`. |
| `open_for_spec[]` | `{note, board_ref}` for technical points and hand-overs |

For the full list with each rule, refer to [`docs/notation.md`](../notation.md#design-bc-folderdesignyaml).

## 7. When the design finds a gap in the Big Picture

A design can show that the Big Picture is incorrect or that data are missing. Examples are:

- An Event that is missing
- An edge that does not show the data that a Policy uses
- A boundary in the incorrect position.

The design records the gap in `big_picture_gaps`:

```yaml
big_picture_gaps:
  - {id: BC02-U01, gap: "K-01 carries only placed orders; the void flow needs cancelled orders too",
     refs: [K-01, E02], status: open}
```

When a gap is open, the context is not done. `validate.py --status` shows it in `big_picture_revision_needed`. The skill then runs the update intent of the Big Picture for only the open gaps. After that, this design gets a revision round. Each other design that refers to a changed Big-Picture ID also gets a revision round. [Page 7](07-maintain-and-troubleshoot.md#the-loop-from-a-design-back-to-the-big-picture) shows this loop, with the `--status` output and the diagram.

## 8. Done

Each context that gets the status `done` gets a `ycore-ddd-model-review` in a fresh context. Then the skill continues with the next target. The review does more than the reviewer gate. It also looks for these problems:

- A Hotspot decision that is not in the model
- A gap that is not in `big_picture_gaps`
- A Command that is in the model only because each Event must have a Command.

Make a decision on each high and medium finding that is yours.

`validate.py --status` reports `all_done: true` when all these conditions occur:

- Each context of the catalog has a design without validator gaps.
- The board of each context has the status `done`.
- There is no open gap.
- The catalog is current and has no problems.

Then the skill offers the next steps:

- Sofia, for tickets from the designs. If Sofia is not bound to the domain model, the skill offers the binding first ([page 2](02-install.md#optional-bindings)).
- Winston, for an architecture spine when more than one person or agent builds parts that must fit together
- `ycore-ddd-model-check`, when there is code.

## Other intents

| Say | Effect |
|---|---|
| "Update the design of Billing: …" | The board of the context gets `Status: revision <N> \| <part>`. A revision round runs, and then the checkpoint and the review run again. |
| "Validate the design of Ordering" | The reviewers examine the design and write a report, but they change nothing. |
| headless | The same as in the Big Picture: the skill asks no questions, and assumptions become Hotspots. A full context stops at the checkpoint with `BC: <ID> <name> \| Status: checkpoint \| waiting for the user`. A lean context stops before the skill writes its board. |

## Cost

Each reviewer lens is one subagent. It reads the full design and uses approximately 100,000 tokens. Thus a gate with three lenses uses approximately 300,000 tokens. A full run adds one subagent in each round for each role that has work in it. To decrease the cost, set contexts to lean in the catalog.
