# 5. How to run a Design Level

The Big Picture says which contexts exist. The Design Level works out one context at a time: its Aggregates and the invariants they guard, who may issue each Command, which Policies react to which Events, which Read Models an Actor needs, what stands behind an Anti-Corruption Layer, and how someone could abuse the feature. The result is one `design.yaml` per context, preceded by a plan, `design-level-catalog.yaml`.

You need a finished Big Picture first. `validate.py --status` reports `big_picture_done: true` when `board.md` of the domain model folder says `Status: done`; if it is false, the skill recommends finishing the Big Picture before it starts.

## 1. Start

```text
Run the design level event storming
```

The skill runs `validate.py --status` and routes from it. With no catalog yet, the first thing it does is build one with you.

## 2. The catalog: plan before you design

The catalog decides, for every context of the Context Map, whether it gets a `full` run (a team, seven rounds) or a `lean` note (a design drafted without a team), in which order, and what each run must know beforehand.

```text
Claude: Proposed catalog, from the Big Picture:
        BC01 Ordering (Core, MVP)      full, order 1
        BC02 Billing (Supporting, MVP) lean: invoices follow the order
        Constraint CON01: orders must be traceable for ten years (from the idea).
        One open point blocks round 1 of Ordering: ...
```

| Field | Meaning |
|---|---|
| `depth` | `full` or `lean`; a hobby or a Supporting context is usually lean |
| `order` | the order of the full runs, by risk and by what the MVP needs first |
| `mvp` | whether the context is part of the first release |
| `aggregate_candidates` | names from the Big Picture's board, as the starting point |
| `constraints` | technical and legal rules per context, each with a source; each one must later be cited by an invariant |
| `team` | the Domain Experts per context |
| `blocking_hotspots` | open Big-Picture Hotspots that stop a run |
| `working_mode`, `rounds` | Coaching or Fast; at least seven rounds |

The catalog is approved by you and then written as `design-level-catalog.yaml`. A headless run writes it as `design-level-catalog.draft.yaml`, which counts as a proposal only: an unapproved catalog does not start a run. Approve it by asking the skill to settle its assumptions with you; it renames the draft and renders.

When the catalog order differs from `deepen_next` in `event-storming.yaml`, the catalog (ordered by risk) decides; the Big Picture's list is a suggestion, and a differing order is logged as a decision.

## 3. Pick the target

The target is the context you name, otherwise `next_target` from `--status`: the full contexts in their order, then the lean ones. The skill says which it takes and, in the Coaching path, waits for your yes.

```bash
uv run _bmad/ycore-ddd/scripts/validate.py --folder docs/ddd --status
```

The JSON per context shows `board_status` (`null` while no board exists, otherwise `round N`, `checkpoint`, `review`, `done`, `revision N`, or `unreadable` when the first line is not a valid status), `design_ok` (the design file is valid) and `done`. Use it to see where a run stands; the skill routes from the same data.

## 4. A full run: seven rounds

The team: one `DE-<role>` per Domain Expert named in the catalog, the `DDD-Modeler` (Aggregates as consistency boundaries with a root, small Aggregates, access only through the root), the `Constraint-Keeper` (turns the catalog's constraints into invariants), the `Challenger` (tries to break every invariant) and, from round 6, the `Red Team`.

| Round | What happens |
|---|---|
| 1 | Commands and Actors, in parallel: for every Event of the context its Command, its Actor and who `may` issue it |
| 2 | Aggregates: cluster Commands and Events (one transaction, one Aggregate); where an Aggregate has a lifecycle, name its states, and give each Command the states it is allowed in and the state it moves to |
| 3 | Invariants: those of every Aggregate; the Challenger tries to break each; invariants whose breach touches the protection need (tenant separation, permissions) are marked security-relevant |
| 4 | Policies and Read Models: reaction chains between Events and follow-up Commands, and the information an Actor needs to decide |
| 5 | External Systems and ACLs: per interaction what the ACL translates and what it keeps out of the context; the Challenger adds error and concurrency paths |
| 6 | The attacker's view: one to three abuse cases per Aggregate and outward edge, along STRIDE, each with what prevents it |
| 7 | Synthesis: the facilitator writes the design |

State lives in the context's folder: `bc01-ordering/board.md` (first line `BC: BC01 Ordering | Status: round 3 | …`), `rounds/round-NN/<role>.md`, `iterations-log.md` and `design.memlog.md`.

### Policies and domain Hotspots

A Policy lives in the context that reacts. `when` is an Event of the context's own design, or the Big-Picture ID of an Event of an upstream context (there must be an edge from that context to this one in the Context Map), and `then` is a Command of its own context. A sender never calls into another context. How the Event travels between the contexts is a technical question: it goes under `open_for_spec` with the Policy's ID, so the architecture finds every hand-over.

At the checkpoint every domain Hotspot of the context is put to you, ordered by effect on Aggregate boundaries, invariants and integration; each ends `decided`, `moot` or `deferred` (with an assumption, an owner and the step where it returns, and only on your word). Technical details (storage, formats, protocols, frameworks) are not asked: they become entries under `open_for_spec`.

## 5. A lean run

A lean context gets no team. The skill drafts the design from the catalog row, the Big-Picture files and the context's Events, and puts the context's open Hotspots to you. The design carries `depth: lean`, `why_lean` (the responsibility, why no team run, the MVP status) and at least `aggregates`, `commands`, `externals` and `hotspots`. A lean design is done only on your confirmation. To promote a lean context to a full run, say so: the skill sets its catalog row to `full` with an order and starts at round 1 with the lean design as input.

## 6. Read and review the design

The design is written, validated and rendered:

```bash
uv run _bmad/ycore-ddd/scripts/validate.py --folder docs/ddd --context bc01-ordering
uv run _bmad/ycore-ddd/scripts/render.py markdown docs/ddd
bash _bmad/ycore-ddd/scripts/mermaid-render.sh docs/ddd/bc01-ordering/diagrams
```

`--context` checks one design with the cross-references it needs and ignores the other files' findings. Then the reviewer gate (fresh-context reviewers for invariants, security and consistency; for a lean context only when you ask for it) writes `reviews/<bc>-review-<lens>.md`, applies only fixes that restore what is already established, and turns everything that needs a domain answer into a Hotspot. In the Fast path you get all of them in one final acceptance per context.

You read `design.md` and the pictures (flow, state diagram per Aggregate). What to look for is on [the running example page](03-running-example.md#step-3-a-design-per-context).

### The fields that need a word

| Field | Notes |
|---|---|
| `aggregates[].invariants[]` | `{id, rule, security, source}`; `source` is a Big-Picture ID (`{id: C02}`), a constraint (`{id: CON01}`) or a document |
| `commands[].may` | `{rule: …}` who may issue it, or a Hotspot that keeps the permission open |
| `commands[].allowed_in`, `moves_to`, `creates` | in an Aggregate with states, every Command either creates it or lists the states it is allowed in |
| `externals[]` | `{id, system, acl_translates, kept_out}` |
| `abuse_cases[]` | `{id, abuse, stride, prevented_by, protection_need}`; `prevented_by` is an invariant, Command, Hotspot, Read Model, External System or edge; a Hotspot only while it is open or deferred |
| `hotspots[]` | `from` links a Hotspot the catalog assigned to this context; `open` is allowed at the checkpoint |
| `open_for_spec[]` | `{note, board_ref}` technical points and hand-overs |

The complete list with every rule is in [`docs/notation.md`](../notation.md#design-bc-folderdesignyaml).

## 7. When the design finds a gap in the Big Picture

A design can show that the Big Picture is missing or wrong: an Event that does not exist yet, an edge that does not carry what a Policy needs, a boundary in the wrong place. The design records it in `big_picture_gaps`:

```yaml
big_picture_gaps:
  - {id: BC02-U01, gap: "K-01 carries only placed orders; the void flow needs cancelled orders too",
     refs: [K-01, E02], status: open}
```

While a gap is open, the context is not done, and `validate.py --status` lists it under `big_picture_revision_needed`. The skill then runs the Big Picture's update intent on exactly the open gaps, and afterwards this design and every other design that refers to a changed Big-Picture ID get a revision round. The loop through the Big Picture, with the `--status` output and the diagram, is on [page 7](07-maintain-and-troubleshoot.md#the-loop-from-a-design-back-to-the-big-picture).

## 8. Done

Each context that reaches `done` gets a `ycore-ddd-model-review` in a fresh context before the skill moves to the next target. Besides what the reviewer gate checks, it looks for decided Hotspots whose decision was not carried out, gaps kept out of `big_picture_gaps`, and Commands invented only so that an Event has a producer. You decide its high and medium findings.

`validate.py --status` reports `all_done: true` when every context of the catalog has a valid design, its board at `done` and no open gap, and the catalog is current. The skill then offers Sofia (tickets from the designs), Winston (an architecture spine when several people or agents build parts that must fit) and `ycore-ddd-model-check` once code exists.

## Other intents

| Say | Effect |
|---|---|
| "Update the design of Billing: …" | the context's board goes to `Status: revision <N> \| <part>` and a revision round runs, then review again |
| "Validate the design of Ordering" | the reviewers critique without changing anything and write a report |
| headless | as in the Big Picture: nothing is asked, assumptions become Hotspots, a full context stops at the checkpoint with `BC: <ID> <name> \| Status: checkpoint \| waiting for the user`, a lean one before its board is written |

## Cost

Every reviewer lens is one subagent that reads the whole design and costs roughly 100,000 tokens, so a three-lens gate costs about 300,000. A full run adds one subagent per role per round. To lower the cost, mark contexts lean or choose DDD-lite in the catalog.
