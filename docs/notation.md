# Notation of the domain model

This page describes everything the domain model format uses: the YAML files and their fields, the identifiers, the rules the validator enforces, and the notation of every generated diagram. The decisions behind it are in [ADR-0001](adr/ADR-0001-domain-model-format.md) (format), [ADR-0002](adr/ADR-0002-diagrams-by-script.md) (diagrams), [ADR-0003](adr/ADR-0003-goals-in-grl.md) (goals) and [ADR-0004](adr/ADR-0004-policies-and-hand-overs.md) (Policies). The machine-readable definition is [schema.json](../skills/bmod-ycore-ddd/scripts/schema.json); where this page and the schema differ, the schema wins. A complete example lives in [domain-model-format/example](domain-model-format/example).

## How the pieces fit

![From the YAML source to the views and the images](diagrams/format-pipeline.svg)

Nobody edits the Markdown or the `.mmd` files by hand. Agents write the YAML; the renderer writes everything else, so the same model always gives the same text and the same pictures.

The scripts live in `skills/bmod-ycore-ddd/scripts/` and are installed by `bmad setup ycore-ddd` into `_bmad/ycore-ddd/scripts/`; the commands below name them without the folder.

| Command | What it does |
|---|---|
| `uv run validate.py --folder <model>` | Schema check and cross-reference check, JSON result, exit 0, 1 or 2 |
| `uv run validate.py --folder <model> --status` | Design-Level run state per catalog context, next target, Big-Picture elements no design refines yet (`big_picture_not_yet_refined`), open `big_picture_gaps` of designs (`big_picture_revision_needed`) |
| `uv run validate.py --folder <model> --root <project>` | The same, and `{doc: …}` sources must exist under the project root |
| `uv run render.py markdown <model>` | Writes the Markdown views and the `.mmd` sources of their images |
| `uv run render.py markdown <model> --check` | Reports drift of a generated file and missing images |
| `mermaid-render.sh <model>/diagrams …` | Renders the `.mmd` sources to SVG (installed by `bmad setup ycore-ddd` with the other scripts; it uses a local Chrome and a pinned Mermaid CLI through `npx`) |
| `uv run render.py context-map\|design\|event-flow\|goals\|language <yaml>` | One diagram as Mermaid text on stdout |
| `uv run render.py grl <event-storming.yaml>` | The goal model in the textual syntax of the GRL ontology page |

## Files

| File | `kind` | Holds |
|---|---|---|
| `context-map.yaml` | `context-map` | Bounded Contexts, external systems, the edges between them |
| `glossary.yaml` | `glossary` | The Ubiquitous Language per context |
| `event-storming.yaml` | `event-storming` | The Big-Picture board: Actors with goals, Commands, Events, Policies, the timeline, Hotspots |
| `design-level-catalog.yaml` | `catalog` | The Design-Level plan: contexts with depth and order, constraints, team, blocking Hotspots (optional until the Design-Level starts) |
| `<bc-folder>/design.yaml` | `design` | One Bounded Context in detail; the folder is `bc<nn>-<ascii-kebab-name>`, for example `bc01-ordering` |

Every file starts with `kind` and `version: 1`. Texts must not contain a vertical bar (`|`), because they end up in Markdown tables. A text with a comma inside a YAML flow mapping (`{rule: …}`) needs quotes.

## Identifiers

There are two layers. The Big Picture numbers its elements globally, a design numbers its own elements per context. A design links the two with `from`.

| Prefix | Element | Layer |
|---|---|---|
| `BC01` | Bounded Context | Context Map |
| `X01` | External system | Context Map, Big Picture, design |
| `K-01` | Context Map edge | Context Map |
| `A01` | Actor | Big Picture |
| `G01` | Goal or softgoal of an Actor | Big Picture |
| `C01` | Command | Big Picture |
| `E01` | Domain Event (kept unchanged in a design) | Big Picture |
| `P01` | Policy | Big Picture |
| `R01` | Read Model | Big Picture |
| `H01` | Hotspot | Big Picture |
| `CON01` | Constraint | Catalog |
| `BC01-AGG01` | Aggregate | design |
| `BC01-INV01` | Invariant | design |
| `BC01-C01` | Command | design |
| `BC01-E01` | Domain Event the design adds | design |
| `BC01-P01` | Policy | design |
| `BC01-R01` | Read Model | design |
| `BC01-M01` | Abuse case | design |
| `BC01-H01` | Hotspot | design |

In the generated Markdown, a source that cites a Big-Picture ID reads `C01 (Big Picture)` and a constraint reads `CON01 (constraint)`, so the two layers stay apart.

### Sources

A statement that needs a provenance carries a `source`: either `{id: C01}`, the ID of any element in the model (a constraint, a Command, a Hotspot, an edge), or `{doc: idea.md, section: Result}`, a document with an optional section. The validator resolves IDs; it resolves documents only with `--root`.

## Context Map (`context-map.yaml`)

| Field | Meaning |
|---|---|
| `contexts[].id` | `BC##` for a Bounded Context, `X##` for an external system |
| `contexts[].name` | Unique name |
| `contexts[].subdomain` | `Core`, `Supporting`, `Generic` for a context; `External` for an `X` row |
| `contexts[].responsibility`, `most_sensitive_data`, `protection_need` | Required for a Bounded Context. A need the idea does not state is written `unknown` together with `protection_need_hotspot: H##`, the Hotspot of `event-storming.yaml` that asks for it; the validator requires the pair and resolves the ID |
| `contexts[].buy_candidate` | `true` for a Generic subdomain that is better bought |
| `contexts[].protection_reason` | `{reason, source}`: why the protection need is what it is. The source must not be the Hotspot under `protection_need_hotspot`, because that Hotspot only asks for the need |
| `edges[].id` | `K-##` |
| `edges[].upstream`, `downstream` | Context IDs; the edge points from upstream to downstream. An Anti-Corruption Layer belongs to the downstream context, so an External System on an ACL edge is upstream; the validator reports the reverse |
| `edges[].patterns` | One or two of: Partnership (P), Shared Kernel (SK), Customer/Supplier (CS), Conformist (CF), Anti-Corruption Layer (ACL), Open Host Service (OHS), Published Language (PL), Separate Ways (SW) |
| `edges[].flows` | What flows over the edge |
| `edges[].trust_boundary` | `true` or `false`: whether the edge crosses a trust boundary |
| `edges[].trust_boundary_note` | Which boundary the edge crosses; required when `trust_boundary` is `true`, allowed when it is `false` ("internal, same operator") |

### Diagram

![Context Map](domain-model-format/example/diagrams/context-map.svg)

One node per context, labelled with ID, name and subdomain: Core dark, Supporting blue, Generic grey, External pink. One arrow per edge, from upstream to downstream, labelled with the edge ID, the pattern abbreviations and what flows. An edge that crosses a trust boundary is a thick red arrow. A legend names exactly the colours and lines the picture uses.

## Ubiquitous Language (`glossary.yaml`)

`contexts` maps each `BC##` to a list of terms. A term has `term`, `definition`, optional `conflicts` (`[{context, meaning, term}]`: the same term means something else in that context; `term`, optional, names the word that context uses for it when it differs), optional `id` (`T##`, so a ticket can cite the term), optional `ambiguities` (a list of texts: the term is used in more than one way inside this context, not decided yet; shown in the Conflicts column as "unclear here") and optional `relations` (`[{to, label, context}]`: an arrow to another term of the same context, or of the context that `context` names).

The same term in two contexts is intended and stands in both. A conflict must name a context that defines the term (or the `term` it gives); a relation must name a term of its own context, or of the context it names.

### Term matrix

`ubiquitous-language.md` holds a table with the terms as rows and the contexts as columns. A term with different meanings reads across one row, `-` where a context does not know the term.

### Language map

![Language map](domain-model-format/example/diagrams/language-map.svg)

Each context is a box titled `<ID> <name> · Ubiquitous Language`. Terms are rounded rectangles with a black outline, relations are arrows (labelled when the model gives a label), also from one box into another for a relation across contexts. A dotted line labelled "same term" joins the same term in two contexts; each keeps its own meaning and relations. The boxes are rectangles, not the overlapping ellipses of the usual sketch, because the diagram language cannot draw those.

## Big Picture (`event-storming.yaml`)

| Field | Meaning |
|---|---|
| `contexts[]` | `{id, name, subdomain_reason}`, matching the Context Map |
| `actors[]` | `{id, name, goals[]}`, see Goals below. An Actor is a person or role that issues at least one Command on the timeline; the validator reports an Actor that issues none, and one named like a context or External System, also where the name or a part of it in parentheses is that name ("Orchestration (App)") |
| `commands[]` | `{id, name, means_to[], contributions[]}` |
| `events[]` | `{id, name, context}`: the context that owns the Event |
| `policies[]` | `{id, when, then}`: whenever Event, then Command |
| `externals[]` | `{id, name}`, each also an `X##` row of the Context Map |
| `read_models[]` | `{id, name, serves, contributions[]}`: serves an Actor, or a list of Actors; `contributions` as under Goals, to a goal of an Actor it serves |
| `timeline[]` | One row per step: `event` is required; `actor` and `command` are optional, so an Event that follows from another one, or a Command done by the system, stands without a person; an `actor` needs a `command` on its row; optionally `policy`, the Policy that the row's Event triggers (its `when` is the row's Event), `external` (drawn from the Command), `read_model`. Every Event and every Command appears on a row |
| `hotspots[]` | `{id, question, status, decision, carried_by, assumption, blocks, deferred, merged_into}` |
| `open_for_spec[]` | `{id, note}`: technical detail the rounds raised but did not decide; the optional `id` (`S##`) makes a point citable |
| `deepen_next[]`, `ddd_lite_reason` | The Core contexts to design next, or why a lightweight approach suffices; exactly one of the two |

A Hotspot in `event-storming.yaml` has the status `open` (not settled yet, no decision, with the `assumption` work continues under and `blocks`, the IDs it holds up, both required; allowed until the board status is `done`, then `validate.py` reports it), `decided`, `moot`, `deferred` or `merged` (it asks what another Hotspot asks, named in `merged_into`, which must exist and not be merged itself); a design's Hotspot has the same four statuses, and `open` needs no decision. A `deferred` Hotspot carries `deferred: {assumption, owner, target_step}`; a `decided` or `moot` one carries a `decision` (the validator requires it in a design).

A `decided` Hotspot names in `carried_by` where its decision stands in the model: a list of element IDs, for example `[BC01-C02, BC01-INV02]`, or `{none: <why>}` when no element is necessary, for example because the decision leaves something out of scope. An element is everything with an ID except a Hotspot or a gap; for a term or a boundary, name the context. The validator reports an ID that does not exist and a `carried_by` on a Hotspot that is not decided. It cannot check that the element says what the decision says; the model review does that.

### Sticky notation

All event diagrams share these shapes and colours.

| Element | Shape | Colour |
|---|---|---|
| Actor | rectangle | yellow |
| Command | rectangle | blue |
| Domain Event | rounded rectangle | orange |
| Policy | hexagon | purple |
| External system | rectangle | pink |
| Read Model | rectangle | green |
| Aggregate | rectangle, thick border, labelled `«Aggregate»` | gold |
| Element of another context | rectangle, dashed outline | white |

### Event flow

![Event flow](domain-model-format/example/diagrams/event-flow.svg)

Read from left to right. An Actor points to the Command it issues, the Command to the Event it produces. Events sit in a box per Bounded Context. A Policy has an arrow from the Event it reacts to and an arrow to the Command it triggers. An External system hangs dotted from the Command that uses it, a Read Model dotted to the Actor it serves. Goals do not appear here.

## Goals (GRL)

The goals of an Actor follow GRL, the goal language of the User Requirements Notation (ITU-T Z.151). Vocabulary, textual syntax and element shapes are taken over, the tools are not.

| Field | GRL concept |
|---|---|
| `actors[].goals[]` with `kind: goal` (default) | Goal |
| `actors[].goals[]` with `kind: softgoal` | Softgoal, a quality to satisfy |
| a Command | Task |
| a Read Model with `contributions` | Resource |
| `goals[].decomposes: G##` | Decomposition link from a sub-element to the goal it decomposes (within one Actor) |
| `commands[].means_to: [G##]` | Means-ends link from the Command to the goal it achieves |
| `contributions: [{to, type}]` on a goal, a Command or a Read Model | Contribution link; `type` is one of MAKE, HELP, SOME+, UNKNOWN, SOME-, HURT, BREAK, AND, OR, EQUAL |

Rules the validator applies: a goal that is not a softgoal needs a Command as its means, directly or through all of its sub-goals; when an Actor issues that Command on the timeline, it must be the Actor of the goal, and a Command that no Actor issues (a Command of the system) can be the means too; a softgoal needs at least one positive contribution (any type except HURT, BREAK, SOME-), from a Command, another goal or a Read Model; a Read Model contributes only to goals of an Actor it serves, and it is never the means to a goal; decomposition stays within one Actor and has no cycle.

![Goals](domain-model-format/example/diagrams/goals.svg)

| Element | Shape |
|---|---|
| Actor | boundary box around its goals |
| Goal | rounded rectangle |
| Softgoal | cloud |
| Command (task) | hexagon |
| Read Model (resource) | rectangle |

| Link | Drawing |
|---|---|
| Decomposition | solid arrow from the sub-goal to the goal, labelled "decomposition" |
| Means-ends | solid arrow from the Command to the goal, labelled "means-end" |
| Contribution | dotted arrow, labelled with its type |

The sources describe the element shapes and the textual syntax, but not the drawing of the links; the link drawing is this renderer's own. Not taken over: goal evaluation, importance, beliefs, dependency and correlation links. `render.py grl` writes the model as `ACTOR`, `GOAL`, `SOFTGOAL`, `TASK`, `RESOURCE`, `DECOMPOSITION`, `MEANS-ENDS` and `CONTRIBUTION` lines, written from the examples of the GRL ontology page and not checked by a GRL parser. Goals appear in their own picture and as text in the Actors table, never in the other diagrams.

## Design (`<bc-folder>/design.yaml`)

`context` is `{id, name}`, `depth` is `full` or `lean`. A lean design needs `why_lean`, `aggregates`, `commands`, `externals` and `hotspots`; a full design needs `aggregates`, `commands`, `events`, `policies`, `read_models`, `externals`, `abuse_cases`, `hotspots` and `implementation_order`. A lean design may carry the other sections too.

| Section | Entry |
|---|---|
| `aggregates[]` | `{id, name, root, entities, value_objects, states, invariants[]}`; an invariant is `{id, rule, security, source}`, `security: true` marks a security invariant |
| `commands[]` | `{id, from, name, actor, actor_from, may, aggregate, events, creates, allowed_in, moves_to}` |
| `events[]` | `{id, name, aggregate}`; a Big-Picture Event keeps its `E##` |
| `policies[]` | `{id, from, when, then}` |
| `read_models[]` | `{id, from, name, serves, content}` |
| `externals[]` | `{id, system, acl_translates, kept_out}`: the anti-corruption layer towards an external system |
| `abuse_cases[]` | `{id, abuse, stride, prevented_by, protection_need}`; `stride` is a set of S, T, R, I, D, E |
| `hotspots[]` | like the Big-Picture Hotspot, plus `from` |
| `open_for_spec[]` | `{note, board_ref}` |
| `big_picture_gaps[]` | `{id, gap, refs, status, resolution}`: what the design found missing or wrong in the Big Picture; `id` is `BC##-U##`, `refs` are Big-Picture IDs that must exist, `status` is `open` or `resolved` (resolved needs a `resolution`). An open gap keeps the context from being done; `--status` lists it under `big_picture_revision_needed` |
| `implementation_order[]` | Aggregate IDs in build order |

### Fields that need a word

| Field | Meaning |
|---|---|
| `from`, `actor_from` | The Big-Picture element (Command, Policy, Read Model, Hotspot, Actor) the design element refines. `--status` lists the Big-Picture elements no design refines yet |
| `may` | `{rule, hotspot}`: who may issue the Command and under which condition, and the Hotspot that keeps it open, if any. When that Hotspot is `decided` or `moot`, write the decision into `rule` and remove `hotspot`; the validator reports it otherwise |
| `states` | The lifecycle states of an Aggregate, when it has one |
| `creates` | The Command creates the Aggregate; it needs `moves_to` and no `allowed_in` |
| `allowed_in` | The states in which the Command may be issued |
| `moves_to` | The state after the Command. If the outcomes of a Command lead to different states, name one state for each Event: `{E14: accepted, E48: rejected}`. Each key is an Event of the Command |
| `prevented_by` | An invariant, Command, Hotspot, Read Model, external system or edge that stops the abuse case; a Hotspot only while it is open or deferred |

In an Aggregate with states, every Command either creates the Aggregate or lists `allowed_in`; an unlisted Command never means "any state".

### Policies live in the reacting context

A Policy's `when` is an Event of the same design, or the Big-Picture ID of an Event of an upstream context (a Context Map edge points from that context to this one). Its `then` is always a Command of the same context. A Policy that reacts to an upstream Event needs an `open_for_spec` entry with the Policy's ID as `board_ref`: how that Event reaches the Policy (synchronous or asynchronous, delivery guarantee, idempotency, versioning) is a decision of the architecture, not a gap of the model.

An Event of another context can also move an Aggregate to its next state. The Policy reacts to the Event and triggers a Command of its own context, and the Command carries `allowed_in` and `moves_to`. Example: whenever `E02` Order cancelled, then `BC02-C03` Void invoice, from `open` to `voided`. This also applies when a downstream context reports a result back, but that flow needs an edge of its own in the Context Map, from the reporting context to this one. Without the edge the validator reports the Policy; the missing edge is an entry in `big_picture_gaps`.

### Flow diagram

![Flow](domain-model-format/example/bc01-ordering/diagrams/flow.svg)

Actor to Command to Aggregate to Event, with the Policy chains, in the sticky notation above; an element of another context is dashed.

### State diagram

![States](domain-model-format/example/bc01-ordering/diagrams/states-bc01-agg01.svg)

One diagram per Aggregate that has states: a transition for every Command with `moves_to`, labelled with the Command's name, from each state in `allowed_in`, or from the initial point for a Command that creates the Aggregate. A Command with one state for each Event gives one transition for each, with the name of the Event after the name of the Command.

## Catalog (`design-level-catalog.yaml`)

| Field | Meaning |
|---|---|
| `contexts[]` | `{bc, name, folder, subdomain, mvp, depth, order, events, aggregate_candidates, hotspots, external_systems}`; `order` for a full context only |
| `constraints[]` | `{id, context, text, source}`; every constraint is cited as `CON##` by an invariant of its context's design |
| `team[]` | `{context, experts[]}`; a full context needs an entry |
| `blocking_hotspots[]` | `{id, question, context, round, source}`; a Hotspot that is already `deferred` or `decided` in the Big Picture does not block |
| `working_mode` | `coaching` or `fast` |
| `rounds` | The maximum rounds per run, at least 7 |

A Hotspot the catalog assigns to a context is carried by that context's design. The generated catalog shows a column "Design (derived)" that tells whether the context's `design.yaml` exists; it is not part of the YAML.

## Generated Markdown

| File | Content |
|---|---|
| `context-map.md` | Contexts and edges as tables, the Context Map image |
| `ubiquitous-language.md` | One table per context, the term matrix, the language map image |
| `event-storming.md` | Event flow image, Actors with goals, Commands with goal links, timeline, Policies, Read Models, external systems, goals image, subdomains, per-context Events, Hotspots, next steps |
| `design-level-catalog.md` | The catalog tables |
| `<bc-folder>/design.md` | The design as tables, with the flow and state images |

Every generated file starts with a comment that says so. A diagram is an SVG image in `diagrams/` next to the Markdown file, with its Mermaid source `diagrams/<name>.mmd` beside it. Images, not embedded blocks, because the goal view uses cloud shapes that need a newer Mermaid than many Markdown viewers bring. An empty section ends with "None.", so an empty section does not look like an omission. A lean design lists, under "Not part of a lean design", the sections it leaves out.

## What the validator checks beyond the schema

- Context Map: unique IDs and names, at least one Bounded Context, edge ends exist, no edge to itself.
- Glossary: every context has a section, conflicts and relations resolve as described above, no term defined twice in a context.
- Big Picture: contexts match the Context Map, every reference on the timeline and in Policies, Read Models, goals and Hotspot `blocks` resolves, every Event and every Command appears on the timeline, an Actor stands only on rows with a Command and issues at least one, no Actor carries the name of a context or External System (in parentheses either), a row's `policy` reacts to the row's Event, no Policy triggers the Command that produces its own `when` Event, a Command without an Actor on any row is the `then` of a Policy, every open Hotspot has an assumption and blocks, `deepen_next` or `ddd_lite_reason` is set, every external system has an `X##` row in the Context Map. A goal that an open Hotspot names under `blocks` is not checked for its means until the Hotspot is settled.
- Context Map: an External System on an edge with an Anti-Corruption Layer is upstream.
- Folder: a YAML file that is none of the model's files (a partial file, for example) is reported.
- Design: IDs match their prefix and are unique, Commands and Events name existing Aggregates and Events, every Event is produced by a Command, `from` and `actor_from` resolve and the Actor name matches, Policies obey the ownership rule, abuse cases name an existing defence and no decided or moot Hotspot as one, a Hotspot that is not deferred has a decision, no Command names a decided or moot Hotspot under `may`, `carried_by` names existing elements and stands only on a decided Hotspot (in the Big Picture too), state rules as above.
- Catalog: rows match the Context Map (a difference is reported as stale), Events and Hotspots exist and belong to the row's context, constraints are cited, a full context has a team, the design agrees on depth and Events.

The validator also prints `hints`. A hint names a spot where a decision may not have reached the model. It can be right as it stands, so it changes neither `ok` nor the exit code:

- A Hotspot of the Big Picture or of a design is decided, but has no `carried_by`.
- A design cites one of its own elements without the context prefix, such as `INV29` in place of `BC02-INV29`. A bare ID names an element of the Big Picture. The hint leaves out an ID that the Big Picture has too, because it cannot tell which one is meant.
- No Command leads to a state of an Aggregate. `moves_to` is missing on a Command, or the Command is missing.
- A rule of an invariant or a Command calls something open in the same sentence as a settled Hotspot or a resolved gap. The search knows English and German words such as "open" and "pending".
- A state of an Aggregate is left only by a Command that is allowed in every state, such as an abort. Then a Command is possibly missing. If an Event of another context moves the Aggregate on, write a Policy that reacts to this Event and a Command of this context that the Policy triggers.
