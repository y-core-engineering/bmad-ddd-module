# 2. Install and check the setup

The [README](../../README.md#installation) contains the installation commands and the upgrade procedure for BMad 6. This page has the same steps. For each step, it also shows how to make sure that the result is correct.

## What you need

| Item | Why it is necessary |
|---|---|
| An agent that reads Agent Skills and can run subagents (Claude Code or OpenCode) | The workshops run their teams of experts and their reviewers as subagents. The model review and the model check each run in a new subagent. |
| BMad 7.0.0 or later in the project | The module record `bmod.toml` and the installer scripts make it necessary. The module does not operate with BMad 6. |
| [`uv`](https://docs.astral.sh/uv/) | The scripts are single files with inline dependencies (`pyyaml`, `jsonschema`). `uv run` gets them on the first run. |
| Git | The model check gets its scope from commits, and `bmad-build` ends with a commit. |
| Node.js and a local Chrome | Node.js runs `npx skills`. The two together make the SVG images from the diagrams. Without Chrome there are no images. The images have no effect on the result of the validator. |

## Step by step

### 1. Install BMad 7

```bash
npx skills add bmad-code-org/BMAD-METHOD/skills/core-tools -a claude-code --skill '*'
npx skills add bmad-code-org/BMAD-METHOD/skills/method -a claude-code --skill '*'
```

`core-tools` contains the `bmad` skill (setup, status). `method` contains the agents (Sofia, John, Winston, Sally), `bmad-build` and the retrospective. For OpenCode, use `-a opencode`.

### 2. Install the module

```bash
npx skills add y-core-engineering/bmad-ddd-module -a claude-code
```

`npx skills add` copies the skill folders. It does not read the dependencies that the module declares. `bmad setup` reads them in the next step.

### 3. Run `bmad setup`

Start your agent in the project and tell the `bmad` skill to set up the module:

```bash
claude "Set up git for this project and run bmad setup"
```

`bmad setup` creates `_bmad/` and makes sure that the necessary skills are there. It asks the two questions of the module and copies the scripts of the module:

| Question | Meaning | Default |
|---|---|---|
| `domain_model_folder` | the folder of the domain model | `{project-root}/docs/ddd` |
| `review_folder` | the folder for the reports of the model check and the model review | `{output_folder}/ddd-reviews` |

The answers go into the section `[modules.ycore-ddd]` of `_bmad/config.toml`. To see or change them after the setup, run `bmad setup ycore-ddd`.

### 4. Check that it worked

The folder must contain five files: three Python scripts, the JSON schema and a shell script.

```bash
ls _bmad/ycore-ddd/scripts
```

```text
memlog.py  mermaid-render.sh  render.py  schema.json  validate.py
```

If the folder contains only `.gitkeep`, the version of the installed `bmad` is before 7. It does not read the script list of the module. Update BMad (`npx skills update -p`) and run `bmad setup` again.

Some scripts are not in this folder, because each skill runs them from its own folder:

- `scope.py` and `check_report.py` of the model check
- `review_scan.py` and `check_review.py` of the model review.

Then make sure that the validator runs:

```bash
uv run _bmad/ycore-ddd/scripts/validate.py --help
```

The first run downloads `pyyaml` and `jsonschema`. Subsequent runs start immediately.

To try the validator with a completed model, use the [example](../domain-model-format/example/) from the repository of the module. The installer does not copy it into your project. Get it with `git clone --depth 1 https://github.com/y-core-engineering/bmad-ddd-module /tmp/ddd`. Then run this command:

```bash
uv run _bmad/ycore-ddd/scripts/validate.py --folder /tmp/ddd/docs/domain-model-format/example
```

```json
{
  "files_missing": [],
  "schema_errors": [],
  "cross_refs": [],
  "hints": [],
  "ok": true
}
```

The exit codes are:

- 0: there are no gaps.
- 1: the validator found gaps.
- 2: the validator cannot read the folder.

Then make sure that the renderer can make the images. For this, Node and Chrome are necessary:

```bash
bash _bmad/ycore-ddd/scripts/mermaid-render.sh /tmp/ddd/docs/domain-model-format/example/diagrams
```

The script renders only images that are missing or not current. To render all images again, put `-f` before the folder. The script prints `Done: N rendered, M up to date, 0 failed.` and ends with exit code 0. If it cannot render a diagram, the number before `failed` is more than zero. The exit code is then 1. The lines `Error: <file>` on stderr give the names of the files.

## Optional bindings

A module cannot supply overrides for other skills. Thus you make four bindings one time for each project, through `bmad-customize`. The skills offer them to you at the correct time. You can also run them yourself:

```bash
claude "/ycore-ddd-model-check bind the retrospective"
claude "/ycore-ddd-big-picture bind the ux to the domain model"
claude "/ycore-ddd-big-picture bind the pm to the domain model"
claude "/ycore-ddd-big-picture bind the po to the domain model"
```

**The retrospective binding.** After this binding, each `bmad-retrospective` reads the report of the check for its epic. If the report is missing, the retrospective runs the check in headless mode. It does not accept an epic if a high finding has no decision or if the report does not have `status: final`.

**The UX binding.** After this binding, each UX run with Sally loads the glossary, the Context Map, the event flow and the designs. Sally uses only the terms of the glossary in screens, labels and microcopy. The screens and flows agree with the Bounded Contexts. The skill writes the paths into `_bmad/custom/bmad-agent-ux-designer.toml`. If you move the domain model folder, do the binding again.

**The PM binding.** After this binding, each product document that John makes (a PRD, a brief or a pitch) starts from the domain model. Without the binding, the templates start with a brain dump. With the binding, John shows you the decisions in the brief, the Event Storming, the glossary, the Context Map and the designs. John asks only about the points that the model does not contain, for example OKRs and their measures.

If there is a contradiction or a missing term, John sends it back to the domain model as a Hotspot. The skill writes the paths into `_bmad/custom/bmad-agent-pm.toml`.

**The PO binding.** After this binding, Sofia writes the tickets from the domain model and its designs, not only from the PRD.

- Sofia writes the `design.yaml` of each context into the `context` list of the stories. `bmad-build` gives these files to the agent that builds the story.
- Sofia writes the security invariants and the failure paths of the designs as requirements.
- If the PRD or the UX contract calls a decided point open, Sofia obeys the design and records the contradiction.
- When the tickets are complete, Sofia starts `ycore-ddd-model-review`.

The skill writes the rules into `_bmad/custom/bmad-agent-po.toml`. It also adds checks to the ticket validation of Sofia. The binding does not change tickets that you have. For these tickets, run the model review in planning mode.

These rules are applicable to John, Sally and Sofia:

- If a design contains a decision on an open point of the Big Picture, they obey the design.
- Before each document, they run `validate.py --status`. If there are open Big-Picture gaps (`big_picture_revision_needed`) or contexts that are not done, they recommend the revision first. They continue only when you tell them to continue.

After an update of the module, run the UX binding, the PM binding and the PO binding again. They add only the new lines of the version.

## Updating

```bash
npx skills update -p
```

This command updates all project skills from `skills-lock.json`. After each update, run `bmad setup ycore-ddd`. This installs the scripts of the new version in `_bmad/` and asks for new settings. Then run `validate.py --folder docs/ddd`, because a new version can have new validator rules. Then start a new agent session, because an open session keeps the skill list from its start.

## Next

To see the artifacts first, read [the running example](03-running-example.md). If you have an idea that you want to model, go to [how to run a Big Picture](04-howto-big-picture.md).
