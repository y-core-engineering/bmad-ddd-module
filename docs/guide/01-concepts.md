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
| Subdomain | How much a context matters: Core (what differentiates you), Supporting (needed, not differentiating), Generic (buy it), or External for a system outside | `subdomain` on a context | Ordering is Core, Billing Supporting, the payment provider External |
| Context Map | The contexts and the relationships between them | `context-map.yaml` (`edges`, `K-01`) | Ordering publishes placed orders to Billing |
| Ubiquitous Language | The agreed terms of a context | `glossary.yaml` | "Order" in Ordering, "Order" in Billing |
| Aggregate | A cluster of objects that changes as one unit and guards its rules | `design.yaml` (`BC01-AGG01`) | Order |
| Invariant | A rule an Aggregate must never break | `design.yaml` (`BC01-INV01`) | The total equals the sum of its lines |
| Abuse case | How someone could misuse a feature, classified by STRIDE | `design.yaml` (`BC01-M01`) | A customer cancels another customer's order |
| STRIDE | Six kinds of threat: **S**poofing, **T**ampering, **R**epudiation, **I**nformation disclosure, **D**enial of service, **E**levation of privilege | `stride: [E, T]` on an abuse case | the cancel abuse is Elevation and Tampering |
| Anti-Corruption Layer (ACL) | A translation layer that keeps another system's model out of a context | `patterns` on an edge, `externals` in a design | Billing translates payment results into its own Events |
| Published Language, Open Host Service | Context Map patterns: a documented format the upstream publishes; an upstream that offers a stable service interface to everyone | `patterns` on an edge (`K-01`, `K-02`) | Ordering publishes placed orders |
| Event Storming | A workshop method: lay out the Events of a domain on a timeline and ask where the questions are. Big Picture is the whole-domain variant, Design Level the per-context one | the two skills | |
| GRL, URN | Goal-oriented Requirement Language and the User Requirements Notation it belongs to (ITU-T Z.151): goals, softgoals (qualities), and how tasks serve them | `goals` of an Actor, `means_to`, `contributions` | "Ordering feels quick" |

## BMad in two paragraphs

The module is a community module for the [BMad Method](https://github.com/bmad-code-org/BMAD-METHOD), a set of skills and agent personas for planning and building software with an AI agent. The ones this guide mentions: John (`bmad-agent-pm`) writes a PRD, Sally (`bmad-agent-ux-designer`) the UX contract, Winston (`bmad-agent-architect`) an architecture document that fixes the decisions which keep separately built parts consistent, Sofia (`bmad-agent-po`) the ticket tree. A ticket tree is an initiative that splits into epics and epics into stories, each ticket being the specification at its level. `bmad-build` implements one story or feature (plan, code, review, verify), `bmad-retrospective` closes an epic, and `bmad-customize` changes how a skill behaves per project, which is how this module's two optional bindings are made.

BMad covers requirements and the build, but none of its skills models the domain: Bounded Contexts, a Context Map, a glossary per context, Event Storming and invariants are missing, and the module adds them.

## What the four skills add

- Big Picture (strategic design): which parts of the domain exist, how they relate, what words they use. This is where a team learns that "order" means one thing to the customer and another to the accountant, and draws the boundary between them.
- Design Level (tactical design): inside one context, which Aggregates guard which invariants, who may issue each Command, which Events follow, where the security-relevant rules and the abuse cases are.
- Model review: whether the model, after each storming, and the planning documents built on it (PRD, UX contract, architecture, tickets) can be trusted as the next step's input: decisions carried out, no gap worked around, no document contradicting the model.
- Model check (conformance): whether the code, after it has been built, still reflects the model.

## How the pieces fit

```text
idea / brief ──► Big Picture ──► context-map.yaml, glossary.yaml, event-storming.yaml
                                        │
                                        ▼
                  design-level-catalog.yaml (plan) ──► <context>/design.yaml (one per context)
                                        │
                                        ▼
                               model review ──► findings ──► you decide: fix / accept / leave open
                                        │
                                        ▼
   John (PRD), Sally (UX), Winston (architecture), Sofia (tickets) ──► model review
                                        │
                                        ▼
                                 bmad-build (code)
                                        │
                                        ▼
                               model check ──► findings ──► you decide: fix code / update model / accept
```

The model has two ID layers. The Big Picture numbers its stickies globally (`E01`, `C01`, `P01`, `H01`). A design numbers its own elements per context (`BC01-C01`, `BC01-INV01`). A design links the layers with `from`: its command `BC01-C01` has `from: C01`. The validator checks every link, and `validate.py --status` lists the Big-Picture elements that no design refines yet. The full table of prefixes is in [`docs/notation.md`](../notation.md#identifiers).

The YAML files are what agents write and what the scripts read. For people, `render.py markdown` writes `context-map.md`, `ubiquitous-language.md`, `event-storming.md`, `design-level-catalog.md` and one `design.md` per context, with the diagrams as SVG images beside them. You read the Markdown and edit only the YAML. The reasons for YAML are in [ADR-0001](../adr/ADR-0001-domain-model-format.md): a JSON schema validates it, and the diagrams look the same whichever model wrote the file.

## What stays Markdown

The state of a run stays in Markdown: the facilitator's `board.md` (the wall and its status line), `rounds/round-NN/<role>.md` (each participant's contribution), `workshop-brief.md`, the memlogs (`big-picture.memlog.md`, `design-level.memlog.md`, `design.memlog.md`), reviewer reports under `reviews/`, and `code-map.md` for the model check. These are written by the skills and read by them when a run resumes.

## Who reads the model afterwards

| Reader | What it takes |
|---|---|
| Sofia, `bmad-agent-po` | everything, as the sources of an initiative or epic ticket; the points under `open_for_spec` become requirements |
| John, `bmad-agent-pm` | the brief, the Actors with their goals, the event flow for journeys, the designs' invariants, the glossary and the Context Map; once bound he plays them back instead of asking for a brain dump (see [page 2](02-install.md#optional-bindings)) |
| Winston, `bmad-agent-architect` | the Context Map for the major boundaries; `open_for_spec` for the hand-overs between contexts and the mechanisms behind trust boundaries |
| Sally, `bmad-agent-ux-designer` | the glossary for labels, the contexts for information architecture (once bound, see [page 2](02-install.md#optional-bindings)) |
| `bmad-build` | the designs, named in the request or the ticket |
| `ycore-ddd-model-review` | the whole model with its memlogs and boards, and the planning documents, held against each other |
| `ycore-ddd-model-check` | glossary, Context Map and designs as the yardstick |

Some decisions belong to the architecture: whether an Event between two contexts arrives synchronously or asynchronously, with which guarantee, and what mechanism secures a trust boundary. The model lists every such hand-over, and the guide calls these points *open for spec*.
