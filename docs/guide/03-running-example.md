# 3. The running example

The example is a small web shop. Customers place and cancel orders. The shop invoices each placed order. The customers pay the invoices through an external payment provider. The full idea is [`idea.md`](../domain-model-format/example/idea.md). The completed model is the folder [`docs/domain-model-format/example/`](../domain-model-format/example/).

This page shows the model file by file. Thus you know the result before the next pages show the procedure. The paths on this page are relative to the example folder. A run also makes a board, round files, memlogs and reports of the reviewers.

## The idea

```markdown
## What it is about

A small web shop. Customers order products. Every placed order is invoiced, and invoices are settled through an external payment provider.

## Who uses it

- Customers place and cancel orders.
- The accountant makes sure every placed order is invoiced and paid.

## Result

Orders and invoices are kept apart: what the customer ordered, and what the shop bills. Delivery addresses are personal data. Payment data is regulated, and the shop never stores card data; the payment provider does. Orders must be traceable for ten years.

## Not part of the idea

- delivery and returns
- discounts and loyalty
- stock keeping
```

(This page does not show the section *Flow* of [`idea.md`](../domain-model-format/example/idea.md). It has four steps: place an order, invoice it, record the payment, and cancel.)

The section *Result* contains constraints (ten years, no card data). In the model, they become `CON01` and the source of the protection needs. The section *Not part of the idea* (delivery, discounts, stock) limits the scope.

## Step 1: the Big Picture produces three files

### `context-map.yaml`: contexts and how they relate

```yaml
contexts:
  - {id: BC01, name: Ordering, subdomain: Core, responsibility: Accepts and confirms customer orders,
     most_sensitive_data: Delivery address, protection_need: High,
     protection_reason: {reason: Delivery addresses are personal data, source: {doc: idea.md, section: Result}}}
  - {id: BC02, name: Billing, subdomain: Supporting, ...}
  - {id: X01, name: Payment provider, subdomain: External, ...}
edges:
  - {id: K-01, upstream: BC01, downstream: BC02, patterns: [Published Language], flows: Placed orders, trust_boundary: false}
  - {id: K-02, upstream: X01, downstream: BC02, patterns: [Open Host Service, Anti-Corruption Layer],
     flows: Payment results, trust_boundary: true,
     trust_boundary_note: Internet to Billing}
```

Each context contains these data:

- Its `subdomain`, with an explanation in `event-storming.yaml`
- The most sensitive data that it holds
- Its protection need and the source of this need.

Each edge has a pattern and shows if it goes across a trust boundary. The generated `context-map.md` has the same content as tables, and then the map:

![Context Map](../domain-model-format/example/diagrams/context-map.svg)

Ordering is the Core context and publishes placed orders to Billing (`K-01`). The payment provider is an external system, behind an Anti-Corruption Layer and across a trust boundary (the thick red arrow). Billing must not trust the data that comes from it.

### `glossary.yaml`: one meaning per term and context

```yaml
contexts:
  BC01:
    - term: Order
      definition: A customer's request to buy goods
      conflicts: [{context: BC02, meaning: The basis of an invoice}]
      relations: [{to: Order line, label: has}, {to: Customer, label: placed by}]
  BC02:
    - term: Order
      definition: The placed basis of an invoice
```

The same word can have different meanings in two contexts. This is correct, and the glossary contains the word in the two contexts. In the generated term matrix, each row shows one term across all contexts:

| Term | BC01 Ordering | BC02 Billing |
|---|---|---|
| Customer | The person who places and cancels orders | The party that is invoiced |
| Invoice | - | The bill for one placed order |
| Order | A customer's request to buy goods | The placed basis of an invoice |
| Order line | One product with a quantity within an order | - |
| Payment | - | Money received against an invoice |

![Language map](../domain-model-format/example/diagrams/language-map.svg)

The language map shows each context with its terms and the relations between them. A dotted line connects the same term in two contexts.

### `event-storming.yaml`: the flow

The file contains the Actors with their goals, Commands, Events, Policies, External Systems, Read Models, the timeline and the Hotspots:

```yaml
commands:
  - {id: C01, name: Place order, means_to: [G01], contributions: [{to: G03, type: HELP}]}
  - {id: C03, name: Create invoice, means_to: [G06]}
events:
  - {id: E01, name: Order placed, context: BC01}
  - {id: E03, name: Invoice created, context: BC02}
policies:
  - {id: P01, when: E01, then: C03}
timeline:
  - {actor: A01, command: C01, event: E01, policy: P01}
  - {actor: A02, command: C03, event: E03, read_model: R01}
```

![Event flow](../domain-model-format/example/diagrams/event-flow.svg)

The renderer sets the colors and shapes (Actor, Command, Event, Policy, External System, Read Model). It puts the Events into groups by their context. The policy `P01` is the arrow from Ordering to Billing.

The goals of the Actors use the terms of GRL, the goal language of URN:

- A `goal`
- A `softgoal` for a quality ("Ordering feels quick", shown as a cloud)
- `decomposes` for sub-goals
- `means_to` on a Command
- `contributions` with a GRL type, on a Command, a goal or a Read Model.

The goals have their own picture, and thus the flow stays easy to read:

![Goal model in GRL notation](../domain-model-format/example/diagrams/goals.svg)

These are the two primary rules of the validator for goals. Each hard goal must have a Command as its means, directly or through all its sub-goals. The Actor of the goal must issue this Command. Each softgoal must get a positive contribution. This contribution can come from a Read Model. In the example, the Read Model "Open invoices" helps the softgoal "What is still unpaid is visible at any time". If no element helps a goal, the goal becomes a Hotspot.

The example has one Hotspot, and it is deferred:

| ID | Question | Status | Decision |
|---|---|---|---|
| H01 | Does a cancelled order still produce an invoice? | deferred | assumption: A cancelled order voids its invoice; owner: Product owner; target step: Design-Level of Billing |

The user agreed to defer it, with an assumption, an owner and the step in which the question comes back. The field `target_context: BC02` refers to the design that must make the decision or name a later step.

## Step 2: the Design Level plans in a catalog

`design-level-catalog.yaml` shows which contexts get a full team run and which contexts get a lean note:

| BC | Context | Subdomain | Depth | Order | Events | Aggregate candidates |
|---|---|---|---|---|---|---|
| BC01 | Ordering | Core | full | 1 | E01, E02 | Order |
| BC02 | Billing | Supporting | lean | - | E03, E04 | Invoice |

This table is only a part of the generated table. The full table also has columns for the folder, the MVP flag, the Hotspots, the External Systems and the design status. The catalog also contains these data:

- The constraints (`CON01`: "Orders must be traceable for 10 years", with its source)
- The team of Domain Experts for each context
- The Hotspots that block a run
- The working mode.

## Step 3: a design per context

### The full design of Ordering (`bc01-ordering/design.yaml`)

```yaml
aggregates:
  - id: BC01-AGG01
    name: Order
    entities: [OrderLine]
    value_objects: [Money, Address]
    states: [placed, cancelled]
    invariants:
      - {id: BC01-INV01, rule: The total equals the sum of its lines, security: false, source: {id: C01}}
      - {id: BC01-INV02, rule: Only the owner may cancel a placed order, security: true, source: {id: C02}}
      - {id: BC01-INV03, rule: A placed order is kept for ten years, security: false, source: {id: CON01}}
commands:
  - {id: BC01-C02, from: C02, name: Cancel order, actor: Customer, actor_from: A01,
     may: {rule: The customer who placed the order}, aggregate: BC01-AGG01, events: [E02],
     allowed_in: [placed], moves_to: cancelled}
abuse_cases:
  - {id: BC01-M01, abuse: A customer cancels another customer's order, stride: [E, T],
     prevented_by: BC01-INV02, protection_need: High}
```

Read the design from the bottom to the top:

- The abuse case tells you how a person can misuse the feature. Its STRIDE classes are Elevation of privilege and Tampering. It names the invariant that prevents the abuse (`BC01-INV02`, with the mark `security: true`).
- That invariant refers to the Command that it comes from.
- For each constraint of the context, there is an invariant that refers to it (`BC01-INV03` for `CON01`).
- The Command tells you who has permission to issue it and which Aggregate it changes. `allowed_in` gives the states in which it is permitted, and `moves_to` gives the subsequent state.

These are the generated pictures of the flow and the states:

![Command, Aggregate, Event and Policy flow](../domain-model-format/example/bc01-ordering/diagrams/flow.svg)

![States of Order](../domain-model-format/example/bc01-ordering/diagrams/states-bc01-agg01.svg)

### The lean design of Billing (`bc02-billing/design.yaml`)

Billing is Supporting. Thus it gets a lean design without a team run, and `why_lean` tells you why. A lean design must contain the Aggregates, the Commands, the External Systems and the Hotspots, with the necessary invariants.

A Policy is part of the context that reacts. `BC02-P01` reacts to `E01`, an Event of the upstream context Ordering. Thus the validator makes sure that there is an edge from Ordering to Billing (`K-01`). Ordering does not call Billing. The transport of the Event is a technical question. It is in the list `open_for_spec`, where Winston finds it.

```yaml
policies:
  - {id: BC02-P01, from: P01, when: E01, then: BC02-C01}
open_for_spec:
  - {note: "BC02-P01 reacts to the placed orders of Ordering: synchronous or asynchronous, delivery guarantee,
     idempotency key and contract versioning are the architecture's decision", board_ref: BC02-P01}
```

The external payment provider is an ACL entry. The entry shows what the ACL translates and what it keeps out:

```yaml
externals:
  - {id: X01, system: Payment provider, acl_translates: Payment results into Payment received, kept_out: Card data}
abuse_cases:
  - {id: BC02-M01, abuse: A forged payment result marks an invoice as paid, stride: [S, T],
     prevented_by: X01, protection_need: High}
```

Billing is behind a trust boundary (`K-02`). Thus its design must contain one or more abuse cases.

## What the validator checks across the files

Run `validate.py --folder example`. The validator then examines each link:

- Each `from` must refer to a Big-Picture element.
- Each `source` with an ID must refer to an ID of the model. The validator examines document sources only with `--root`.
- The `when` of each Policy must refer to an Event of the same design or of an upstream context.
- Each deferred Hotspot must have an assumption, an owner and a target step. The target design must not defer it to the same step again.

For the full list of rules, refer to [`docs/notation.md`](../notation.md#what-the-validator-checks-beyond-the-schema).

To see an example, change `E01` to `E99` only in `event-storming.yaml`. The validator then reports errors. Two of them are:

- For the design of Ordering: `E01 is not an Event of event-storming.yaml`
- For the design of Billing: `BC02-P01 reacts to E01, not an Event of this file or of an upstream context`.

## Where to go from here

| You want | Go to |
|---|---|
| to make such files from your idea | [4. Big Picture](04-howto-big-picture.md), then [5. Design Level](05-howto-design-level.md) |
| to use them in a build | [6. Build and check](06-howto-build-and-check.md) |
| the full field list | [`docs/notation.md`](../notation.md) |
