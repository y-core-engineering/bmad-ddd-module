# 1. Concepts

This page defines the terms of the guide and shows where each one is in the files. It is not necessary to know DDD. If you know DDD, read the first table quickly and then go to "How the pieces fit".

## The vocabulary

| Term | Meaning | Where it lives | Example (the shop) |
|---|---|---|---|
| Domain Event | Something that occurred, in the past tense | `event-storming.yaml` (`events`, `E01`) | Order placed |
| Command | A request to do something. An Actor or a Policy starts it. | `commands` (`C01`) | Place order |
| Actor | The person or role that issues a Command. An Actor has goals. A system is not an Actor. | `actors` (`A01`) | Customer, Accountant |
| Policy | "Whenever this Event, then this Command" | `policies` (`P01`) | Whenever Order placed, create invoice |
| Read Model | Information that an Actor uses to make a decision | `read_models` (`R01`) | Open invoices |
| External System | A system that is not part of the system that you build | `externals` (`X01`) | Payment provider |
| Hotspot | A question that the sources do not answer | `hotspots` (`H01`) | Does a cancelled order still produce an invoice? |
| Bounded Context | A boundary in which each term has only one meaning | `context-map.yaml` (`BC01`) | Ordering, Billing |
| Subdomain | How important a context is. Core makes you different from others. Supporting is necessary, but does not make you different. Generic is something that you buy. External is an external system. | `subdomain` on a context | Core: Ordering. Supporting: Billing. External: the payment provider. |
| Context Map | The contexts and the relations between them | `context-map.yaml` (`edges`, `K-01`) | Ordering publishes placed orders to Billing |
| Ubiquitous Language | The agreed terms of a context | `glossary.yaml` | "Order" in Ordering, "Order" in Billing |
| Aggregate | A group of objects that changes as one unit and obeys its rules | `design.yaml` (`BC01-AGG01`) | Order |
| Invariant | A rule that an Aggregate must always obey | `design.yaml` (`BC01-INV01`) | The total equals the sum of its lines |
| Abuse case | How a person can misuse a feature, with its STRIDE class | `design.yaml` (`BC01-M01`) | A customer cancels another customer's order |
| STRIDE | Six types of threat: **S**poofing, **T**ampering, **R**epudiation, **I**nformation disclosure, **D**enial of service, **E**levation of privilege | `stride: [E, T]` on an abuse case | The cancel abuse is Elevation and Tampering |
| Anti-Corruption Layer (ACL) | A translation layer that keeps the model of a different system out of a context | `patterns` on an edge, `externals` in a design | Billing translates payment results into its own Events |
| Published Language, Open Host Service | Context Map patterns. Published Language: the upstream publishes a documented format. Open Host Service: the upstream offers a stable service interface to all. | `patterns` on an edge (`K-01`, `K-02`) | Ordering publishes placed orders |
| Event Storming | A workshop method. The team puts the Events of a domain on a timeline and looks for the questions. The Big Picture is for the full domain, the Design Level is for one context. | the two skills | |
| GRL, URN | GRL is the Goal-oriented Requirement Language. It is a part of URN, the User Requirements Notation (ITU-T Z.151). It shows goals, softgoals (qualities) and how tasks help them. | `goals` of an Actor, `means_to`, `contributions` | "Ordering feels quick" |

## BMad in two paragraphs

The module is a community module for the [BMad Method](https://github.com/bmad-code-org/BMAD-METHOD). BMad is a set of skills and agent personas that plan and build software with an AI agent. This guide refers to these personas and skills:

- John (`bmad-agent-pm`) writes a PRD.
- Sally (`bmad-agent-ux-designer`) writes the UX contract.
- Winston (`bmad-agent-architect`) writes an architecture document. It contains the decisions that make sure that different parts of the system agree.
- Sofia (`bmad-agent-po`) writes the ticket tree. In a ticket tree, an initiative has epics, and an epic has stories. Each ticket is the specification at its level.
- `bmad-build` makes one story or feature: plan, code, review and verification.
- `bmad-retrospective` examines a completed epic.
- `bmad-customize` changes how a skill operates in a project. This module uses it for its three optional bindings.

BMad includes the requirements and the build, but none of its skills models the domain. There is no Context Map, no glossary for each context, no Event Storming and no skill for the invariants of Aggregates. The module adds them.

## What the four skills add

- **Big Picture (strategic design):** It shows the parts of the domain, their relations and their words. Here a team learns that "order" has one meaning for the customer and a different meaning for the accountant. The team then puts the boundary between the two.
- **Design Level (tactical design):** It examines one context. It shows the invariants of each Aggregate, who has permission to issue each Command and which Events follow. It also shows the security rules and the abuse cases.
- **Model review:** It shows if the model and the planning documents (PRD, UX contract, architecture, tickets) are good input for the next step. It looks for decisions that are not in the model, for hidden gaps and for documents that disagree with the model.
- **Model check (conformance):** It shows if the completed code agrees with the model.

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

The model has two layers of IDs:

- The Big Picture gives its stickies global numbers (`E01`, `C01`, `P01`, `H01`).
- A design gives its elements numbers for each context (`BC01-C01`, `BC01-INV01`).

A design connects the layers with `from`. For example, its command `BC01-C01` has `from: C01`. The validator examines each link. `validate.py --status` shows the Big-Picture elements that no design refines. For the full table of prefixes, refer to [`docs/notation.md`](../notation.md#identifiers).

The agents write the YAML files, and the scripts read them. For persons, `render.py markdown` writes these views:

- `context-map.md`
- `ubiquitous-language.md`
- `event-storming.md`
- `design-level-catalog.md`
- One `design.md` for each context.

The SVG diagrams are adjacent to the views. Read the Markdown, but edit only the YAML. [ADR-0001](../adr/ADR-0001-domain-model-format.md) tells you why the format is YAML. A JSON schema validates it, and the diagrams look the same with each language model that wrote the file.

## What stays Markdown

The state of a run stays in Markdown:

- `board.md`: the wall of the facilitator and its status line
- `rounds/round-NN/<role>.md`: the contribution of each participant
- `iterations-log.md`: the results of each round
- `workshop-brief.md`
- The memlogs (`big-picture.memlog.md`, `design-level.memlog.md`, `design.memlog.md`)
- The reports of the reviewers in `reviews/`
- `code-map.md` for the model check.

The skills write these files. When a run continues, the skills read them again.

## Who reads the model afterwards

| Reader | What it gets |
|---|---|
| Sofia, `bmad-agent-po` | All of it, as the sources of an initiative ticket or an epic ticket. The points in `open_for_spec` become requirements. With the binding, Sofia reads the model without a request from you (refer to [page 2](02-install.md#optional-bindings)). |
| John, `bmad-agent-pm` | The brief, the Actors with their goals, the event flow for the journeys, the invariants of the designs, the glossary and the Context Map. After the binding, John shows you this content and does not ask for a brain dump (refer to [page 2](02-install.md#optional-bindings)). |
| Winston, `bmad-agent-architect` | The Context Map for the primary boundaries. `open_for_spec` for the hand-overs between contexts and for the mechanisms of the trust boundaries. |
| Sally, `bmad-agent-ux-designer` | The glossary for labels, the contexts for the information architecture, and the event flow and the designs for the key flows. For this, the binding is necessary (refer to [page 2](02-install.md#optional-bindings)). |
| `bmad-build` | The designs that you name in the request or in the ticket. |
| `ycore-ddd-model-review` | The full model with its memlogs and boards, and the planning documents. It compares them with each other. |
| `ycore-ddd-model-check` | The glossary, the Context Map, the designs and the Event Storming as the reference. |

Some decisions are part of the architecture. For example, the transport of an Event between two contexts can be synchronous or asynchronous, with different guarantees. The mechanism for a trust boundary is also such a decision. The model contains a list of these hand-overs. The guide calls these points *open for spec*.
