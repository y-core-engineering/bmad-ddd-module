# 4. How to run a Big Picture

The Big Picture starts with an idea and ends with three YAML files:

- `context-map.yaml`: the Bounded Contexts and their relations
- `glossary.yaml`: the Ubiquitous Language for each context
- `event-storming.yaml`: the flow of Events with Actors, Commands, Policies, goals and Hotspots.

This page follows one run from the idea to the accepted model. It uses the shop from [the running example](03-running-example.md).

## In short

```text
Run a big picture event storming for docs/idea.md
```

Give this request to your agent in a project that contains the module ([page 2](02-install.md)). Answer some questions and give your approval for the brief. In the Coaching path, you then answer the Hotspots after each round. In the Fast path, you answer them one time at the end. The result goes into the domain model folder (`docs/ddd` by default):

```text
context-map.yaml  glossary.yaml  event-storming.yaml      the model (source)
context-map.md  ubiquitous-language.md  event-storming.md  generated, for reading
diagrams/*.svg                                              generated pictures
workshop-brief.md  board.md  rounds/  reviews/  *.memlog.md  the run's state and reviews
```

A larger domain makes the run longer and uses more tokens. Each round runs one subagent for each role that has work in it. Each reviewer lens (three by default) reads the full model and uses approximately 100,000 tokens. A hobby run with DDD-lite uses only a small part of the tokens of a launch run.

## 1. Write the idea down

The skill accepts all types of text: a product brief, a PRFAQ, a draft of a PRD or a page of notes. If you do not name a file, the skill looks for files with the names `*brief*`, `*prfaq*`, `*prd*`, `*idea*` and `*vision*`. Then it asks you if the file is correct.

The skill uses these parts of an idea:

| Part | Why it is important | Shop |
|---|---|---|
| The subject and the problem | mission of the workshop | "A small web shop" |
| The users, with their goals | selection of the Domain Expert roles | customers, the accountant |
| The flow, from start to end | frame for round 1 and the timeline | place order, invoice, pay, cancel |
| The result, with constraints and laws | constraints, protection needs | personal data, card data, ten years |
| The points that are *not* part of it | limits the scope | delivery, discounts, stock |
| External systems | candidates for ACL and Generic | the payment provider |

During the preparation, the skill asks about missing parts, one question at a time. It does not ask about points that are in the idea. For an example with the correct quantity of data, refer to [`idea.md`](../domain-model-format/example/idea.md).

## 2. Start the run

```text
Run a big picture event storming for docs/idea.md
```

The preparation starts with one question, because the answer sets the depth of the full run:

```text
Claude: What is at stake: a hobby or experiment, an internal tool, or a product launch?
You:    A product launch.
```

| Stakes | Effect |
|---|---|
| hobby or experiment | DDD-lite by default, with two or three Domain Experts. The questions are primarily about the scope, the team, the special value of the product and its data. |
| internal tool | The skill also asks about external systems and terms. |
| product launch | The full set of questions: business model, laws and constraints, with three to five Domain Experts. |

The skill then reads the data in the project and on the computer (the README, code, configuration, the operating system). It does not ask you for these data. It shows a maximum of fifteen lines:

- Its understanding of the idea in five bullets
- The number of open points for each priority
- The first subject.

### Choose the working mode

| | Coaching path (default) | Fast path |
|---|---|---|
| Preparation | an interview with one question in each message | one or two questions that combine the remaining important points, then a draft of the brief with `[ASSUMPTION]` tags |
| Between rounds | stops after each round and asks you about the Hotspots of that round | no stop, the skill collects the Hotspots |
| Reviewers | examine the completed artifacts | examine the draft, and their domain questions go into the final acceptance |
| The skill asks you | continuously | one time, in one final acceptance |
| Use it when | the domain is not clear to you, or there are many stakeholders | you know the domain and want to do one review |

You select the mode at the start, and the brief records it.

### Answer the interview

The example shows a typical question. Each question tells you what its answer changes. If two parts of the sources contradict each other, the question has two to four options. The option that agrees best with the sources is first:

```text
Claude: Section 3 of the idea says a cancelled order is refunded, section 5 says the
        invoice is voided. Which applies? This decides whether Billing needs a
        Command for refunds.
        (a) refund  (b) void the invoice  (c) the idea does not decide yet
```

Answer with the option or in your own words. "I don't know" is a permitted answer, and the point then becomes a Hotspot. After approximately fifteen questions, the skill asks if it can write the brief with the available data.

### Approve the brief

The skill shows you the brief before it writes the file. Read the brief carefully, because it is the frame for all subsequent rounds. After your approval, the skill writes `workshop-brief.md`. The brief contains these data:

- The scope ("from *Order placed* to *Payment received*"), as Events in the past tense
- The points that are out of scope
- The constraints
- The team (`DE-<role>`), with the goals, tasks and terms of each role
- The external systems, with a mark for systems that you buy
- The first Hotspots
- The terms that possibly have more than one meaning
- The working mode
- The maximum number of rounds for the Big Picture, which is six or more. The Design Level has a different number in its catalog.

If there is a brief at the start of a run, the skill accepts it as approved. Thus a run can continue from it in a new session. This is not applicable to a headless brief with the mark `Status: unapproved (headless)`.

## 3. The rounds

A team of agents then does the work on the wall. Each role starts with only its own view, because the different views show the boundaries between the contexts:

- Each `DE-<role>` agent speaks for one Actor.
- The `DDD-Modeler` finds the contexts and the language.
- The `Challenger` looks for gaps and for assumptions without a source.

| Round | What happens | Who |
|---|---|---|
| 1 | Chaotic exploration: each Domain Expert makes a list of its Events, without a sequence. No Domain Expert sees the file of a different one. | all `DE-*` in parallel |
| 2 | Timeline: put the Events between start and end into sequence, merge synonyms, and mark gaps and terms with more than one meaning. | facilitator, Challenger |
| 3 | Hotspots and Pivotal Events | Challenger, DDD-Modeler |
| 4 | Commands, Actors, Policies, External Systems, Read Models and the goals of each Actor. Each Command of an Actor refers to its goal. | Domain Experts |
| 5 | Strategic structure: group the Events into Bounded Contexts. Give each subdomain the class Core, Supporting or Generic. Make a draft of the Context Map. Each context gets its most sensitive data and its protection need. Each edge gets a trust-boundary note. | DDD-Modeler, Challenger |
| 6 | Glossary for each context | DDD-Modeler |

With DDD-lite, the facilitator can skip a role if a round has no work for it. An example is a second Domain Expert when the idea names only one Actor. The facilitator does not skip the Challenger in rounds 3 and 5. It records each skipped role and the cause.

You can read the files during the run:

- `board.md` is the wall. Its first line is the status (`Status: round 3 | …`, `checkpoint`, `review`, `done`).
- `rounds/round-NN/<role>.md` is the contribution of each participant.
- `iterations-log.md` records the results of each round.

The skill merges data only from the round files.

## 4. Hotspots: the questions that are yours

After each merge, the facilitator puts each new Hotspot into one of three groups. You get only the questions of the first group:

| Type | Example | What happens |
|---|---|---|
| **Domain** | scope, a context boundary, a term, an invariant, a protection need | It stays a Hotspot. In the Coaching path, you get it after the round. In the Fast path, you get it at the final acceptance. |
| **Technical** | a format, a code, a signal, the properties of a platform, a question about the implementation | It becomes a note in `Open for spec` for the ticket and the architecture. The skill does not ask you. |
| **Answerable** | the idea, the brief, the memlog or the environment contains the answer | The facilitator answers it, names the source and records it as decided. |

A Hotspot that the skill asks you about gets one of three statuses, with the decision and the date:

- `decided`: The skill puts the answer into the timeline, the contexts and the glossary.
- `moot`: One sentence tells you why the Hotspot has no more effect on the Big Picture.
- `deferred`: This status is possible only if you tell the skill to defer the Hotspot. It must have the assumption for the subsequent work, an owner and the step in which the question comes back. This step is the Design Level of a named context or the architecture. If one of the three is missing, the Hotspot stays open.

Each question tells you its subject, the role and the round that it comes from, and the effect of each answer. It shows the label of each sticky, with the ID in brackets. Answer only the question that the skill asks. If you cannot answer it, tell the skill, and the Hotspot stays open.

A Hotspot can be open at the end, for example in a headless run. Then the skill writes it into `event-storming.yaml` with `status: open`, the assumption for the subsequent work and the elements that it `blocks`.

If you defer the open question of the shop, the YAML contains this entry:

```yaml
hotspots:
  - {id: H01, question: "Does a cancelled order still produce an invoice?", status: deferred,
     deferred: {assumption: A cancelled order voids its invoice, owner: Product owner,
                target_step: Design-Level of Billing, target_context: BC02}}
```

## 5. Review and final acceptance

The first line of `board.md` is the status. The sequence of its values is different for each path:

| Path | Statuses in sequence |
|---|---|
| Coaching | `round N` (the skill asks the Hotspots of each round) → `checkpoint` (you make the decision on each remaining domain Hotspot) → `review` (artifacts and reviewer gate) → `done`. If the gate finds an open domain question, the status goes back to `checkpoint`. |
| Fast | `round N` → `review` (the skill writes the draft artifacts, and the reviewer gate examines the draft) → `checkpoint` (one final acceptance with all open questions) → `done` |
| Headless | the same as Fast, but the run stops at `checkpoint` with `Status: checkpoint \| waiting for the user` |

![States of a Big Picture run](../diagrams/big-picture-states.svg)

The reviewers of the gate are agents with a fresh context. They do not see the conversation. Three lenses run by default:

| Lens | Checks |
|---|---|
| Boundaries | Each context boundary must come from a change of language or responsibility that the board names. The lens also finds contexts that you must divide or merge, and edges with an incorrect direction or pattern. |
| Traceability | Each context, term, edge and protection need must have a source in the idea, the brief, the memlog or a round file. The lens marks each assumption that looks like a decision. |
| Consumer | The lens reads the three files as the Design Level and a PRD do. It marks the points that these readers cannot use. |

The reviewers write their full reviews to `reviews/big-picture-review-<lens>.md`. They give the facilitator only their result and the most important findings.

The gate makes only corrections that agree with the sources. Examples are an incorrect source or a missing `[ASSUMPTION]` mark that is in the memlog. These changes become a Hotspot:

- A new statement
- A change of a name, a boundary, a subdomain class, a protection need, a goal or a pattern.

In the Fast path, you then get the open domain Hotspots in two groups:

- **Hotspots with a large effect:** They block the next context, or they change a context boundary, the Core class or a protection need. The skill asks them one by one. It groups them by their effect on the scope, the context boundaries and the language.
- **All other Hotspots:** The skill shows one list, with the assumption for each Hotspot. You can accept the assumptions, answer some of the Hotspots or defer them.

At the end of the Fast path, there is one question: *accept the draft?* In the Coaching path, you made the decisions round by round. There, the reviewer gate sets the status to `done` when no finding is open for you.

If an answer changes a name or adds a term, the skill also changes the brief and the board. Thus the brief and the board agree with the new name or term. Then the reviewer gate runs one more time for the changed names. If an answer names an incorrect sticky, for example a different Event, the Hotspot stays open. The skill then asks one more question.

## 6. The artifacts

The facilitator writes the YAML, with one file for each type. Then it runs these commands:

```bash
uv run _bmad/ycore-ddd/scripts/validate.py --folder docs/ddd
uv run _bmad/ycore-ddd/scripts/render.py markdown docs/ddd
bash _bmad/ycore-ddd/scripts/mermaid-render.sh docs/ddd/diagrams
```

- `validate.py` must report `"ok": true` before the status becomes `review`.
- `render.py` writes the Markdown views and the diagram sources.
- `mermaid-render.sh` makes SVG images from the sources.

When the run is done, the board says `Status: done`. If a Hotspot is `open` at that time, `validate.py` reports an error.

Read the generated Markdown: `context-map.md`, `ubiquitous-language.md` and `event-storming.md`. The pictures are on [the example page](03-running-example.md#step-1-the-big-picture-produces-three-files).

When the Big Picture is done, the skill first starts `ycore-ddd-model-review` in a fresh context. The review looks for these problems:

- A decision that is in the log but not in the model
- A name that does not agree with its element
- A domain question that the facilitator answered without you.

Make a decision on each high and medium finding that is yours. Then the skill offers `ycore-ddd-design-level` for the Core contexts that `event-storming.yaml` names (`deepen_next`). It also offers Sofia and John as the next BMad steps.

If you want John and Sally to use the model, bind them one time ([page 2](02-install.md#optional-bindings)). Without the binding, the PRD of John starts with a brain dump. It asks again about points that you answered in the storming. Before the first ticket, bind Sofia also. Without that binding, the decisions of the designs do not get to the build.

## Other intents

| Say | Effect |
|---|---|
| "Update the big picture: …" | one revision round for the part that you name (`Status: revision <N> \| <part>`), then checkpoint and review again |
| "Validate the big picture" | the reviewers examine the artifacts and write `reviews/big-picture-validation-<date>.md`, but they change nothing |
| "Bind the UX to the domain model" | the binding for Sally, which you do one time, without a run |
| "Bind the PM to the domain model" | the binding for John, which you do one time, without a run |
| "Bind the PO to the domain model" | the binding for Sofia, which you do one time, without a run |

Use an update also when a design finds a gap in the Big Picture. Refer to [page 7](07-maintain-and-troubleshoot.md#when-the-model-has-to-change).

### Headless

A headless run operates without a person, for example in a script or a loop. To start it, use the flag `headless: true`. As an alternative, give all input in the first message and ask only for the file paths. The run asks no questions and does these steps:

1. It uses the stakes that the idea gives. If the idea gives none, it uses hobby for an example or an exercise, and internal for all others.
2. It marks each inference with `[ASSUMPTION]` and records it as a Hotspot.
3. It runs the rounds and the reviewer gate.
4. It stops at the checkpoint. The board then has `Status: checkpoint | waiting for the user`, and the brief has `Status: unapproved (headless)`.
5. It writes a JSON object with the open questions.

A headless run that makes or updates a model ends as `partial`, because only you can do the final acceptance.

### Consumer check (optional)

Use this check for a product launch or for a team of more than one person. Each BMad persona that uses the model tries its usual work as a reviewer. Then it reports the data that are missing in the model.

There are four lenses: Sofia, John, Winston and Sally. Add them one time for each project through `bmad-customize`, to `workflow.finalize_reviewers`. When the status is `done`, the skill offers this step for a product launch or when you ask, and tells you the cost. Each lens adds one reviewer subagent at each gate.

## Editing the YAML by hand

Run `validate.py` after each manual change. Obey the same rules as the skill:

- Use block style.
- Put quotation marks around each text that contains a comma, a colon or a quotation mark. A comma without quotation marks in `{rule: …}` breaks the mapping. The error then tells you only that a property was unexpected.
- Keep keys, IDs and enum values in English. Write the free-text fields in the language of the artifacts.
- Use the same context IDs and names in all files.
- Do not use `|` in texts, because the texts go into Markdown tables.
- Do not edit the generated `.md` or `.mmd` files. Change the YAML and run `render.py markdown` again. `render.py markdown <folder> --check` reports a difference.

## Tips

- If you cannot answer a question, leave it as a Hotspot. If you give an answer without sufficient data, the answer becomes an assumption, and the Design Level and the architecture build on it.
- One Bounded Context is a correct result for a small idea. The Challenger asks why each boundary is necessary.
