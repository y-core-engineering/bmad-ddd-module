# 1. Concepts

This page fixes the words the rest of the guide uses and shows where each one ends up in the files. It assumes no DDD background; if you know DDD, skim the first table and read "How the pieces fit".

## The vocabulary

| Term | Meaning | Where it lives | Example (the shop) |
|---|---|---|---|
| Domain Event | Something that happened, in the past tense | `event-storming.yaml` (`events`, `E01`) | Order placed |
| Command | An intention that a person or the system acts on | `commands` (`C01`) | Place order |
| Actor | Who issues a Command; has goals | `actors` (`A01`) | Customer, Accountant |
| Policy | "Whenever this Event, then this Command" | `policies` (`P01`) | Whenever Order placed, create invoice |
| Read Model | Information an Actor needs in order to decide | `read_models` (`R01`) | Open invoices |
| External System | A system outside the one being built | `externals` (`X01`) | Payment provider |
| Hotspot | A question nobody can answer from the sources | `hotspots` (`H01`) | Does a cancelled order still produce an invoice? |
| Bounded Context | A boundary inside which every term has exactly one meaning | `context-map.yaml` (`BC01`) | Ordering, Billing |
| Subdomain | How much a context matters: Core, Supporting or Generic | `subdomain` on a context | Ordering is Core, Billing Supporting |
| Context Map | The contexts and the relationships between them | `context-map.yaml` (`edges`, `K-01`) | Ordering publishes placed orders to Billing |
| Ubiquitous Language | The agreed terms of a context | `glossary.yaml` | "Order" in Ordering, "Order" in Billing |
| Aggregate | A cluster of objects that changes as one unit and guards its rules | `design.yaml` (`BC01-AGG01`) | Order |
| Invariant | A rule an Aggregate must never break | `design.yaml` (`BC01-INV01`) | The total equals the sum of its lines |
| Abuse case | How someone could misuse a feature, classified by STRIDE | `design.yaml` (`BC01-M01`) | A customer cancels another customer's order |

## What the three skills add

BMad elicits requirements but does not model the domain. The module fills three places:

- **Strategic design** (Big Picture): which parts of the domain exist, how they relate, what words they use. This is where a team learns that "order" means one thing to the customer and another to the accountant, and draws the boundary between them.
- **Tactical design** (Design Level): inside one context, which Aggregates guard which invariants, who may issue each Command, which Events follow, where the security-relevant rules and the abuse cases are.
- **Conformance** (model check): whether the code, after it has been built, still reflects the model.

## How the pieces fit

```text
idea / brief ──► Big Picture ──► context-map.yaml, glossary.yaml, event-storming.yaml
                                        │
                                        ▼
                  design-level-catalog.yaml (plan) ──► <context>/design.yaml (one per context)
                                        │
                                        ▼
         Sofia (tickets), Winston (architecture), bmad-build (code)
                                        │
                                        ▼
                               model check ──► findings ──► you decide: fix code / update model / accept
```

Two things make this work in practice.

**Two ID layers.** The Big Picture numbers its stickies globally (`E01`, `C01`, `P01`, `H01`). A design numbers its own elements per context (`BC01-C01`, `BC01-INV01`). A design links the layers with `from`: its command `BC01-C01` has `from: C01`. The validator checks every link, and `validate.py --status` lists the Big-Picture elements that no design refines yet. The full table of prefixes is in [`docs/notation.md`](../notation.md#identifiers).

**Generated views.** The YAML files are what agents write and what the scripts read. For people, `render.py markdown` writes `context-map.md`, `ubiquitous-language.md`, `event-storming.md`, `design-level-catalog.md` and one `design.md` per context, with the diagrams as SVG images beside them. You read the Markdown; you change the YAML. The reasons for YAML are in [ADR-0001](../adr/ADR-0001-domain-model-format.md): schema validation instead of parsing tables, and diagrams that look the same whichever model wrote the file.

## What stays Markdown

State of a run is not the model, so it stays prose: the facilitator's `board.md` (the wall and its status line), `rounds/round-NN/<role>.md` (each participant's contribution), `workshop-brief.md`, the memlogs (`big-picture.memlog.md`, `design-level.memlog.md`, `design.memlog.md`), reviewer reports under `reviews/`, and `code-map.md` for the model check. These are written by the skills and read by them when a run resumes.

## Who reads the model afterwards

| Reader | What it takes |
|---|---|
| Sofia, `bmad-agent-po` | everything, as the sources of an initiative or epic ticket; the points under `open_for_spec` become requirements |
| John, `bmad-agent-pm` | the glossary for its terms, the Context Map and the event flow for scope |
| Winston, `bmad-agent-architect` | the Context Map for the major boundaries; `open_for_spec` for the hand-overs between contexts and the mechanisms behind trust boundaries |
| Sally, `bmad-agent-ux-designer` | the glossary for labels, the contexts for information architecture (once bound, see [page 2](02-install.md#optional-bindings)) |
| `bmad-build` | the designs, named in the request or the ticket |
| `ycore-ddd-model-check` | glossary, Context Map and designs as the yardstick |

Some of these decisions belong to the architecture, not to the model: whether an Event between two contexts arrives synchronously or asynchronously, with which guarantee, and what mechanism secures a trust boundary. The model only has to make every such hand-over visible; the guide calls these points *open for spec*.
