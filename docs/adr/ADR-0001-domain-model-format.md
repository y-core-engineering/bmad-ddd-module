# ADR-0001: A structured source format for the domain model, diagrams rendered by script

Status: accepted
Date: 2026-12-06

## Context

The skills write the domain model as Markdown tables and Mermaid blocks (`context-map.md`, `ubiquitous-language.md`, `event-storming.md`, `<bc>/design.md`). The tables are the record; `check_artifacts.py` and `check_design.py` parse them back with regular expressions, and `ycore-ddd-model-check` reads them as its yardstick.

Two problems follow:

1. Parsing Markdown tables is fragile (escaped pipes, column order, free text in cells) and every reader re-implements it.
2. Diagrams are written by the agents. `facilitate.md` requires "Mermaid code blocks" and `check_artifacts.py` only tests that a ` ```mermaid ` block exists. Layout, direction, node labels, colours and grouping are left to the model, so different LLMs produce visibly different diagrams of the same model.

Alternatives looked at: Context Mapper's CML as the source (no construct for security invariants, `May` permissions, Hotspots, glossary, our IDs; Java toolchain), a custom DSL with its own parser (best to read, but grammar, error messages and editor support to maintain).

## Decision

1. The domain model is **YAML validated by a JSON Schema** (`skills/bmod-ycore-ddd/scripts/schema.json`). Four file kinds share one schema, selected by `kind`: `context-map`, `glossary`, `design` (one per Bounded Context), `event-storming` (Big-Picture timeline: actors, commands, events grouped by context, policies, externals, read models, hotspots).
2. The YAML files are the **single source**. The Markdown files become generated views; nobody edits them by hand.
3. **Agents never author diagrams.** A deterministic script renders every diagram from the YAML, with fixed notation (the sticky colours and emoji of `facilitate.md`, one layout direction per view, labels taken verbatim from the model, sorted by ID). Same model in, same diagram out, whichever LLM wrote the model. The existing Mermaid-to-SVG pipeline (`skills/bmod-ycore-ddd/scripts/mermaid-render.sh`) stays for the README.
4. **CML is an export**, generated from the YAML (`cm validate`, Context Map graphic, PlantUML), optional and only when `cm` is installed. Invariants, `May`, abuse cases and Hotspots have no CML counterpart and are left out of the export.
5. Prose stays Markdown: reviewer reports, memlogs, brief, the human-readable `design.md` text around the tables.

## Views (all rendered, none written by agents)

| View | From | Notation |
|---|---|---|
| Context Map | `context-map.yaml` | one node per context labelled name and subdomain, edges upstream to downstream labelled with the pattern abbreviations and what flows, trust boundaries dashed, externals in their own colour |
| Event flow (Big Picture) | `event-storming` kind | left to right, Actor, Command, Event (grouped per context), Policy, External (dotted from the Command), Read Model (dotted to the Actor it serves) in the sticky colours |
| Aggregate flow per context | `design.yaml` | `flowchart LR` of Command to Aggregate to Event to Policy chains |
| Glossary conflicts | `glossary.yaml` | a table of terms that differ across contexts |

Output format: the generated Markdown shows every diagram as an SVG image; the Mermaid source is generated beside it (`diagrams/<name>.mmd`) and rendered with `mermaid-render.sh`. Images instead of embedded Mermaid blocks, because the goal view uses cloud shapes that older Markdown viewers cannot draw, and because SVG reads the same everywhere. Consequence: the generated Markdown has no inline Mermaid block, which the old `check_artifacts.py` and `check_design.py` require, so they no longer accept it; the new validator replaces them. Graphviz is the stronger layouter for context maps but adds a system dependency; revisit if Mermaid layouts get unreadable at 10+ contexts.

## References between files

Two ID layers exist by design: the Big Picture numbers its stickies globally (`E01`, `C01`, `P01`, `H01`, `A01`, `R01`), a design numbers its own elements per context (`BC01-C01`, `BC01-P01`, `BC01-H01`); events keep their Big-Picture ID. A design links the layers explicitly: `from` on Commands, Policies, Hotspots and Read Models, `actor_from` on Commands, `source` is an ID (`{id: C01}`, also a constraint `CON01`) or a document (`{doc: idea.md, section: Result}`); `validate.py` resolves IDs, and documents when given `--root`. `validate.py --status` lists the Big-Picture elements that no written design refines yet. These rules came out of consumer check runs: the first runs of six BMad personas on the example all failed on unresolved sources, unlinked IDs and a permission that pointed at a Hotspot.

## Goals, protection reasons, states, hand-overs

Findings of the consumer check runs that the method now covers:

- **Actor goals** are part of the model, written in the vocabulary of GRL, the goal language of URN (ITU-T Z.151): the Actor owns elements, a `goal` or a `softgoal` (a quality); the Command plays the task. Links are `decomposes` (an element is part of the goal it decomposes, within one Actor), `means_to` on a Command (GRL means-ends link, task to goal) and `contributions` with the GRL contribution types (MAKE, HELP, SOME+, UNKNOWN, SOME-, HURT, BREAK, AND, OR, EQUAL). `validate.py` requires every hard goal to have a Command as its means, directly or through all its sub-goals, requires the Command to be issued by the goal's Actor on the timeline, and requires every softgoal to receive a positive contribution. The goals are drawn only in their own view (`render.py goals`, the `## Goals` section of `event-storming.md`) in the GRL shapes (goal a rounded rectangle, softgoal a cloud, Command as task a hexagon, the Actor as a boundary) and appear in the other diagrams not at all; `render.py grl` writes the same model in the textual syntax of the GRL ontology page. Taken over: syntax, vocabulary and shapes. Not taken over: the tools (jUCMNav and the like), goal evaluation, importance, resources, beliefs, dependency and correlation links. The sources describe the element shapes and the textual syntax but not how the links are drawn, so the link drawing (labelled solid or dotted arrows) is this renderer's own, and the textual export is written from the page's examples without a GRL parser to check it; Z.151 itself and the TURN thesis were not readable. Sources: [GRL ontology](https://www.cs.toronto.edu/km/GRL/grl_syntax.html), [ITU-T Z.151 contents](https://www.itu.int/dms_pubrec/itu-t/rec/z/T-REC-Z.151-201810-I!!TOC-HTM-E.htm), [iStar 2.0 guide](https://ifi.uzh.ch/dam/jcr:dc1e764b-3e84-4ae0-a5fb-f7d2b4645b4e/iStar2.0_guide.pdf).
- **Ubiquitous Language** gets a language map: per Bounded Context its terms with the relations between them (`relations` on a term, to another term of the same context), the same term in two contexts joined by a dotted line, each with its own relations; plus a term matrix (terms as rows, contexts as columns). `validate.py` requires a relation to name a term of the same context and a declared conflict to name a context that defines the term. Bounded Contexts are boxes, not the overlapping ellipses of the usual sketch, because the diagram language cannot draw those.
- **Protection reason**: a context or external system with a protection need can record why, with a structured source (`protection_reason: {reason, source}`), resolved like every other source. The mechanism that secures a trust boundary stays a decision of the architecture.
- **Aggregate states**: an Aggregate may list `states`; a Command names the states it is `allowed_in` and the state it `moves_to`. The renderer draws the lifecycle as a state diagram per Aggregate; `validate.py` rejects a state the Aggregate does not list.
- **Policies live in the reacting context.** A Policy's `when` is an Event of its own design or the Big-Picture ID of an Event of an upstream context (a Context Map edge from that context to this one), its `then` a Command of its own context; a sender never calls into another context. `validate.py` checks the edge. The old `check_design.py` rejects such a Policy (it wants `Whenever` in the file's own Events); the new validator replaces it.
- **Hand-overs between contexts belong to the architecture.** Whether the Event that triggers such a Policy arrives synchronously or asynchronously, with which guarantee, idempotency and versioning, is not part of the domain model. The model only has to make every such hand-over visible: `validate.py` requires an `open_for_spec` entry whose `board_ref` is the Policy's ID. Winston (`bmad-agent-architect`) reads that list as his input; his consumer lens treats these decisions as his tasks, not as gaps of the model. The same holds for the mechanism behind a trust boundary.
- **Carry-over rules.** A Hotspot that the catalog assigns to a context is carried by that context's design (`from`); every constraint of a context is cited as `CON##` by an invariant of its design; in an Aggregate with states every Command is either `creates: true` or lists `allowed_in`, so "works in every state" is never a silent default.
- **Constraints** (retention, regulation) are already constraints with IDs (`CON01`) that an invariant can cite as its source; they are not a model element of their own.

## Consequences

- Positive: schema validation replaces regex parsing; the checkers shrink to cross-reference rules (IDs exist, edges point at known contexts, Commands name known Aggregates). Diagrams become reproducible and diffable. A drift check can fail when a generated file differs from its render.
- Positive: the format is the stable interface for the model check, CML export and later tools.
- Negative: all three skills, both checkers, the model check and the README change. YAML needs quoting care (`may: {rule: "Authenticated, own cart"}`), which the example already hit. Human reading goes through the rendered Markdown.
- Negative: new dependencies. Schema validation in the skills needs a JSON Schema library (`jsonschema`) and a YAML parser (`pyyaml`) in the `uv run` script headers. REQUIRES APPROVAL.
- Settled after the trial run of 0.3.0-beta.1 (headless Big Picture on `examples/hello-world`): open Hotspots live in the YAML with `status: open` and `validate.py` also reports a Hotspot that only `board.md` holds; schema errors name the failing key; timeline rows need only an Event; glossary terms may list `ambiguities`; an unknown protection need points at a Hotspot; a participant may be skipped only under DDD-lite and with a logged reason; the gate applies only fixes that restore what the sources already say. Fixed after a second trial run with four persona runs on its result (Sofia and Sally: designable and sliceable; John and Winston: not yet, because of the open protection need, a domain answer): open Hotspots carry `assumption` and `blocks`, `open_for_spec` notes and glossary terms may carry IDs, a system Command may be a means to a goal, a protection reason must not cite the Hotspot that asks for the need, `render.py` accepts flags in any position. Still open: a migration script for existing models (not planned, breaking change).

## Migration

Done in release 0.3.0-beta.1 (branch `feat/yaml-domain-model`), in this order:

1. Toolkit into the module (`skills/bmod-ycore-ddd/scripts/`: `schema.json`, `validate.py`, `render.py`, `mermaid-render.sh`, listed in `bmod.toml`); CI installs `pyyaml` and `jsonschema`.
2. Big Picture writes `context-map.yaml`, `glossary.yaml`, `event-storming.yaml`; `check_artifacts.py` removed.
3. Design-Level writes `design-level-catalog.yaml` and `design.yaml`; routing through `validate.py --status` and `--context`; `check_design.py` removed.
4. Model check names the YAML files as its yardstick; its scripts and the code map (`code-map.md`) are unchanged.
5. README, module help and evals follow.
6. Trial run: a headless Big Picture on the hello-world idea produced a valid model and its images; the findings that blocked a clean result (open Hotspots in the YAML, unreadable schema errors, an unapproved headless brief) are fixed, the rest is listed under Open.

Existing Markdown models are not converted (breaking change of the beta; run the Big Picture again). Not done: the optional export to CML.
