# bmad-ddd-module

[![Version](https://img.shields.io/github/v/tag/y-core-engineering/bmad-ddd-module?include_prereleases&color=blue&label=version)](https://github.com/y-core-engineering/bmad-ddd-module/releases)
[![Tests](https://github.com/y-core-engineering/bmad-ddd-module/actions/workflows/tests.yml/badge.svg)](https://github.com/y-core-engineering/bmad-ddd-module/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![BMad](https://img.shields.io/badge/BMad-7-orange)](https://github.com/bmad-code-org/BMAD-METHOD)
[![Tested with Claude Code](https://img.shields.io/badge/tested%20with-Claude%20Code-d97757)](https://claude.com/claude-code)
[![Tested with OpenCode](https://img.shields.io/badge/tested%20with-OpenCode-555555)](https://opencode.ai)
[![Requires uv](https://img.shields.io/badge/requires-uv-de5fe9)](https://docs.astral.sh/uv/)

Domain-Driven Design for the BMad Method (BMad Community Module, module code `ycore-ddd`).

BMad elicits requirements thoroughly but does not model the domain: Bounded Context, Context Map, Ubiquitous Language, Event Storming and invariants appear in none of its skills. ycore-ddd adds that step. Its artifacts feed BMad's tickets, and its PRD, UX and architecture where the work needs them. A model review checks the model after each storming and every planning document built on it, and after the build a model check holds the code against the domain model.

## What a run looks like

A shortened Big Picture run in the Fast path, starting from an idea file:

```text
You:    Run a big picture event storming for docs/idea.md

Claude: What is at stake: a hobby project, an internal tool or a product launch?
You:    A product launch.

Claude: What I understood, in five bullets ... 4 open points, 2 of them block round 1.
        Coaching path (a pause after every round) or Fast path (one final acceptance)?
You:    Fast path.

        [the brief is approved, a team of agents runs six rounds, reviewers check the draft]

Claude: Final acceptance: 3 Hotspots, grouped by scope, context boundaries and language.
        Hotspot 1 of 3, raised by the billing expert in round 5: does a cancelled
        booking still produce an invoice? (a) yes, a cancellation fee (b) no ...
You:    (a)

Claude: Accept the draft? context-map.yaml, glossary.yaml, event-storming.yaml
You:    Yes.
```

Every domain question comes to you; the agents decide nothing that changes scope, a context boundary or a term. The same pattern runs per context in the Design Level, and both the model review and the model check end with your decision on every high and medium finding.

## Quick start

```bash
npx skills add bmad-code-org/BMAD-METHOD/skills/core-tools -a claude-code --skill '*'
npx skills add bmad-code-org/BMAD-METHOD/skills/method -a claude-code --skill '*'
npx skills add y-core-engineering/bmad-ddd-module -a claude-code
claude "Set up git for this project, run bmad setup, then bind the retrospective with ycore-ddd-model-check, and the ux and the pm to the domain model with ycore-ddd-big-picture"
```

The last line sets up git and BMad and binds BMad's retrospective, UX designer and product manager to the domain model, each as a team override in `_bmad/custom/`. Installation steps 3 to 6 describe the four parts one by one.

Then ask in your own words or call a skill by name. These phrasings started their skill in every run of the [trigger evals](skills/ycore-ddd-big-picture/evals/triggers.json):

| You say | Skill | What happens |
| --- | --- | --- |
| "Run a big picture event storming for docs/idea.md" | `ycore-ddd-big-picture` | interview, brief, six rounds with an agent team, Context Map and glossary |
| "Build the context map and the ubiquitous language for this product" | `ycore-ddd-big-picture` | the same, from a brief or PRFAQ |
| "Design the aggregates for the Billing context" | `ycore-ddd-design-level` | a catalog of the contexts, then seven rounds per context into `design.yaml` |
| "Find the invariants of the Shipping bounded context and the abuse cases along STRIDE" | `ycore-ddd-design-level` | the same, for one named context |
| "Check epic 3 against the domain model" | `ycore-ddd-model-check` | a fresh-context check of the code, then your decision on every high and medium finding |
| "Bind the model check to the retrospective" | `ycore-ddd-model-check` | `bmad-retrospective` refuses an epic while a high finding is undecided |
| "Bind the UX to the domain model so Sally, the UX designer, uses our glossary and bounded contexts" | `ycore-ddd-big-picture` | Sally (`bmad-agent-ux-designer`) loads the domain model and uses the glossary's terms strictly |

The details follow under [Installation](#installation) and [Usage](#usage).

## Origin: part of the Y-Core Method, made public

The Y-Core Method is the delivery method of Y-Core Consulting GmbH. It leads a product from the first idea through domain modelling, architecture and delivery planning to the built and checked epic, with specialised agents for each step. Y-Core Consulting GmbH publishes its domain modelling part as this open module under the MIT licence:

- the Big-Picture Event Storming that finds the Bounded Contexts,
- the Design-Level Event Storming that turns each context into Aggregates, invariants and permissions,
- the model review that checks the model after each storming, and the planning documents built on it, before the next step,
- the domain model check that holds the code against both after the build.

The method is unchanged in substance: one question at a time, nothing guessed, every open domain question a Hotspot that the human decides, and every check run by an agent that has not seen the work it checks. It has been rebuilt as BMad skills so that it works inside BMad's own flow. The other parts of the Y-Core Method, among them idea analysis, competitive analysis, architecture concept, delivery planning and the security check, are not part of this module. If you are interested in the full method, contact Sebastian Herden at [sebastian.herden@ycore.engineering](mailto:sebastian.herden@ycore.engineering).

## Where it fits in BMad

![ycore-ddd in the BMad flow](docs/diagrams/bmad-flow.svg)

In BMad 7 the ticket is the spec: `bmad-build` builds from a ticket in the ticket tree, or directly from your request when it is one bounded story. ycore-ddd adds the domain model to the material the tickets are written from. A PRD, a UX contract and an architecture spine are optional steps between the model and the tickets, taken when the work needs them:

| BMad skill | Role | What it takes from ycore-ddd | When to use it |
| --- | --- | --- | --- |
| John, `bmad-agent-pm` | PRD: users, journeys, requirements, invariants and OKRs | the brief, the Actors with their goals, the Event Storming flow for journeys, the designs' invariants, the glossary and the Context Map; once bound, he plays these back instead of asking for a brain dump | requirements need real detail: many stakeholders, compliance, integrations, a product launch |
| Sally, `bmad-agent-ux-designer` | how the product looks (`DESIGN.md`) and behaves (`EXPERIENCE.md`): information architecture, states, key flows, mocks | the glossary for labels and microcopy, the Event Storming flow for the key flows; she does not find the domain model on her own: bind it once (installation step 5), or name `ubiquitous-language.md` and `context-map.md` as sources | the product has a user interface worth designing |
| Winston, `bmad-agent-architect` | the decisions that keep separately built parts consistent: paradigm, stack, boundaries | the Context Map as the source of the major boundaries, the trust-boundary notes for security, the `design.md` files for what each part must enforce, and the Policies that react to another context's Events, listed under `Open for spec`: how each hand-over is delivered is his decision | several people, agents or sessions build parts that must fit together |
| Sofia, `bmad-agent-po` | the ticket tree: initiative, epics and stories, each ticket the spec at its level | everything: the idea, PRD, `DESIGN.md`, `EXPERIENCE.md` and architecture when they exist, the glossary, Context Map and `design.md` files, and the points passed on under `Open for spec` | the work is more than one bounded story |

After each of these documents, `ycore-ddd-model-review` holds it against the model: do its IDs exist, does it contradict a decision, does it carry the invariants? John and Sally start the review themselves once bound; after Winston's or Sofia's work you start it.

Two connections matter for the model check later. Ask Winston to record a table with the columns `Context` and `Path` in the architecture spine that maps each Bounded Context to its folder or module: the model check reads it to assign the code to contexts (or keep the same table as `code-map.md` in the domain model folder). And use the glossary's terms in the tickets, so the code's names can be held against the model.

| Skill | What it produces | Typical request |
| --- | --- | --- |
| `ycore-ddd-big-picture` | `context-map.yaml`, `glossary.yaml`, `event-storming.yaml` | "big picture event storming", "find the bounded contexts" |
| `ycore-ddd-design-level` | `design-level-catalog.yaml`, one `<bc-id>-<name>/design.yaml` per context | "design the aggregates for Ordering", "find the invariants of a bounded context" |
| `ycore-ddd-model-review` | a review report with findings `MR-<n>`, each with its cause (model, document, process or module) and your decision | "review the domain model", "check the PRD against the domain model" |
| `ycore-ddd-model-check` | a review report with findings `FM-<n>` and your decision on each; accepted deviations in `accepted-deviations.md` | "check epic 3 against the domain model", "domain model check" |

The model files are YAML, validated against a schema, and the Markdown views and the SVG diagrams are generated from them: nobody writes them by hand, so the same model always gives the same pictures. The fields, IDs, rules and the notation of every diagram are described in [docs/notation.md](docs/notation.md).

## Documentation

The [guide](docs/guide/README.md) explains the module step by step on one running example: [concepts](docs/guide/01-concepts.md), [setup](docs/guide/02-install.md), a [tour of the finished example model](docs/guide/03-running-example.md), how-tos for the [Big Picture](docs/guide/04-howto-big-picture.md), the [Design Level](docs/guide/05-howto-design-level.md), [building and checking](docs/guide/06-howto-build-and-check.md), and [maintenance, CI and troubleshooting](docs/guide/07-maintain-and-troubleshoot.md). The [notation reference](docs/notation.md) lists every file, field and validator rule.

## Status

Beta. Version 0.3.0 changed the format: the domain model is YAML, and Markdown and diagrams are generated from it, so models written by 0.2 are not converted; run the Big Picture again. Known limits: no migration script, no export to Context Mapper's CML, no dedicated notation for failure Events, and only Events carry their Bounded Context (Commands and Policies get theirs through the design). The decision behind the format is `docs/adr/ADR-0001-domain-model-format.md`, the notation is `docs/notation.md`.

## Requirements

- BMad 7, see [BMad version](#bmad-version) below.
- [uv](https://docs.astral.sh/uv/): every skill runs its own scripts and BMad's shared scripts with `uv run`, and `uv` provides Python 3.11 or later for them.
- Python packages `pyyaml` and `jsonschema`: `validate.py` and `render.py` declare them, so `uv` fetches them on the first run (network or cache needed).
- Node and Chrome or Chromium, for the SVG images of the generated Markdown only. Without them the images are missing and the model stays valid; `render.py markdown --check --no-images` ignores them.
- Git: the model check takes its scope from commits, and `bmad-build` ends with a commit.
- An agent that can run subagents. The workshops run their expert teams and reviewers as subagents, and the model check runs its checker in a fresh one.

The module is tested with Claude Code and OpenCode. `npx skills add` also installs it for other agents that read Agent Skills, such as Codex, Cursor or ZCode, but none of them has been tried. Where an agent has no subagents, the skills run the roles one after another in the same context and mark the result as not independent; without a question tool, they ask in plain text.

## Installation

`npx skills add` copies skill folders and nothing else: it does not read the dependencies a module declares. Those are resolved by BMad's own `bmad setup`, so BMad comes first.

1. Install BMad 7 into the project: the `core-tools` module with the `bmad` skill and the `method` module with the agent, ticket, build and retrospective skills that take up the domain model:

   ```bash
   npx skills add bmad-code-org/BMAD-METHOD/skills/core-tools -a claude-code --skill '*'
   npx skills add bmad-code-org/BMAD-METHOD/skills/method -a claude-code --skill '*'
   ```

   BMad's own installer, `npx bmad-method` (Node.js 22 or later), installs the same modules.

2. Install this module:

   ```bash
   npx skills add y-core-engineering/bmad-ddd-module -a claude-code
   ```

   `-a claude-code` installs for Claude Code, `-a opencode` for OpenCode. Name your agent instead, or leave the flag out and pick agents interactively; without the agent you work with, its skills folder stays empty.

3. Start your agent in the project, have it set up Git if the project has no repository yet, and call the `bmad` skill with `setup`. Git is needed because the model check takes its scope from commits and `bmad-build` ends with a commit. With Claude Code:

   ```bash
   claude "Set up git for this project and run bmad setup"
   ```

   It creates `_bmad/`, asks the questions of every installed module, checks that the skills a module requires are present, and installs the module's memlog script in `_bmad/ycore-ddd/scripts/`. For ycore-ddd it asks:

| Setting | Meaning | Default |
| --- | --- | --- |
| `domain_model_folder` | where the domain model lives | `{project-root}/docs/ddd` |
| `review_folder` | where model check and model review reports go | `{output_folder}/ddd-reviews` |

4. Optional: bind the model check to the retrospective, so that every `bmad-retrospective` reads the check's report for its epic and does not accept an epic with an undecided high finding. It uses `bmad-retrospective` and `bmad-customize`, both installed in step 1:

   ```bash
   claude "/ycore-ddd-model-check bind the retrospective"
   ```

   The skill writes this as a team override through `bmad-customize`, since a module cannot ship overrides for other skills. If you skip it now, the model check offers it once after its first final report.

5. Optional: bind Sally, the UX designer, to the domain model, so that every UX run through her loads the glossary, the Context Map, the event flow and the designs, uses the glossary's terms strictly in screens, labels and microcopy, and lays out screens and flows along the Bounded Contexts. Run it at setup or later; the domain model files need not exist yet, she reads whatever is there when she is activated:

   ```bash
   claude "/ycore-ddd-big-picture bind the ux to the domain model"
   ```

   This is also a team override through `bmad-customize`, written to `_bmad/custom/bmad-agent-ux-designer.toml` with the paths of your domain model folder; after moving that folder, bind again. A document started in `bmad-facilitate` without Sally does not get the model. If you skip it now, the Big Picture offers it once when it is done.

6. Optional: bind John, the product manager, to the domain model, so that every product document he creates (a PRD, a brief, a pitch) starts from the model. His templates otherwise open with a brain dump and ask again why the product exists, who it is for and how it runs, which the Big Picture interview already settled. Bound, he reads the brief, the Event Storming, the glossary, the Context Map and the designs, plays back what they settled section by section, and asks only what the model leaves open, such as OKRs and their measures. A contradiction or a missing term goes back to the domain model as a Hotspot. Where a design has settled what the Big Picture left open, he follows the design, and before each document he runs `validate.py --status`: with open Big-Picture gaps or an unfinished context he recommends the revision first. Sally's binding (step 5) does the same check before UX work:

   ```bash
   claude "/ycore-ddd-big-picture bind the pm to the domain model"
   ```

   It is a team override through `bmad-customize` as well, written to `_bmad/custom/bmad-agent-pm.toml`; after moving the domain model folder, bind again. If you skip it now, the Big Picture offers it once when it is done.

A ycore-ddd skill started without BMad says so and points here; the skills never install anything themselves. `bmad setup ycore-ddd` shows and changes the answers later.

### BMad version

ycore-ddd needs BMad 7.0.0 or later; the module record requires it, and `bmad setup` reports when the installed `bmad` is older. It relies on module records with `bmod.toml`, the shared scripts in `_bmad/scripts/`, and a method that builds from the ticket tree with build plans that carry a `baseline_revision`. BMad 6 is not supported.

To upgrade a project from BMad 6:

1. Install BMad 7 and this module again, as in steps 1 and 2.
2. Run `claude "bmad setup"`. It offers to delete retired skills such as `bmad-spec`, `bmad-ux` and `bmad-architecture`, and installs the memlog script that BMad 7 no longer ships.
3. If the project has `epics.md`, `sprint-status.yaml` or an older ticket layout, run `claude "bmad migrate method"`; the model check finds an epic's files only through the build plans in the ticket tree.
4. If you had bound `bmad-ux`, bind the UX again (step 5 above); the old `_bmad/custom/bmad-ux.toml` no longer has an effect. The retrospective binding keeps working.

The domain model files and their memlogs stay as they are. Keep one version per project: BMad skills of an older version installed globally bring their old steps back. `claude "bmad status"` shows which modules and versions are installed.

### Updating

`npx skills add` records every installed skill with its source and hash in `skills-lock.json`. Update them from there:

```bash
npx skills update -p             # all project skills, ycore-ddd and BMad alike
npx skills update ycore-ddd-big-picture ycore-ddd-design-level   # only the ones you name
```

Running the install command from step 2 again also works; it overwrites the skill folders with the current version. If the new version brings new settings or requires further skills, run `claude "bmad setup"` afterwards so `_bmad/` catches up. Run the UX and PM bindings (steps 5 and 6) again as well: they add only the lines a newer version brings and leave the rest.

Then start a new Claude Code session. A running session keeps the skill list it started with and may not see new or renamed skills.

## Usage

### 1. Big Picture: from the idea to the contexts

Start with a product brief, a PRFAQ or any idea description:

```text
Run a big picture event storming for docs/product-brief.md
```

The skill first asks what is at stake (a hobby, an internal tool or a product launch) and scales its depth to the answer. It reads what the project and the environment already tell, then interviews you about the rest, one question at a time, and writes `workshop-brief.md` once you approve it: scope from start to end event, the Domain Expert perspectives, external systems, open points. A team of agents then works through six rounds: Events, timeline, Hotspots, Commands and Policies, Bounded Contexts with Context Map, glossary.

After each round the facilitator sorts the new Hotspots. Domain questions (scope, a context boundary, a term, a protection need) come to you; technical details such as formats or exit codes go on to the spec under `Open for spec`; what the sources already answer, it answers itself. You decide a domain Hotspot, declare it moot, or defer it with an assumption, an owner and a target step. A Hotspot that is still unsettled, as in a headless run, stands in `event-storming.yaml` with `status: open`, the assumption work continues under and the elements it blocks; `validate.py` reports an open Hotspot once the board says `done`. Each question explains itself: what it is about, who raised it and what follows from each answer, with stickies named by their label and the ID only in brackets. Reviewer agents with a fresh context check boundaries, sources and usability before the handover.

![States of a Big Picture run](docs/diagrams/big-picture-states.svg)

In the Coaching path the reviewers check the finished artifacts; in the Fast path they check the draft, and their domain questions join the single final acceptance.

The state lives in the files, so a run can stop after any round and continue in a new session.

### 2. Design Level: from a context to Aggregates and invariants

```text
Run the design level event storming
```

The first run builds a catalog of the contexts with you: which get a full team run and which a short lean note, in which order, with which constraints. Each full run then works one context through seven rounds: Commands with who may issue them, Aggregates, invariants (security-relevant ones marked `❗🔒`), Policies and Read Models, External Systems behind ACLs, abuse cases along STRIDE, synthesis. Domain Hotspots (an Aggregate boundary, an invariant, a permission, a defence) come to you; storage, formats and frameworks go on under `Open for spec`. For a hobby the catalog proposes lean notes. The result is a `design.yaml` per context, validated against a schema, with a generated `design.md` and diagrams that Sofia, Winston and the model check can read.

A design can find that the Big Picture itself is wrong or incomplete: an Event that is missing, a Context Map edge that does not carry what a Policy needs, a term or a boundary. It does not work around that. It records the gap in `big_picture_gaps` of its `design.yaml` (`BC##-U##`, the Big-Picture IDs it concerns, `status: open`). While a gap is open the context does not count as done, and `validate.py --status` lists it under `big_picture_revision_needed`. The Big Picture is then revised through its update intent with exactly those points as input, the gap is set to `resolved` with its resolution, and the design gets a revision round on what changed.

![Feedback from a design to the Big Picture](docs/diagrams/design-feedback.svg)

### 3. Model review: can the next step build on it?

```text
Review the domain model
```

The Big Picture and every Design-Level context end with this review, which they start themselves after the final acceptance. It runs in a fresh subagent and looks for what `validate.py` and the reviewer gate inside the run do not see:

- a decision that was logged but never carried out;
- a gap kept out of `big_picture_gaps`, or an element invented to satisfy a rule;
- a name that says something other than its element;
- domain questions the facilitator decided instead of you.

In the planning phase it holds a PRD, a UX contract, an architecture document or the ticket tree against the model: do the cited IDs exist, does the document contradict a decided Hotspot or a design, does it carry the invariants? Bound John and Sally run it after each document they write. Every finding names its evidence, who decides, the next step and its cause; a cause in the module itself is listed apart, for the module's issue tracker. Afterwards it goes through the high and medium findings with you. For the code there is the model check below.

### 4. Build with BMad

For one bounded story, `bmad-build` builds directly from your request with the domain model named in it. For larger work, Sofia (`bmad-agent-po`) writes the initiative or epic ticket from the idea and the domain model and slices it into stories, which `bmad-build` builds one by one; a PRD, a UX contract and an architecture spine come first where the work needs them, as described under [Where it fits in BMad](#where-it-fits-in-bmad). Nothing in ycore-ddd changes how these skills work.

### 5. Model check: does the code still reflect the model?

```text
Check epic 3 against the domain model
```

The check runs in a subagent that has seen nothing of the build, because whoever built the code reads it through the plan. It holds the code against glossary, Context Map and designs in five checks: terms, context boundaries, invariants, coupling between contexts, and domain logic in the code that the model lacks. Every finding names a place in the code and its counterpart in the model. The skill fixes nothing. Afterwards it goes through every high and medium finding with you: fix the code, update the model, or accept the deviation with a reason, which it records so later checks leave it alone. For an epic it takes the changed files from the build plans in the `tickets/` folder of the epic (from the oldest `baseline_revision` to `HEAD`); a `Context`/`Path` table in `code-map.md` or in the architecture document assigns them to contexts, and without one it offers to write `code-map.md` with you. Bound to `bmad-retrospective` (step 4 of the installation), it makes every retrospective read the report and refuse an epic with an undecided high finding.

![Sequence of a model check](docs/diagrams/model-check-sequence.svg)

## Working example

[`examples/hello-world/idea.md`](examples/hello-world/idea.md) is a deliberately small idea to try the module on: a shell program that prints `hello world`. The example takes it from the idea through the domain model to a built and checked MVP, with an optional extension at the end.

![Path of the working example](docs/diagrams/example-flow.svg)

The first trial run of this example was made with BMad 6.13 and took the longer path of that version, with a PRD, an architecture spine, a spec and epics between the domain model and the build. The steps below follow BMad 7; they have not had a recorded trial run yet. The chain of the first run, with the domain model in `docs/domain`:

![Chain of the first trial run](docs/diagrams/example-trial-run.svg)

After the build, the model check held the code against the domain model, and the retrospective read its report through the binding described under Usage, which refuses an epic while a high finding is undecided.

### 0. Set up a project

The example needs BMad with its method skills, as in the installation, and a Git repository, since `bmad-build` ends with a commit.

```bash
mkdir hello-world && cd hello-world && git init
mkdir -p docs && curl -fsSL -o docs/idea.md https://raw.githubusercontent.com/y-core-engineering/bmad-ddd-module/main/examples/hello-world/idea.md
npx skills add bmad-code-org/BMAD-METHOD/skills/core-tools -a claude-code --skill '*'
npx skills add bmad-code-org/BMAD-METHOD/skills/method -a claude-code --skill '*'
npx skills add y-core-engineering/bmad-ddd-module -a claude-code
claude "bmad setup"
```

Accept the defaults; the domain model then lands in `docs/ddd`.

### 1. Big Picture: find the contexts

```bash
claude "/ycore-ddd-big-picture docs/idea.md"
```

Answer "hobby" to the stakes question, and choose DDD-lite and the Fast path when asked: the rounds then run without a halt, and you decide the domain Hotspots in one final acceptance. Even this idea raises many questions once a user's and an operator's view meet, for example whether the line ends with a newline, which exit code a closed pipe produces, and whether colour codes may reach a pipe. Most are technical and go on under `Open for spec`; what reaches you are questions such as what "output" and "end" mean to each side. The result is `context-map.yaml`, `glossary.yaml` and `event-storming.yaml`, with the Markdown and the diagrams generated from them, in `docs/ddd`. After your acceptance the skill starts `ycore-ddd-model-review` in a fresh context; you decide its findings before it offers the Design Level.

### 2. Design Level: design the contexts

```bash
claude "/ycore-ddd-design-level"
```

It reads the Big Picture, builds the catalog of contexts with you, and writes a `design.yaml` per context with Commands, invariants and their sources. The catalog proposes a full team run or a lean note per context; for this idea a lean note is a reasonable choice. Each context that reaches `done` gets a model review as well.

### 3. Build the MVP

Start a fresh session for the build:

```bash
claude "/bmad-build build the program described in docs/idea.md with the domain model in docs/ddd"
```

`bmad-build` plans the work, implements it with tests, reviews it and commits. It never pushes. Your Hotspot decisions and the points under `Open for spec`, such as the exit code on a closed pipe, are part of its input. This is one bounded story, so it needs no ticket; a larger product would let Sofia write the tickets first, with a PRD from John and an architecture spine from Winston where needed. Afterwards the program prints `hello world` when you call it from the shell.

### 4. Model check: does the code match the model?

```bash
claude "/ycore-ddd-model-check codebase"
```

The skill first offers to write `code-map.md`, which assigns the code to the contexts; for one program that is a single row. A checker with a fresh context then holds the code against glossary, Context Map and design and writes a report to `_bmad-output/ddd-reviews/`. Each finding names the place in the code and its counterpart in the model. You decide each high and medium finding: a code fix goes back to `bmad-build`, a model update to the Design Level, an accepted deviation into `docs/ddd/accepted-deviations.md`.

### 5. Optional: extend the MVP

[`examples/hello-world/extension.md`](examples/hello-world/extension.md) lets the program greet by name. The original idea kept parameters out of scope, so the change starts in the model, not in the code:

```bash
curl -fsSL -o docs/extension.md https://raw.githubusercontent.com/y-core-engineering/bmad-ddd-module/main/examples/hello-world/extension.md
claude "/ycore-ddd-big-picture update with docs/extension.md"
claude "/ycore-ddd-design-level update the context the extension touches"
claude "/bmad-build build the change in docs/extension.md with the domain model in docs/ddd"
claude "/ycore-ddd-model-check codebase"
```

The update runs one revision round on the part the extension touches, so the new parameter, its term in the glossary and Hotspots such as an empty name, a name with spaces or a very long one are decided before anyone codes them.

To see what the model check is for, try the shortcut once: build the extension straight from `docs/extension.md` with `bmad-build` and skip the model update. The check then reports the name parameter as domain logic in the code that the model lacks, with its place in the code and where it would have to stand in the model.

## Working modes

Like BMad's own planning skills, the two workshops know three intents:

| Intent | What happens |
| --- | --- |
| create | the default: preparation, rounds, checkpoint, review |
| update | one revision round on a part you name, then checkpoint and review again |
| validate | reviewer agents critique the existing artifacts and write a report; nothing is changed |

They offer two working modes. The Coaching path runs the full interview and pauses after every round to put that round's Hotspots to you. The Fast path drafts the brief or catalog with `[ASSUMPTION]` tags and then runs the rounds, the draft artifacts and the reviewer agents without a halt, up to one final acceptance (in the Design Level one per context) in which you decide every assumption and every Hotspot at once. The Fast path skips pauses, never a decision. Both modes start by asking what is at stake (a hobby, an internal tool or a product launch) and scale their depth to it, read the project and the environment before asking, and put only domain questions to you: technical details the agents raise go on to the tickets and the architecture under `Open for spec`. With Claude Code, Hotspots come as questions with selectable options. Headless, for example in an unattended build loop, the workshops run up to the first point that needs you and stop there; the model check runs completely and returns its result as JSON.

Decisions are kept in memlogs in the domain model folder. Each skill can be customized through `bmad-customize`, for example with additional reviewer lenses (`workflow.finalize_reviewers`) or a closing step (`workflow.on_complete`).

## Continuing an interrupted run

If a workshop session ends early, for example when you cancel it during the final acceptance, nothing that was already logged is lost. You can continue in two ways.

Resume the Claude Code session itself. In the project directory, `claude --continue` reopens the last session and `claude --resume` lets you pick one from a list; in the VS Code extension, open it from the list of past conversations. Then ask it to continue where it stopped.

Or start the skill again with the same input:

```text
/ycore-ddd-big-picture docs/idea.md
```

The workshops route on the files in the domain model folder, not on the conversation. The first line of `board.md` (per context in the Design Level) holds the status: `round <N>`, `checkpoint`, `revision <N>`, `review` or `done`. A resumed `checkpoint` asks only the Hotspots that have no outcome recorded yet, then completes the artifacts that already exist instead of writing them anew. A resumed `review` runs the reviewer gate first. A round folder beyond the last finished round is a round under way; only its missing or empty contributions are assigned again. Your earlier answers are read back from the memlogs (`big-picture.memlog.md`, `design-level.memlog.md`, `<context>/design.memlog.md`).

An answer you gave in the moment before the session ended may not have reached the memlog. That Hotspot is then asked again.

## What lands where

```text
docs/ddd/                          domain_model_folder
├── workshop-brief.md              Big Picture: approved brief
├── big-picture.memlog.md          Big Picture: decisions
├── board.md                       Big Picture: the wall and its status
├── rounds/round-NN/<role>.md      Big Picture: each participant's contribution
├── event-storming.yaml            Big Picture: Actors and goals, flow, subdomains, Hotspots
├── context-map.yaml               Big Picture: contexts and edges
├── glossary.yaml                  Big Picture: terms per context
├── design-level-catalog.yaml      Design Level: contexts, depth, order, constraints
├── event-storming.md, context-map.md, ubiquitous-language.md, design-level-catalog.md, diagrams/
│                                  generated from the YAML files (Markdown and SVG), never edited by hand
├── design-level.memlog.md         Design Level: catalog decisions
├── bc01-ordering/
│   ├── board.md, rounds/, design.memlog.md
│   ├── design.yaml                Design Level: the tactical design and its gaps in the Big Picture
│   └── design.md, diagrams/       generated from design.yaml
├── code-map.md                    Model check: which path belongs to which context
├── accepted-deviations.md         Model check: deviations you accepted, with reason
└── reviews/                       reviewer gate and validation reports

_bmad-output/ddd-reviews/          review_folder
├── model-review-<slug>.md         Model review: report on the model or the planning documents
├── .review-scan-<slug>.json       Model review: what its scan counted
├── domain-model-review-<slug>.md  Model check: report with findings and decisions
└── .scope-<slug>.json             Model check: the files checked and their contexts
```

## Development

Skills live in `skills/`, one folder each, with the module record in `skills/bmod-ycore-ddd/`. BMad 7 with Toolsmith and bmad-eval is installed locally for building and is not part of the repository (`.claude/`, `_bmad/`). To set it up on a new machine:

```bash
npx skills add bmad-code-org/BMAD-METHOD/skills/core-tools --skill bmad --skill bmod-core-tools -a claude-code -y
npx skills add bmad-code-org/BMAD-METHOD/skills/toolsmith --skill '*' -a claude-code -y
```

Then ask the `bmad` skill for `setup`. The scripts in each skill have tests: `uv run --with pyyaml --with jsonschema python -m unittest discover -s scripts/tests` inside the skill folder. The model scripts (`validate.py`, `render.py`, `schema.json`, `mermaid-render.sh`) live in `skills/bmod-ycore-ddd/scripts/` and are installed by `bmad setup ycore-ddd`; their example model is `docs/domain-model-format/example`.

The diagrams in this README are rendered from their Mermaid sources in `docs/diagrams/*.mmd` to SVG. After changing a source, render it again with the module's renderer (`bash skills/bmod-ycore-ddd/scripts/mermaid-render.sh docs/diagrams`) and commit the `.mmd` together with its `.svg`.

## Licence

MIT, see [LICENSE](LICENSE). The licence covers this module. The name Y-Core and the parts of the Y-Core Method not published here are not covered by it.
