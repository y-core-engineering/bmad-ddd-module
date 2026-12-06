# 3. The running example

A small web shop: customers place and cancel orders, every placed order is invoiced, invoices are settled through an external payment provider. The whole idea is [`idea.md`](../domain-model-format/example/idea.md); the finished model is the folder [`docs/domain-model-format/example/`](../domain-model-format/example/).

This page walks that model file by file, so that you know what you are working towards before the next pages show how to get there. Everything quoted here is real content of the example (shortened where it says so); paths below are relative to it.

> The example is a hand-written fixture that the module's tests run against, not the output of an agent run. A real run produces more (a board, round files, memlogs, reviewer reports), and its model has the same shape. The excerpts show the shape.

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

(The section *Flow* of [`idea.md`](../domain-model-format/example/idea.md) is left out here: the four steps place an order, invoice it, record the payment, and cancel.)

Two things in it matter later: the *Result* section names constraints (ten years, no card data) that end up as `CON01` and as protection reasons, and *Not part of the idea* (delivery, discounts, stock) keeps the scope closed.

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
     flows: Payment results, trust_boundary: "Internet to Billing"}
```

Every context carries why it exists (`subdomain`, with its reason in `event-storming.yaml`), the most sensitive data it holds, the protection need and where that need comes from. Every edge carries a pattern and says whether it crosses a trust boundary. The generated `context-map.md` shows the same as tables and draws the map:

![Context Map](../domain-model-format/example/diagrams/context-map.svg)

Ordering is the Core context and publishes placed orders to Billing (`K-01`). The payment provider sits outside, behind an Anti-Corruption Layer, across a trust boundary (the thick red arrow): Billing must not trust what arrives from it.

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

The same word meaning different things in two contexts is intended, and it stands in both. The generated term matrix reads across one row:

| Term | BC01 Ordering | BC02 Billing |
|---|---|---|
| Customer | The person who places and cancels orders | The party that is invoiced |
| Invoice | - | The bill for one placed order |
| Order | A customer's request to buy goods | The placed basis of an invoice |
| Order line | One product with a quantity within an order | - |
| Payment | - | Money received against an invoice |

![Language map](../domain-model-format/example/diagrams/language-map.svg)

The language map draws each context with its terms and the relations between them; the same term in two contexts is joined by a dotted line.

### `event-storming.yaml`: the flow

The board holds Actors with their goals, Commands, Events, Policies, External Systems, Read Models, the timeline and the Hotspots:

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

Colours and shapes are fixed by the renderer (Actor, Command, Event, Policy, External System, Read Model), Events are grouped by owning context, and the policy `P01` is the arrow from Ordering to Billing.

Actor goals are written in the vocabulary of GRL, the goal language of URN: a `goal`, a `softgoal` for a quality ("Ordering feels quick", drawn as a cloud), `decomposes` for sub-goals, `means_to` on a Command and `contributions` with a GRL type. They are drawn in their own picture only, so the flow stays readable:

![Goal model in GRL notation](../domain-model-format/example/diagrams/goals.svg)

The validator insists that every hard goal has a Command as its means (directly or through all its sub-goals), and every softgoal receives a positive contribution. A goal that nothing serves is a Hotspot.

The one Hotspot of the example is open on purpose:

| ID | Question | Status | Decision |
|---|---|---|---|
| H01 | Does a cancelled order still produce an invoice? | deferred | assumption: A cancelled order voids its invoice; owner: Product owner; target step: Design-Level of Billing |

It was deferred with the user's word, an assumption, an owner and the step where it returns. The `target_context: BC02` field points at the design that must close it.

## Step 2: the Design Level plans in a catalog

`design-level-catalog.yaml` decides which contexts get a full team run and which a lean note:

| BC | Context | Subdomain | Depth | Order | Events | Aggregate candidates |
|---|---|---|---|---|---|---|
| BC01 | Ordering | Core | full | 1 | E01, E02 | Order |
| BC02 | Billing | Supporting | lean | - | E03, E04 | Invoice |

The table is an excerpt; the generated one also shows the folder, MVP flag, Hotspots, External Systems and whether a design is written. The catalog also holds the constraints (`CON01`: "Orders must be traceable for 10 years", with its source), the team of Domain Experts per context, blocking Hotspots and the working mode.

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

Read it from the bottom up. The abuse case names how someone could misuse the feature, classified along STRIDE (here Elevation of privilege and Tampering), and the invariant that prevents it (`BC01-INV02`, marked `security: true`). That invariant cites the Command it came from. Every constraint of the context is cited by an invariant (`BC01-INV03` for `CON01`). The Command says who may issue it, which Aggregate it acts on, from which state (`allowed_in`) and to which state it moves.

The generated flow and state pictures:

![Command, Aggregate, Event and Policy flow](../domain-model-format/example/bc01-ordering/diagrams/flow.svg)

![States of Order](../domain-model-format/example/bc01-ordering/diagrams/states-bc01-agg01.svg)

### The lean design of Billing (`bc02-billing/design.yaml`)

Billing is Supporting, so it gets a lean design without a team run (`why_lean` says why): at least its Aggregates, Commands, External Systems and Hotspots, with the necessary invariants. Two things in it are worth reading:

```yaml
policies:
  - {id: BC02-P01, from: P01, when: E01, then: BC02-C01}
open_for_spec:
  - {note: "BC02-P01 reacts to the placed orders of Ordering: synchronous or asynchronous, delivery guarantee,
     idempotency key and contract versioning are the architecture's decision", board_ref: BC02-P01}
```

A Policy lives in the context that reacts. `BC02-P01` reacts to `E01`, an Event of the upstream context Ordering, so the validator checks that an edge from Ordering to Billing exists (`K-01`). Ordering never calls into Billing. How the Event travels is not a domain question, so it is listed under `open_for_spec` where Winston finds it.

The external payment provider appears as an ACL with what it translates and what it keeps out:

```yaml
externals:
  - {id: X01, system: Payment provider, acl_translates: Payment results into Payment received, kept_out: Card data}
abuse_cases:
  - {id: BC02-M01, abuse: A forged payment result marks an invoice as paid, stride: [S, T],
     prevented_by: X01, protection_need: High}
```

Because Billing lies behind a trust boundary (`K-02`), the validator requires at least one abuse case in its design.

## What the validator checks across the files

Run `validate.py --folder example` and it resolves every link: each `from` points at a Big-Picture element, each `source` at a real ID, each Policy's `when` at an Event of the same design or of an upstream context, each deferred Hotspot at its target. [`docs/notation.md`](../notation.md#what-the-validator-checks-beyond-the-schema) lists every rule. Change one thing and see: rename `E01` to `E99` in `event-storming.yaml` only, and the validator fails with, among others, `E01 is not an Event of event-storming.yaml` for Ordering's design and `BC02-P01 reacts to E01, not an Event of this file or of an upstream context` for Billing's.

## Where to go from here

| You want | Go to |
|---|---|
| to produce files like these from your own idea | [4. Big Picture](04-howto-big-picture.md), then [5. Design Level](05-howto-design-level.md) |
| to use them in a build | [6. Build and check](06-howto-build-and-check.md) |
| the exact field list | [`docs/notation.md`](../notation.md) |
