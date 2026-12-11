# 2. Install and check the setup

The [README](../../README.md#installation) holds the installation commands and the BMad 6 upgrade path. This page walks the same steps with the checks that tell you each one worked.

## What you need

| Need | Why |
|---|---|
| An agent that reads Agent Skills and can run subagents (Claude Code or OpenCode) | the workshops run expert teams and reviewers as subagents; the model review and the model check run in a fresh one |
| BMad 7.0.0 or later in the project | the module record `bmod.toml` and the installer scripts require it; BMad 6 is not supported |
| [`uv`](https://docs.astral.sh/uv/) | the scripts are single files with inline dependencies (`pyyaml`, `jsonschema`); `uv run` fetches them on first use |
| Git | the model check takes its scope from commits, and `bmad-build` ends with a commit |
| Node.js and a local Chrome | only for turning the diagrams into SVG; without them the model stays valid and the images are missing |

## Step by step

### 1. Install BMad 7

```bash
npx skills add bmad-code-org/BMAD-METHOD/skills/core-tools -a claude-code --skill '*'
npx skills add bmad-code-org/BMAD-METHOD/skills/method -a claude-code --skill '*'
```

`core-tools` brings the `bmad` skill (setup, status), `method` brings the agents (Sofia, John, Winston, Sally), `bmad-build` and the retrospective. Use `-a opencode` for OpenCode.

### 2. Install the module

```bash
npx skills add y-core-engineering/bmad-ddd-module -a claude-code
```

`npx skills add` copies the skill folders and does not read the dependencies the module declares. `bmad setup` in the next step reads them.

### 3. Run `bmad setup`

Start your agent in the project and ask the `bmad` skill to set the module up:

```bash
claude "Set up git for this project and run bmad setup"
```

It creates `_bmad/`, checks that the required skills are present, asks the module's two questions and copies the module's scripts:

| Question | Meaning | Default |
|---|---|---|
| `domain_model_folder` | where the domain model lives | `{project-root}/docs/ddd` |
| `review_folder` | where model check and model review reports go | `{output_folder}/ddd-reviews` |

The answers land in `_bmad/config.toml` under `[modules.ycore-ddd]`. `bmad setup ycore-ddd` shows and changes them later.

### 4. Check that it worked

Five files must now exist (three Python scripts, the JSON schema and a shell script):

```bash
ls _bmad/ycore-ddd/scripts
```

```text
memlog.py  mermaid-render.sh  render.py  schema.json  validate.py
```

If the folder holds only `.gitkeep`, the installed `bmad` is older than version 7 and does not read the module's script list. Update BMad (`npx skills update -p`) and run `bmad setup` again.

The model check's own two scripts, `scope.py` and `check_report.py`, and the model review's, `review_scan.py` and `check_review.py`, are not copied; each skill runs them from its own folder.

Then see that the validator runs:

```bash
uv run _bmad/ycore-ddd/scripts/validate.py --help
```

The first run downloads `pyyaml` and `jsonschema`; later runs start at once. To try it on a finished model, take the [example](../domain-model-format/example/) from the module's repository (it is not installed into your project: `git clone --depth 1 https://github.com/y-core-engineering/bmad-ddd-module /tmp/ddd`) and run:

```bash
uv run _bmad/ycore-ddd/scripts/validate.py --folder /tmp/ddd/docs/domain-model-format/example
```

```json
{
  "files_missing": [],
  "schema_errors": [],
  "cross_refs": [],
  "ok": true
}
```

Exit code 0 means no gaps, 1 means gaps were found, 2 means the folder could not be read.

Then see that the images can be made (needs Node and Chrome):

```bash
bash _bmad/ycore-ddd/scripts/mermaid-render.sh /tmp/ddd/docs/domain-model-format/example/diagrams
```

It prints `Done: N rendered, M up to date, 0 failed.` and exits 0. If a diagram does not render, the count of failed is above zero, the lines below it (`Error: <file>`, on stderr) name the files, and the exit code is 1.

## Optional bindings

A module cannot ship overrides for other skills, so three bindings are made per project, once, through `bmad-customize`. Both are offered by the skills themselves at the right moment, and you can run them any time:

```bash
claude "/ycore-ddd-model-check bind the retrospective"
claude "/ycore-ddd-big-picture bind the ux to the domain model"
claude "/ycore-ddd-big-picture bind the pm to the domain model"
```

- After the retrospective binding, every `bmad-retrospective` reads the check's report for its epic, runs the check headless when the report is missing, and does not accept an epic with an undecided high finding.
- After the UX binding, every UX run through Sally loads the glossary, the Context Map, the event flow and the designs, uses the glossary's terms strictly in screens, labels and microcopy, and lays out screens and flows along the Bounded Contexts. The paths are written into `_bmad/custom/bmad-agent-ux-designer.toml`; after moving the domain model folder, bind again.
- After the PM binding, every product document John creates (a PRD, a brief, a pitch) starts from the domain model: in place of the brain dump his templates open with, he plays back what the brief, the Event Storming, the glossary, the Context Map and the designs settled, and asks only what they leave open, such as OKRs and their measures. A contradiction or a missing term goes back to the domain model as a Hotspot. The paths are written into `_bmad/custom/bmad-agent-pm.toml`.
- Both John and Sally follow a design where it has settled what the Big Picture left open, and run `validate.py --status` before a document: with open Big-Picture gaps (`big_picture_revision_needed`) or an unfinished context they recommend the revision first and go on only when you decide to. After a module update, run the two bindings again; they add only the lines the new version brings.

## Updating

```bash
npx skills update -p
```

updates all project skills from `skills-lock.json`. If a new version brings new settings, run `bmad setup` afterwards so `_bmad/` catches up, and start a new agent session: a running one keeps the skill list it started with.

## Next

If you want to see what the artifacts look like first, read [the running example](03-running-example.md). If you have an idea to model, go to [how to run a Big Picture](04-howto-big-picture.md).
