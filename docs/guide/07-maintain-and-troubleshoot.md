# 7. Maintain, automate, troubleshoot

A domain model is not finished when the workshop ends. This page covers how it changes, how to keep it honest in CI, how to resume and customise runs, and what to do when something fails.

## When the model has to change

| What happened | Route |
|---|---|
| The idea or the scope changed | `ycore-ddd-big-picture`, update intent: "Update the big picture: …". One revision round on the part you name, then checkpoint and review again |
| A model check finding says the code learned something the model lacks | "update model" in the check's decision: `ycore-ddd-design-level` for the context, or `ycore-ddd-big-picture` if a context-boundary finding questions the cut |
| A design finds the Big Picture missing something or wrong | the design records a `big_picture_gaps` entry; see below |
| A term means something new or different | Big Picture update on the glossary; contexts that use it get a revision round |
| A context should be split or merged | Big Picture update on the cut, then the catalog is revised (`validate.py --status` reports a catalog that differs from the Context Map as `catalog_stale`) and the designs follow |
| A lean context grows up | promote it: the catalog row becomes `full` with an order, the run starts at round 1 with the lean design as input |

### The loop from a design back to the Big Picture

A design that finds a gap upstream records it and stops being done:

```yaml
big_picture_gaps:
  - {id: BC02-U01, gap: "K-01 carries only placed orders; the void flow needs cancelled orders too",
     refs: [K-01, E02], status: open}
```

`validate.py --status` then lists it:

```json
"big_picture_revision_needed": [{"context": "bc02-billing", "gaps": ["BC02-U01"]}]
```

The Design-Level skill runs the Big Picture's update intent with exactly those points, then you set each gap to `status: resolved` with a `resolution`, and the design gets a revision round on what changed. Until then `all_done` stays false.

![Feedback from a design to the Big Picture](../diagrams/design-feedback.svg)

### What is not automatic

Be aware of what the scripts do not do. After a Big-Picture change they do not mark other designs stale by themselves: `validate.py` reports dangling references (a design that refers to an ID that no longer exists fails), but a design whose referenced element only changed its meaning is found by a reviewer or by you. The Design-Level skill's text asks for a revision round on every design that refers to a changed ID; run `validate.py --folder docs/ddd` after every Big-Picture change and read what it lists.

### Renaming

IDs stay when names change (`E02` keeps its ID when "Order cancelled" becomes "Order voided"). The skill carries the new name into `workshop-brief.md` and `board.md` so no file contradicts another; round files and earlier memlog entries keep their wording, because they are the derivation and are append-only. The reviewer gate runs once more on changed names before the status becomes `done`.

## Check the model in CI

The module's own CI runs the script tests; your project can run the model checks. `validate.py` exits 0 when there are no gaps, 1 when gaps were found, 2 when the folder cannot be read; `render.py markdown --check` exits 1 when a generated file differs from what the YAML would produce.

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

`--root .` also requires that every `{doc: …}` source exists; the paths are read relative to the root you give, so with `--root .` cite `docs/idea.md`, not `idea.md`. The job needs the scripts in the repository: commit `_bmad/ycore-ddd/scripts/` (they are small files), or install them in the job the way you did locally. `--no-images` leaves out the check for the SVG files, which need Chrome to produce; drop it if you commit the images.

A pre-commit hook with the same two commands catches a hand edit of a generated file before it is committed.

## Unattended runs

| You want | Do |
|---|---|
| a draft Big Picture without being present | start with `headless: true`; it ends `partial` at the checkpoint with the open questions as JSON, the brief marked `Status: unapproved (headless)` |
| a draft catalog and one design | the same for the Design Level; the catalog is written as `design-level-catalog.draft.yaml` |
| a check inside a build loop or the retrospective | the model check also runs headless when a caller pre-supplies the inputs; the retrospective binding does this when the report is missing |
| to finish a headless run | open a new interactive session with the same request; the skill routes from the board's status line and the files, and asks for the acceptance |

A headless Big Picture or Design Level never ends `complete`: the final acceptance needs a person, because every domain question is yours. A headless model check ends `complete` once its report passes `check_report.py`; the decisions on its findings stay pending until you take them.

## Continue an interrupted run

State is in the files, so any session can pick up. The skill routes from the first line of `board.md` (`Status: round N | …`, `checkpoint`, `review`, `revision N | <part>`, `done`) and from `validate.py --status`. If a board's first line is unreadable, the skill asks which round was last merged and rewrites the line. Memlogs (`big-picture.memlog.md`, `design-level.memlog.md`, `<bc>/design.memlog.md`) hold every answer, decision, override and assumption as one line each; what is not logged is lost. A resumed session reads them back.

## Customise

Every skill can be customised through `bmad-customize`:

- `workflow.finalize_reviewers`: add reviewer lenses (a regulation lens for a regulated domain, or the consumer lenses of Sofia, John, Winston and Sally);
- `workflow.on_complete`: a closing step;
- `workflow.persistent_facts`, `activation_steps_prepend` and `activation_steps_append`: facts every run holds, and steps run on activation.

Overrides land under `_bmad/custom/`; the skills never write there themselves.

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `validate.py` reports `schema_errors` with a path such as `hotspots/0/status` | the path names the failing key; fix the value in the YAML |
| `Additional properties are not allowed ('…' was unexpected)` right after a flow mapping | an unquoted comma inside `{rule: …}` split the text; quote it, or use block style |
| `context-map.yaml: unusable, so cross references were not checked` | the Context Map has a schema error; fix that first, the cross-reference rules need it |
| `X cites source H77, which exists nowhere in the model` | the `source` ID is wrong or the element was removed; point it at a real ID, or use `{doc: …, section: …}` |
| `board.md names Hotspot H05, which event-storming.yaml lacks` | a Hotspot exists only on the board; add it to the YAML (open until decided) |
| `open Hotspots H02, H03 at board status done` | decide them, set them moot, defer them with your word, or put the board back to `checkpoint` |
| `render.py markdown --check` prints `drift: …` | a generated file differs from the YAML: someone edited it by hand, or the YAML changed without `render.py markdown`; run it again (the Markdown is never edited by hand) |
| `drift: … (image missing: render it with mermaid-render.sh)` | run `mermaid-render.sh <folder>/diagrams`; with `--no-images` the check ignores images |
| the SVG diagrams are missing and `mermaid-render.sh` fails | it needs Node and a local Chrome; the model stays valid without them |
| `_bmad/ycore-ddd/scripts/` holds only `.gitkeep` | the installed `bmad` is older than version 7; update and run `bmad setup` again |
| `--status` says `big_picture_done: false` | `board.md` of the domain model folder is not at `Status: done`; the Design Level recommends finishing the Big Picture |
| `--status` says `unreadable` for a context board | the first line of `<bc>/board.md` is not a valid status line; the skill asks which round was last merged |
| a `.md` model from version 0.2 | not converted (breaking change of 0.3.0); run the Big Picture again |
| a ycore-ddd skill says BMad is not set up | run `bmad setup`; the skills never install anything themselves |
| a round of a workshop ends without its participant file, or a subagent fails | the facilitator records a blocked round in the iterations log and the memlog; start the same request again in a new session, it resumes from the status line and the files. Without a subagent tool at all, the roles run one after another in one context and the result is marked as not independent |
| a run stops with a token or context limit | start a new session with the same request; nothing is lost that was logged. In the Coaching path the skill offers to continue in a fresh session after each round |
| `check_report.py` lists missing sections or findings without locations | the skill sends the gaps back to the checker once, named; if they remain, the report's frame says so |
| `scope.py` notes a plan without a baseline or a derived range end | it is a note for the report's frame; the skill asks whether `HEAD` is the end of the work and can run again with `--to <commit>` |
| a new skill or renamed skill is not found | start a new agent session; a running one keeps the skill list it started with |

## What has been tried

Honest scope of what was run, so you know where the edges are:

- **Unit tests:** the scripts (`validate.py`, `render.py`, `scope.py`, `check_report.py`, `memlog.py`) have tests that run in CI on every pull request.
- **Big Picture, headless, two runs** on the hello-world idea (a program that prints `hello world`), with Claude Code subagents: the first found schema gaps that were fixed; the second produced a valid model with rendered diagrams, was then closed with simulated answers to its open Hotspots, and was read by four BMad persona lenses (Sofia and Sally found it designable and sliceable; Winston gave a yes after the answers; John still found the goal "see hello world appear in the shell" without an Event that evidences it).
- **Design Level, headless, one run** on a shop model: catalog draft, approval with simulated answers, one full context to the checkpoint. Reviewer lenses found real gaps. Because of cost, the facilitator wrote some rounds itself instead of spawning the role, so this run does not show how well all roles work independently.
- **Installation** with the BMad 7 installer into a throwaway project: all five scripts installed, `--status` current.
- **Not run:** the model check on a real codebase with this version, the skill evals (`bmad-eval`), and an interactive Coaching run end to end with a person.

Findings of these runs became the rules this guide describes, among them open Hotspots in the YAML, `big_picture_gaps`, and the rule that an answer naming a sticky that does not fit stays open instead of being worked in by guessing.
