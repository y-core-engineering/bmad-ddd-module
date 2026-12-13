# 6. How to build and check

When you have a Big Picture and the designs, BMad builds the product. After the build, the model check tells you if the code agrees with the model. The BMad skills read the model as input. Only the four optional bindings of [page 2](02-install.md#optional-bindings) change how the BMad skills operate.

## 1. From the model to a build

| Step | Skill | What it gets from the model | Use it when |
|---|---|---|---|
| Requirements | John, `bmad-agent-pm` | The brief, the event flow, the invariants of the designs, the glossary and the Context Map. Bind John one time ([page 2](02-install.md#optional-bindings)). Then John shows you this content and does not ask for a brain dump. | The requirements must contain much data: many stakeholders, compliance, integrations or a launch. |
| Experience | Sally, `bmad-agent-ux-designer` | The glossary for labels and the contexts for the information architecture. | The product has a user interface that is important. Bind Sally one time ([page 2](02-install.md#optional-bindings)). |
| Architecture | Winston, `bmad-agent-architect` | The Context Map for the primary boundaries. The `open_for_spec` points for hand-overs and the mechanisms of trust boundaries. | More than one person, agent or session builds parts that must fit together. |
| Tickets | Sofia, `bmad-agent-po` | All of it: idea, PRD, glossary, Context Map, event storming, designs and `open_for_spec`. | Always for a larger build. Sofia writes the initiative ticket or the epic ticket and divides it into stories. Bind Sofia one time before the first ticket ([page 2](02-install.md#optional-bindings)). |
| Build | `bmad-build` | The designs that you name in the request or in the ticket. | One bounded story goes directly to this step. |

Without the binding, give your request to Sofia and name the files as sources:

```text
Write the initiative from docs/idea.md, with docs/ddd/event-storming.md,
docs/ddd/context-map.md, docs/ddd/ubiquitous-language.md and the designs under
docs/ddd/*/design.md as sources, and slice it into stories.
```

(The Markdown is easy to read. The YAML is the source, and a skill reads the YAML when it must be accurate.)

A hand-over between contexts is in the list `open_for_spec` with the ID of the Policy. An example is the Policy in Billing that reacts to the Event of Ordering. These entries are the input for the architecture decisions of Winston:

- Synchronous or asynchronous transport
- The delivery guarantee
- Idempotency
- The versions of the contract
- The mechanism for each trust boundary.

Before the build, compare the planning documents with the model:

```text
Check the PRD, the UX contract and the tickets against the domain model
```

In planning mode, `ycore-ddd-model-review` reads each document and examines these points:

- The IDs of the document are in the model.
- The document names the designs as sources.
- The document agrees with the Hotspot decisions and the designs, and does not call a decided point open.
- The document contains the invariants. The security invariants are always necessary.
- The tickets contain each Command and Event of the model, or the document defers it.
- If a metric uses an Event, the metric counts the condition that the Event records.

For a ticket tree, the scan of the review makes a list of the Commands, Events and security invariants that no ticket names. An element in this list is not always an error. There are three possible results:

| Result | What to do |
|---|---|
| A ticket contains the element, but not its ID. | Add the ID to the ticket. |
| You deferred the element. | Record the decision in the boundaries of the initiative. |
| The element is missing. | Add a requirement or a story. |

The scan also examines each story. It lists the security invariants that apply to a Command or an Event of the story, but that the story does not name. It is not sufficient that a different story contains the invariant, because the build reads only one story at a time.

The scan also finds lines that call a decided Hotspot open. It finds only lines that contain the ID of the Hotspot, with English or German words such as "open" or "pending". The reviewer looks for the other lines.

If there are earlier reports, the review examines their findings last. The report has the table `Earlier findings` with one row for each of them: `fixed`, `partly`, `open` or `obsolete`. If a part of an old finding stays, the new report contains it as a finding with a new number. Findings that you accepted are not in the table.

After the binding, John, Sally and Sofia start this review themselves after each document.

For one bounded story:

```text
Build the cancel-order story with bmad-build. The domain model is in docs/ddd:
follow docs/ddd/bc01-ordering/design.yaml.
```

## 2. Prepare the model check

For the check, it is necessary to know which file is part of which context. The check reads a table with a `Context` column and a `Path` (or `Module`) column:

```markdown
| Context | Path |
|---|---|
| BC01 Ordering | src/ordering/ |
| BC02 Billing | src/billing/ |
```

The check first looks for the table in `{domain_model_folder}/code-map.md`. Then it looks in the architecture document in the output folder. If there is no table, the skill offers one time to write `code-map.md` with you.

The skill recommends one row for each context from the folders of the project. After your approval, it writes the file. If you do not want the file, the checker selects the context of each file without a table. The report then tells you this.

When you move code, update the code map. It is the only file that must agree with the layout of the code. If the architecture document of Winston has such a table, no other file is necessary.

## 3. Run the check

```text
Check epic 3 against the domain model
```

| Request | Scope |
|---|---|
| `epic <name>` | all files that changed from the first baseline of the build plans in the epic folder to `HEAD` |
| `plan <file>` | all files that changed from the baseline of one build plan to `HEAD` |
| `range <base>..<head>` | The commits in the range. If you do not name a mode, the skill recommends the range from the merge base with the default branch to `HEAD`. Then it waits for your approval. |
| `codebase` | the full code, or only the contexts that you name |

The skill calculates the scope with `scope.py` and writes it to `.scope-<slug>.json` adjacent to the report. If `scope.py` calculated the end of the range, the skill asks you if `HEAD` is the end of the work.

The check runs in a fresh context. The agent that built the code read the model during the planning. It reads the code through its plan and does not see some errors. Thus the skill gives the check to a subagent that did not see the build. The subagent gets only the instruction, the scope, the contexts and the paths.

If there is no subagent tool, the skill recommends a new session and gives you the request for it. If you run the check in the same session, the report gets the mark "not independent of the builder".

### The five checks

| # | Check | Looks for |
|---|---|---|
| 1 | Terms | The check compares the names in the code (types, modules, tables, endpoints, event names, UI labels) with the glossary. It finds synonyms, different meanings and unknown domain terms. |
| 2 | Context boundaries | Access between contexts that has no edge, does not obey the pattern of the edge or goes in the incorrect direction. |
| 3 | Invariants | The location that enforces the invariant: at the Aggregate or as the architecture specifies, and not only in the UI. Each path that writes the same state. A test that tries to break the invariant. The permission check, compared with `may` of the Command. |
| 4 | Model coupling | Shared domain types. Two contexts on one table. A `common` module with domain terms. An event that shows the internal model of the sender. |
| 5 | Reverse direction | Domain logic in the code that is not in a `design.yaml`. In `codebase` mode, also model elements that must be in the code, as the ticket tree specifies, but are not there. |

Before the checker reports a finding, it looks for data that cancel the finding:

- A mapping table
- A decision record
- Code in the layer below that enforces the rule
- A note in the model
- A row in `accepted-deviations.md`.

## 4. Read the report

The report is `{review_folder}/domain-model-review-<slug>.md`. The findings have the numbers `FM-<n>`. Each finding gives a location in the code, the related element in the model and a severity:

| Severity | Examples |
|---|---|
| `high` | The code does not enforce an invariant, or one path that writes the state does not obey it. A context writes into the model of a different context without an edge. |
| `medium` | The code enforces an invariant, but no test tries to break it. An access does not obey the pattern of the edge. A term has a different meaning. Contexts share a model that is not in the agreed kernel. |
| `low` | A synonym. An unknown term with no effect on a rule. A missing model update for an accepted decision. |

Findings from checks 2 and 4 are context-boundary findings. The report shows them in their own section, because they show if the next epic can use the current boundaries. If `may` contains a Hotspot ID, the permission is open. The check shows it in "Not checked".

The skill does not repair the code. Before it shows the report, it validates the report with `check_report.py`. Each finding must have two locations, a severity and a boundary mark. For a model element without code, the code location is `-`. Each check must have a result or be in the list "Not checked". If there are gaps, the skill sends the report back to the checker one time.

## 5. Decide

The skill asks you one question for each high and medium finding, with the high findings first. Each question is complete. It gives the subject in clear words, the location in the code and the related element in the model. Select one of these decisions for each finding:

| Decision | Follow-up |
|---|---|
| **Fix in code** | A change with `bmad-build`. If the change has an effect on more than one ticket, make a new plan with Sofia. |
| **Update the model** | The code contains knowledge that is missing or incorrect in the model. Update the context with `ycore-ddd-design-level`. If a context-boundary finding is about the boundary itself, use `ycore-ddd-big-picture` ([page 7](07-maintain-and-troubleshoot.md#when-the-model-has-to-change)). |
| **Accept the deviation** | Tell the skill why you accept the deviation. The skill adds the deviation as the next `DEV-##` row to `accepted-deviations.md`. Subsequent checks do not report it again. |

`accepted-deviations.md` has the columns `ID | Finding | Report | Deviation | Reason | Date`. You can make one decision on all low findings, or you can keep them open. The skill writes the decisions into a table `## Decisions` (`Finding | Decision | Follow-up`) in the report. The frontmatter then has `status: final`.

## 6. Tie it to the retrospective

Bind the model check to the retrospective one time ([page 2](02-install.md#optional-bindings)). Then each `bmad-retrospective` reads the report for its epic. If the report is missing, the retrospective runs the check in headless mode. It does not accept an epic if a high finding has no decision or if the report does not have `status: final`.

## A worked loop on the shop

Example: you built the cancel-order story without the model.

1. The check reports `FM-1` (medium, check 5): "The cancel command accepts a refund reason; no design contains it." The location in the code is `src/ordering/cancel.py`. The related element in the model is `BC01-C02`, and the design does not contain a refund reason.
2. Your decision is **update the model**. The refund reason is domain knowledge, and there was no decision on it before.
3. The skill offers `ycore-ddd-design-level` for Ordering. A revision round adds the refund reason to the value objects of the Aggregate `BC01-AGG01`. If the reason changes a rule, the round also adds an invariant. In the same step, you answer the question about the invoice for a cancelled order. This question is Hotspot `H01` in the Big Picture and `BC02-H01` in the design of Billing.
4. The next check does not report the finding again.

For the same finding, two other decisions are possible. You can **fix it in code** (remove the input) or **accept** it and tell the skill why.
