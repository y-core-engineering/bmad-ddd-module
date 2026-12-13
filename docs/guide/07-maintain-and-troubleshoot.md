# 7. Maintain, automate, troubleshoot

This page has these subjects:

- How the domain model changes after the workshop
- How to find gaps and changed views in CI
- How to continue and customize runs
- What to do when there is an error.

## When the model has to change

| What occurred | What to do |
|---|---|
| The idea or the scope changed. | Use the update intent of `ycore-ddd-big-picture`: "Update the big picture: …". It does one revision round for the part that you name, and then checkpoint and review again. |
| A finding of the model check shows that the code contains knowledge that the model does not have. | Select "update model" in the decision of the check. Use `ycore-ddd-design-level` for the context. If a context-boundary finding is about the boundary itself, use `ycore-ddd-big-picture`. |
| You want to correct a finding of the model review. | Use the next step that the report names. For a model finding, this is an update with `ycore-ddd-big-picture` or a revision of the context with `ycore-ddd-design-level`. For a document finding, it is an update by the persona. |
| A design has new decisions, and there are tickets. | Run the model review in planning mode on the ticket tree. Then tell Sofia to change the tickets that it names. |
| A design shows that the Big Picture is incorrect or that data are missing. | The design records a `big_picture_gaps` entry. Refer to the subsequent section. |
| A term has a new or different meaning. | Update the glossary of the Big Picture. Each context that uses the term gets a revision round. |
| You want to divide or merge contexts. | Update the boundaries in the Big Picture. Then revise the catalog, and then the designs. `validate.py --status` shows new or changed contexts in `catalog_stale`. A context that is not in the Context Map is in `catalog_problems`. |
| A lean context becomes more important. | Change it to a full run. The catalog row becomes `full` with a sequence number. The run starts at round 1, with the lean design as input. |

### The loop from a design back to the Big Picture

A design that finds a gap in the Big Picture records it. The design is then not done:

```yaml
big_picture_gaps:
  - {id: BC02-U01, gap: "K-01 carries only placed orders; the void flow needs cancelled orders too",
     refs: [K-01, E02], status: open}
```

`validate.py --status` then shows the gap:

```json
"big_picture_revision_needed": [{"context": "bc02-billing", "gaps": ["BC02-U01"]}]
```

The Design-Level skill runs the update intent of the Big Picture with only these points. Then it sets each gap to `status: resolved` with a `resolution`. The design gets a revision round for the changed parts. Until then, `all_done` stays false.

![Feedback from a design to the Big Picture](../diagrams/design-feedback.svg)

### What is not automatic

After a change of the Big Picture, the scripts do not tell you which designs are out of date:

- If a design refers to an ID that is not in the model, `validate.py` reports an error.
- If only the meaning of an element changed, the scripts do not find the problem. A reviewer or you must find it.

If the change came from the `big_picture_gaps` of a design, the Design-Level skill also does more. It runs a revision round for each other design that refers to a changed ID. After each change of the Big Picture, run `validate.py --folder docs/ddd` and read the results.

The scripts also cannot find each decision that is missing in a design. `validate.py` finds a Command or a rule that still calls the Hotspot open. It also finds a decided Hotspot that names no element in `carried_by`. But it cannot find if an element contains only a part of the decision. The model review examines each decision.

### Renaming

An ID does not change when its name changes. For example, `E02` keeps its ID when "Order cancelled" becomes "Order voided". The skill writes the new name into `workshop-brief.md` and `board.md`. Thus the brief and the board agree with the new name.

Round files and earlier memlog entries keep their words. They show the history of the model, and the skills only add data to them. The reviewer gate runs one more time for the changed names before the status becomes `done`.

## Check the model in CI

Your project can run the model checks in CI. These are the exit codes:

- `validate.py`: 0 if there are no gaps, 1 if there are gaps, 2 if it cannot read the folder.
- `render.py markdown --check`: 1 if a generated file does not agree with the YAML.

```yaml
# .github/workflows/domain-model.yml
name: domain-model
on:
  pull_request:
    paths: ["docs/ddd/**"]
jobs:
  model:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with: { python-version: "3.12" }
      - run: python -m pip install "pyyaml>=6" "jsonschema>=4"
      - name: Validate the model
        run: python _bmad/ycore-ddd/scripts/validate.py --folder docs/ddd --root .
      - name: Generated views are current
        run: python _bmad/ycore-ddd/scripts/render.py markdown docs/ddd --check --no-images
```

With `--root .`, the files of all `{doc: …}` sources must also be there. The paths are relative to the root that you give. Thus, with `--root .`, write `docs/idea.md` and not `idea.md`.

The scripts must be available to the job. Commit `_bmad/ycore-ddd/scripts/`, or install them in the job as you did locally.

`--no-images` skips the check for the SVG files, because Chrome is necessary to make them. If you commit the images, remove this flag.

You can also use the same two commands in a pre-commit hook. The hook finds a manual change of a generated file before the commit.

## Headless runs

| You want | Do |
|---|---|
| a draft of the Big Picture without your input | Start with `headless: true`. The run ends as `partial` at the checkpoint and gives the open questions as JSON. The brief has the mark `Status: unapproved (headless)`. |
| a draft of the catalog or of one design | Do the same for the Design Level. Without an approved catalog, the run writes only `design-level-catalog.draft.yaml`. With an approved catalog, it makes a draft of one design. |
| a model review without your input | Start with `headless: true`. The skill writes the report with `status: draft` and gives the open decisions as JSON. |
| a check in a build loop or in the retrospective | The model check also runs in headless mode when the caller gives all inputs. The retrospective binding does this if the report is missing. |
| to complete a headless run | Open a new interactive session with the same request. The skill finds the next step from the status line of the board and the files. Then it asks you for the acceptance. |

A headless run that makes or updates a Big Picture or a design does not end as `complete`. A person must do the final acceptance, because you answer each domain question. A headless model check ends as `complete` when `check_report.py` accepts its report. The decisions on its findings stay open until you make them.

## Continue an interrupted run

The state is in the files, and thus each session can continue the run. The skill finds the next step from two sources:

- The first line of `board.md` (`Status: round N | …`, `checkpoint`, `review`, `revision N | <part>`, `done`)
- `validate.py --status`.

If the skill cannot read the first line of a board, it asks you for the last merged round. Then it writes the line again.

The memlogs contain each answer, decision, override and assumption, with one line for each. They are `big-picture.memlog.md`, `design-level.memlog.md` and `<bc>/design.memlog.md`. If data are not in a memlog, a new session cannot find them. A new session reads the memlogs.

## Customize

You can customize each skill through `bmad-customize`:

- `workflow.finalize_reviewers`: Add reviewer lenses. Only the Big Picture and the Design Level have this key. Examples are a lens for laws, or the consumer lenses of Sofia, John, Winston and Sally.
- `workflow.on_complete`: Add a last step.
- `workflow.persistent_facts`: Add facts that each run uses.
- `activation_steps_prepend` and `activation_steps_append`: Add steps that run at the start of the skill.

The overrides go into `_bmad/custom/`. The skills do not write directly to this folder.

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `validate.py` reports `schema_errors` with a path, for example `hotspots/0/status` | The path names the incorrect key. Correct the value in the YAML. |
| `Additional properties are not allowed ('…' was unexpected)` immediately after a flow mapping | A comma without quotation marks in `{rule: …}` divided the text. Put the text in quotation marks, or use block style. |
| `context-map.yaml: unusable, so cross references were not checked` | The Context Map is missing or has an error. Correct this first, because the cross-reference rules use the Context Map. |
| `X cites source H77, which exists nowhere in the model` | The `source` ID is incorrect, or the element is not in the model. Use an ID of the model, or use `{doc: …, section: …}`. |
| `BC01-C02 May names Hotspot BC01-H03 as what keeps the permission open, but it is decided` | The Hotspot has a decision, but the Command still refers to it. Write the decision into `may.rule` and remove `may.hotspot`. This rule is new after version 0.3.0-beta.9. Thus a design that was correct before the update can have this error. |
| `validate.py` reports `hints` | A decision is possibly not in the rule or in the lifecycle, a decided Hotspot has no `carried_by`, an ID of the design has no context prefix, or no Command leads to a state. Examine each hint. If the design is incorrect, start a revision of the context. If the design is correct, no change is necessary. Hints do not change the exit code. |
| `BC02-P03 reacts to E52 of BC04, which is not upstream of BC02` | BC04 sends a result back to BC02. Add an edge from BC04 to BC02 to the Context Map. In a design run, the skill records this in `big_picture_gaps`. |
| `BC01-H02 is carried by BC01-INV99, which is no element of the model` | The ID in `carried_by` is incorrect, or the element is missing. Correct the ID or add the element. A Hotspot cannot carry a decision. |
| `board.md names Hotspot H05, which event-storming.yaml lacks` | The Hotspot is only on the board. Add it to the YAML. It stays open until you make a decision. |
| `open Hotspots H02, H03 at board status done` | Make the decisions, set the Hotspots to moot or defer them. As an alternative, set the board back to `checkpoint`. |
| `render.py markdown --check` prints `drift: …` | A generated file does not agree with the YAML. Possibly, a person changed the file manually, or the YAML changed and `render.py markdown` did not run. Run `render.py markdown` again. Do not edit the Markdown manually. |
| `drift: … (image missing: render it with mermaid-render.sh)` | Run `mermaid-render.sh <folder>/diagrams`. With `--no-images`, the check ignores images. |
| The SVG diagrams are missing and `mermaid-render.sh` reports an error | Node and a local Chrome are necessary. The images have no effect on the result of the validator. |
| `_bmad/ycore-ddd/scripts/` contains only `.gitkeep` | The version of the installed `bmad` is before 7. Update it and run `bmad setup` again. |
| `--status` says `big_picture_done: false` | `board.md` of the domain model folder does not have `Status: done`. The Design Level recommends that you complete the Big Picture. |
| `--status` says `unreadable` for a context board | The first line of `<bc>/board.md` is not a correct status line. The skill asks you for the last merged round. |
| The stories do not contain the rules of the designs, or the build ignores them | Sofia is not bound to the domain model, or the tickets are older than the binding. Run `/ycore-ddd-big-picture bind the po to the domain model`. Then run the model review in planning mode on the tickets. Make sure that the `context` list of each story contains the `design.yaml` of its context. |
| You have a `.md` model from version 0.2 | The module cannot use it, because version 0.3.0 changed the format. Run the Big Picture again. |
| A ycore-ddd skill says that BMad is not set up | Run `bmad setup`. The skills do not install software. |
| A round of a workshop ends without its participant file, or a subagent stops | The facilitator records a blocked round in the iterations log and the memlog. Start the same request again in a new session. The skill continues from the status line and the files. If there is no subagent tool, the roles run one after the other in one context. The result then gets a mark as not independent. |
| A run stops because of a token limit or a context limit | Start a new session with the same request. The data in the memlogs stay available. In the Coaching path, the skill offers a new session after each round. |
| `check_report.py` shows missing sections or findings without locations | The skill names the gaps and sends them back to the checker one time. If gaps remain in a headless run, they are in `open_questions`, and the run ends as `partial`. |
| `scope.py` shows a note about a plan without a baseline, or `to_derived` is `true` | The skill puts this data into the frame of the report. The skill asks you if `HEAD` is the end of the work. It can run the check again with `--to <commit>`. |
| The agent does not find a new skill or a skill with a new name | Start a new agent session. An open session keeps the skill list from its start. |
