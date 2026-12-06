# 6. How to build and check

With a Big Picture and the designs in place, BMad builds the product, and the model check tells you afterwards whether the code still reflects the model. ycore-ddd changes nothing about how the BMad skills work, except through the two optional bindings of [page 2](02-install.md#optional-bindings); it gives them better input and, at the end, a conformance check.

> **Maturity.** The scripts of the model check (`scope.py`, `check_report.py`) have unit tests. The check as a whole, with its fresh-context checker, has not yet been run on a real codebase with this version; the five checks and the decision flow below are the intended behaviour as the skill specifies it. The worked loop at the end is illustrative.

## 1. From the model to a build

Which BMad skill takes what, and when to use it:

| Step | Skill | What it takes from the model | Use it when |
|---|---|---|---|
| Requirements | John, `bmad-agent-pm` | the glossary for its terms, the Context Map and the event flow for scope | the requirements need real detail: many stakeholders, compliance, integrations, a launch |
| Experience | Sally, `bmad-agent-ux-designer` | the glossary for labels, the contexts for information architecture | the product has a user interface worth designing; bind her once ([page 2](02-install.md#optional-bindings)) |
| Architecture | Winston, `bmad-agent-architect` | the Context Map for the major boundaries; the `open_for_spec` points for hand-overs and trust-boundary mechanisms | several people, agents or sessions build parts that must fit |
| Tickets | Sofia, `bmad-agent-po` | everything: idea, PRD, glossary, Context Map, event storming, designs and `open_for_spec` | always on the way to a larger build: she writes the initiative or epic ticket and slices it into stories |
| Build | `bmad-build` | the designs, named in the request or the ticket | one bounded story goes straight here |

Ask Sofia with the files named as her sources:

```text
Write the initiative from docs/idea.md, with docs/ddd/event-storming.md,
docs/ddd/context-map.md, docs/ddd/ubiquitous-language.md and the designs under
docs/ddd/*/design.md as sources, and slice it into stories.
```

(The Markdown is the readable form of the YAML; the YAML is the source and is what a skill reads when it has to be exact.)

A hand-over between contexts, such as the Policy in Billing that reacts to Ordering's Event, is listed under `open_for_spec` with the Policy's ID. For Winston, those entries are the input of the architecture decisions: sync or async, delivery guarantee, idempotency, contract versioning, and the mechanism behind every trust boundary. They are his tasks, not gaps in the model.

For one bounded story:

```text
Build the cancel-order story with bmad-build. The domain model is in docs/ddd:
follow docs/ddd/bc01-ordering/design.yaml.
```

## 2. Prepare the model check

The check needs to know which file belongs to which context. It reads a table with a `Context` and a `Path` (or `Module`) column:

```markdown
| Context | Path |
|---|---|
| BC01 Ordering | src/ordering/ |
| BC02 Billing | src/billing/ |
```

`{domain_model_folder}/code-map.md` is the first place it looks, then such a table in the architecture document under the output folder. With neither, the skill offers once to write `code-map.md` with you: it proposes one row per context from the project's folders and writes it on your approval. If you decline, the checker assigns files by judgment and the report says so.

Keep the code map when you move code; it is the one place that must stay in step with the layout. If Winston's architecture document has such a table, nothing more is needed.

## 3. Run the check

```text
Check epic 3 against the domain model
```

| Request | Scope |
|---|---|
| `epic <name>` | the files changed according to the build plans in the `tickets/` folder of the epic |
| `plan <file>` | one build plan |
| `range <base>..<head>` | the commits in the range; with no mode named, the skill proposes the range from the merge base with the default branch to `HEAD` and waits for your yes |
| `codebase` | the whole code, optionally narrowed to named contexts |

The skill computes the scope with `scope.py` and saves it as `.scope-<slug>.json` beside the report. If the range end is derived, it asks whether `HEAD` is really the end of the work.

**The check runs in a fresh context.** Whoever built the code read the model while planning and reads the code through the plan; a check in that context inherits the blind spot it exists to catch. So the skill hands it to a subagent that has seen nothing of the build, with only the instruction, the scope, the contexts and the paths. Without a subagent tool, it says that a fresh session is the independent route and gives you the request for it; if you run it in the same session anyway, the report is marked "not independent of the builder".

### The five checks

| # | Check | Looks for |
|---|---|---|
| 1 | Terms | names in the code (types, modules, tables, endpoints, event names, UI labels) held against the glossary: a synonym, a shifted meaning, an unknown domain term |
| 2 | Context boundaries | access across contexts that bypasses the edge's pattern; a context writing into another's model without an edge |
| 3 | Invariants | the enforcement point (at the Aggregate or where the architecture says, not only in the UI), every writing path to the same state, a test that tries to break the invariant, the permission check against the Command's `may` |
| 4 | Model coupling | shared domain types, two contexts on one table, a `common` module holding domain terms, an event that exposes the sender's internal model |
| 5 | Reverse direction | domain logic in the code that no `design.yaml` contains; in `codebase` mode also model elements with no counterpart in the code where the ticket tree says they should exist |

Before it reports, the checker looks for what cancels each finding: a mapping table, a decision record, enforcement in the layer below, a note in the model, or a row in `accepted-deviations.md`. A report full of false alarms is not read twice.

## 4. Read the report

The report lands in `{review_folder}/domain-model-review-<slug>.md`. Findings are numbered `FM-<n>`, each names a place in the code and its counterpart in the model, and each has a severity:

| Severity | Examples |
|---|---|
| `high` | an invariant not enforced or bypassable on a writing path; a context writing into another's model without an edge |
| `medium` | an invariant enforced but without a test that tries to break it; an access past the edge's pattern; a shifted meaning; shared model outside an agreed kernel |
| `low` | a synonym; an unknown term with no effect on a rule; a model update missing for an accepted decision |

Findings from checks 2 and 4 are context-boundary findings. They are shown apart, because they decide whether the next epic can build on the current boundaries. A `may` that still holds a Hotspot ID is an open permission: the check lists it under "Not checked", never as sound.

The skill never fixes anything. Before showing the report it validates it with `check_report.py` (every finding has both locations, a severity and a boundary mark; every check is either run or listed as not checked) and sends gaps back to the checker once.

## 5. Decide

You go through every high and medium finding, high first, one question each. Each question stands alone: what it is about in plain words, its place in the code, its counterpart in the model. For each you choose:

| Decision | Follow-up |
|---|---|
| **Fix in code** | a change for `bmad-build`, or a replan with Sofia when it reaches across several tickets |
| **Update the model** | the code learned something the model lacks or has wrong: an update with `ycore-ddd-design-level` for the context, or with `ycore-ddd-big-picture` when a context-boundary finding questions the cut ([page 7](07-maintain-and-troubleshoot.md#when-the-model-has-to-change)) |
| **Accept the deviation** | with your reason, appended as the next `DEV-##` row to `accepted-deviations.md`, so later checks do not report it again |

`accepted-deviations.md` has the columns `ID | Finding | Report | Deviation | Reason | Date`. Low findings are decided together or left open. The decisions go into a `## Decisions` table (`Finding | Decision | Follow-up`) in the report, whose frontmatter then says `status: final`.

## 6. Tie it to the retrospective

Bind it once ([page 2](02-install.md#optional-bindings)). Afterwards every `bmad-retrospective` reads the report for its epic, runs the check headless when the report is missing, and does not accept an epic with an undecided high finding. That is how the model check becomes part of the definition of done rather than something somebody remembers.

## A worked loop on the shop

Illustrative: you built the cancel-order story without the model.

1. The check reports `FM-1` (medium, check 5): "The cancel command accepts a refund reason; no design contains it." Place in the code: `src/ordering/cancel.py`; counterpart in the model: `BC01-C02` has no such input.
2. You decide: **update the model**. The refund reason is real domain knowledge nobody had decided.
3. The skill offers `ycore-ddd-design-level` for Ordering. A revision round adds the input to `BC01-C02`, perhaps an invariant, and the question whether a cancelled order still produces an invoice (Hotspot `H01` in the Big Picture, `BC02-H01` in Billing's design) is decided at last.
4. The next check no longer reports it.

The same finding could instead have been **fixed in code** (remove the input) or **accepted** with a reason. The check does not choose; you do.
