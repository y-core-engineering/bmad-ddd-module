# 4. How to run a Big Picture

The Big Picture takes an idea and ends with three YAML files: the Bounded Contexts and how they relate (`context-map.yaml`), the Ubiquitous Language per context (`glossary.yaml`), and the flow of Events with Actors, Commands, Policies, goals and Hotspots (`event-storming.yaml`). This page follows one run from the idea to the accepted model, with the shop from [the running example](03-running-example.md).

Conversations shown here are **illustrative**: they show the shape of a run, not recorded output.

## In short

```text
Run a big picture event storming for docs/idea.md
```

Say that to your agent in a project where the module is set up ([page 2](02-install.md)). You answer a few questions, approve a brief, and either answer Hotspots after each round (Coaching) or once at the end (Fast). What you get, in the domain model folder (`docs/ddd` by default):

```text
context-map.yaml  glossary.yaml  event-storming.yaml      the model (source)
context-map.md  ubiquitous-language.md  event-storming.md  generated, for reading
diagrams/*.svg                                              generated pictures
workshop-brief.md  board.md  rounds/  reviews/  *.memlog.md  the run's state and reviews
```

Time and cost: a headless run on a tiny idea (hello world, one context) took about eight minutes of agent time in our trial; a real domain takes longer, because every round runs one subagent per role and every reviewer lens (three by default) reads the whole model, roughly 100,000 tokens each. A hobby-level run with DDD-lite is a fraction of a launch run. The Coaching path has not been run end to end with a person yet ([what has been tried](07-maintain-and-troubleshoot.md#what-has-been-tried)).

## 1. Write the idea down

The skill works from any text: a product brief, a PRFAQ, a PRD draft or a page of notes. It looks for `*brief*`, `*prfaq*`, `*prd*`, `*idea*` and `*vision*` files if you name none and asks you to confirm the hit.

What makes an idea workable is not length but these parts, which the skill reads into a domain profile:

| Part | Why it matters | Shop |
|---|---|---|
| What it is about, the problem | mission of the workshop | "A small web shop" |
| Who uses it, with their goals | choice of the Domain Expert roles | customers, the accountant |
| The flow, start to end | frame for round 1 and the timeline | place order, invoice, pay, cancel |
| The result, with constraints and regulation | constraints, protection needs | personal data, card data, ten years |
| What is *not* part of it | keeps the scope closed | delivery, discounts, stock |
| External systems | ACL and Generic candidates | the payment provider |

Missing parts are not a blocker: the skill asks about them, one question at a time, in preparation. But what the idea already says is not asked again. The more it says, the fewer questions you answer. See [`idea.md`](../domain-model-format/example/idea.md) for an idea of the right size.

## 2. Start the run

```text
Run a big picture event storming for docs/idea.md
```

Preparation begins with one question before anything else, because the answer sets the depth of the whole run:

```text
Claude: What is at stake: a hobby or experiment, an internal tool, or a product launch?
You:    A product launch.
```

| Stakes | Effect |
|---|---|
| hobby or experiment | DDD-lite by default, two or three Domain Experts, only scope and team are must-answer points |
| internal tool | adds external systems and terms |
| product launch | full profile: business model, regulation, constraints; three to five Domain Experts |

The skill then reads what the project and the machine already answer (the README, code, configuration, the operating system) and does not ask you for those. It shows at most fifteen lines: what it understood in five bullets, how many open points per priority, and the topic it starts with.

### Choose the working mode

| | Coaching path (default) | Fast path |
|---|---|---|
| Preparation | interview, one question per message | batches the remaining questions into one or two, drafts the brief with `[ASSUMPTION]` tags |
| Between rounds | pauses after every round and puts that round's Hotspots to you | no pause; Hotspots are collected |
| Reviewers | check the finished artifacts | check the draft; their domain questions join the final acceptance |
| You are asked | continuously | once, at a single final acceptance |
| Use it when | the domain is unclear to you, many stakeholders | you know the domain and want to review once |

The mode stands in the brief and can be chosen at the start.

### Answer the interview

Expect questions like this one. Each carries what depends on it, and genuine forks come with two to four options, the best-evidenced first:

```text
Claude: Section 3 of the idea says a cancelled order is refunded, section 5 says the
        invoice is voided. Which applies? This decides whether Billing needs a
        Command for refunds.
        (a) refund  (b) void the invoice  (c) the idea does not decide yet
```

Answer with the option, or in your own words. "I don't know" is a valid answer: the point becomes a Hotspot instead of an assumption. After about fifteen questions the skill asks whether to write the brief with the current state.

### Approve the brief

`workshop-brief.md` is written once you approve it. It holds the scope ("from *Order placed* to *Payment received*", written as past-tense Events), what is out of scope, constraints, the team (`DE-<role>`, each with goals, activities and its own terms), external systems with bought-in ones marked, preliminary Hotspots, candidates for language conflicts, the working mode and the number of rounds (at least six). Read it carefully: it is the frame every later round works in. An existing brief counts as approved (except a headless one marked `Status: unapproved (headless)`), so a run continues from it in a new session.

## 3. The rounds

A team of agents then works the wall. Each role is spawned with its own perspective only, because the boundaries between contexts emerge from that narrowing: the `DE-<role>` agents speak for one actor each, the `DDD-Modeler` derives contexts and language, the `Challenger` attacks gaps and unevidenced assumptions.

| Round | What happens | Who |
|---|---|---|
| 1 | Chaotic exploration: every Domain Expert lists its Events, unordered, none seeing another's file | all `DE-*` in parallel |
| 2 | Timeline: order the Events between start and end, merge synonyms, mark gaps and term conflicts | facilitator, Challenger |
| 3 | Hotspots and Pivotal Events | Challenger, DDD-Modeler |
| 4 | Commands, Actors, Policies, External Systems, Read Models, and each actor's goals; every Command notes the goal it serves | Domain Experts |
| 5 | Strategic structure: Events grouped into Bounded Contexts, subdomains classified Core, Supporting or Generic, the Context Map drafted; every context gets its most sensitive data and protection need, every edge a trust-boundary note | DDD-Modeler, Challenger |
| 6 | Glossary per context | DDD-Modeler |

Under DDD-lite a role may be skipped when a round has nothing for it (for example the Modeler in a round that adds nothing for one Actor); the Challenger is never skipped in rounds 3 and 5. Every skip is logged with its reason.

You can read along: `board.md` is the wall and its first line is the status (`Status: round 3 | …`, `checkpoint`, `review`, `done`), `rounds/round-NN/<role>.md` is each participant's contribution and `iterations-log.md` records what each round added. The skill merges from the round files, never from chat replies.

## 4. Hotspots: the questions that are yours

After every merge the facilitator sorts each new Hotspot before anyone asks you. Only the first kind comes to you:

| Kind | Example | What happens |
|---|---|---|
| **Domain** | scope, a context boundary, a term, an invariant, a protection need | stays a Hotspot and goes through the checkpoint to you |
| **Technical** | a format, a code, a signal, platform behaviour, how something is implemented | becomes a note under `Open for spec` for the ticket and the architecture; nobody is asked |
| **Answerable** | the idea, the brief, the memlog or the environment already says | answered by the facilitator, with the source named, logged as decided |

A Hotspot you are asked ends in one of three states, recorded with decision and date:

- **decided**: the answer is worked into the timeline, the context cut and the glossary;
- **moot**: one sentence why it no longer touches the Big Picture;
- **deferred**: only on your explicit word, with the assumption work continues under, an owner and the step where it returns (the Design Level of a named context, or the architecture). Without all three it stays open.

Each question explains itself: what it is about, who raised it in which round and what follows from each answer. Stickies are named by their label, the ID only in brackets. Answer the question asked; if you cannot, say so and it stays open. A Hotspot that is still open at the end (as in an unattended run) is written into `event-storming.yaml` with `status: open`, the assumption work continues under and the elements it `blocks`.

The shop's open question reads in the YAML like this once you deferred it:

```yaml
hotspots:
  - {id: H01, question: "Does a cancelled order still produce an invoice?", status: deferred,
     deferred: {assumption: A cancelled order voids its invoice, owner: Product owner,
                target_step: Design-Level of Billing, target_context: BC02}}
```

## 5. Review and final acceptance

The first line of `board.md` is the status, and the order of its values differs by path:

| Path | Statuses in order |
|---|---|
| Coaching | `round N` (each round's Hotspots asked) → `checkpoint` (you settle every remaining domain Hotspot) → `review` (artifacts written, reviewer gate) → `done`; if the gate finds an open domain question the status goes back to `checkpoint` |
| Fast | `round N` → `review` (the draft artifacts are written and the reviewer gate runs on the draft) → `checkpoint` (the single final acceptance: all open questions at once) → `done` |
| Headless | as Fast, and stops at `checkpoint` with `Status: checkpoint \| waiting for the user` |

![States of a Big Picture run](../diagrams/big-picture-states.svg)

The reviewer gate is fresh-context agents that see none of the conversation. Three lenses run by default:

| Lens | Checks |
|---|---|
| Boundaries | each context's boundary rests on a change of language or responsibility named on the board; contexts to split or merge; edges with the wrong direction or pattern |
| Traceability | every context, term, edge and protection need has a source in the idea, brief, memlog or a round file; hypotheses presented as decisions are flagged |
| Consumer | reads the three files as the Design Level and a PRD would and flags what they could not act on |

Reviewers write their full reviews to `reviews/big-picture-review-<lens>.md` and return only their verdict and the top findings. The gate applies fixes that only restore what the sources already say (a wrong source citation, an `[ASSUMPTION]` marker the memlog already records); anything that adds a statement or changes a name, boundary, classification, protection need, goal or pattern becomes a Hotspot.

In the Fast path you then get the open domain Hotspots in two groups. Those that block a context to design next, a context boundary, the Core classification or a protection need are asked one by one, grouped by effect on scope, context boundaries and language. The rest come as one list with the assumption each one stands on: you accept the assumptions, answer single ones or defer them. Finally one question: *accept the draft?* In the Coaching path you have settled the Hotspots round by round and accept once.

If an answer renames something or introduces a term, the skill carries it into the brief and the board so no file contradicts another, and runs the reviewer gate once more on the changed names. If an answer names a sticky that does not fit (an Event that is not the one meant), the Hotspot stays open with a follow-up question instead of being worked in by guessing.

## 6. The artifacts

The facilitator writes the YAML (one file per kind), then:

```bash
uv run _bmad/ycore-ddd/scripts/validate.py --folder docs/ddd
uv run _bmad/ycore-ddd/scripts/render.py markdown docs/ddd
bash _bmad/ycore-ddd/scripts/mermaid-render.sh docs/ddd/diagrams
```

`validate.py` must report `"ok": true` before the status becomes `review`; `render.py` writes the Markdown views and the diagram sources; `mermaid-render.sh` turns the sources into SVG. After acceptance the board says `Status: done`, and `validate.py` also fails if a Hotspot is still `open` at that point.

You review the generated Markdown, not the YAML: `context-map.md`, `ubiquitous-language.md`, `event-storming.md`. The pictures are on [the example page](03-running-example.md#step-1-the-big-picture-produces-three-files).

When it is done, the skill offers `ycore-ddd-design-level` for the Core contexts named in `event-storming.yaml` (`deepen_next`), and Sofia and John as the next BMad steps. If you want Sally to work from the model, bind her once ([page 2](02-install.md#optional-bindings)).

## Other intents

| Say | Effect |
|---|---|
| "Update the big picture: …" | one revision round on the part you name (`Status: revision <N> \| <part>`), then checkpoint and review again |
| "Validate the big picture" | the reviewers critique the existing artifacts and write `reviews/big-picture-validation-<date>.md`; nothing is changed |
| "Bind the UX to the domain model" | the one-time binding for Sally, no run |

An update is also what answers a gap that a design found in the Big Picture (see [page 7](07-maintain-and-troubleshoot.md#when-the-model-has-to-change)).

### Headless

For unattended use (a script, a loop), start with a `headless: true` flag or a first message that pre-supplies everything. The run asks nothing and invents nothing: it infers stakes from the idea (hobby for an example or exercise, internal otherwise), tags every inference `[ASSUMPTION]` and carries it as a Hotspot, runs the rounds and the reviewer gate, and stops at the checkpoint with the board at `Status: checkpoint | waiting for the user` and the brief marked `Status: unapproved (headless)`. It ends with a JSON object listing the open questions. A headless run is `partial` by definition: the final acceptance needs you.

### Consumer check (optional)

For a launch or several builders, each BMad persona that will work from the model can do a dry run of its own job as a reviewer and report what the model withholds. The four lenses (Sofia, John, Winston, Sally) are added per project, once, through `bmad-customize`, to `workflow.finalize_reviewers`; the skill offers it when the status is `done`, naming the cost (one more reviewer subagent per lens at each gate).

## Editing the YAML by hand

You may; the validator is your safety net. Rules the skill itself follows:

- block style, and quotes around every text that contains a comma, a colon or a quote (an unquoted comma inside `{rule: …}` breaks the mapping, and the error then only says that a property was unexpected);
- keys, IDs and enum values stay English; free-text fields follow the language of the artifacts;
- context IDs and names are identical in all files;
- texts must not contain `|`, because they end up in Markdown tables;
- never edit the generated `.md` or `.mmd` files; change the YAML and run `render.py markdown` again. `render.py markdown <folder> --check` reports drift.

## Tips

- **Pick the stakes honestly.** A hobby run with DDD-lite takes a fraction of a launch run; the depth follows the answer.
- **Let the Hotspots stay Hotspots.** An honest open question is cheap now and costs many times as much in the Design Level or in the architecture.
- **Read the brief.** It is the one place where your correction costs a sentence instead of a round.
- **One Bounded Context is a valid result** for a small idea; the Challenger checks every boundary for its reason, not for its existence.
