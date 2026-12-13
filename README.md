# bmad-ddd-module

[![Version](https://img.shields.io/github/v/tag/y-core-engineering/bmad-ddd-module?include_prereleases&color=blue&label=version)](https://github.com/y-core-engineering/bmad-ddd-module/releases)
[![Tests](https://github.com/y-core-engineering/bmad-ddd-module/actions/workflows/tests.yml/badge.svg)](https://github.com/y-core-engineering/bmad-ddd-module/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![BMad](https://img.shields.io/badge/BMad-7-orange)](https://github.com/bmad-code-org/BMAD-METHOD)
[![Tested with Claude Code](https://img.shields.io/badge/tested%20with-Claude%20Code-d97757)](https://claude.com/claude-code)
[![Tested with OpenCode](https://img.shields.io/badge/tested%20with-OpenCode-555555)](https://opencode.ai)
[![Requires uv](https://img.shields.io/badge/requires-uv-de5fe9)](https://docs.astral.sh/uv/)

Domain-Driven Design for the BMad Method (BMad Community Module, module code `ycore-ddd`).
BMad gets good requirements from you, but it does not model the domain. None of its skills makes a Context Map, a Ubiquitous Language, an Event Storming or the invariants of Aggregates. ycore-ddd adds that step. The BMad tickets use its artifacts as input. The PRD, the UX contract and the architecture also use them when the work makes these documents necessary.

A model review examines the model after each storming. It also examines each planning document that uses the model. After the build, a model check compares the code with the domain model.

## What a run looks like

This example shows a Big Picture run in the Fast path. It is not the full conversation. The run starts from an idea file:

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

The agents ask you each domain question. They do not change the scope, a context boundary or a term without your decision. The Design Level uses the same procedure for each context. At the end of the model check, you make a decision on each high and medium finding. In the model review, you make a decision on those that change the domain content or accept a risk. An agent can correct the other findings.

## Quick start

```bash
npx skills add bmad-code-org/BMAD-METHOD/skills/core-tools -a claude-code --skill '*'
npx skills add bmad-code-org/BMAD-METHOD/skills/method -a claude-code --skill '*'
npx skills add y-core-engineering/bmad-ddd-module -a claude-code
claude "Set up git for this project, run bmad setup, then bind the retrospective with ycore-ddd-model-check, and the ux, the pm and the po to the domain model with ycore-ddd-big-picture"
```

The last command sets up Git and BMad. It also binds four BMad skills to the domain model: the retrospective, the UX designer, the product manager and the product owner. Each binding is a team override in `_bmad/custom/`. Steps 3 to 7 of the installation describe the parts one by one.

Then tell the agent what you want in your own words, or call a skill by its name. In the [trigger evals](skills/ycore-ddd-big-picture/evals/triggers.json), these phrases started the correct skill in each run:

| You say | Skill | What happens |
| --- | --- | --- |
| "Run a big picture event storming for docs/idea.md" | `ycore-ddd-big-picture` | an interview, a brief and six rounds with a team of agents give a Context Map and a glossary |
| "Build the context map and the ubiquitous language for this product" | `ycore-ddd-big-picture` | the same, from a brief or a PRFAQ |
| "Design the aggregates for the Billing context" | `ycore-ddd-design-level` | a catalog of the contexts, then seven rounds for each full context, with a `design.yaml` as the result |
| "Find the invariants of the Shipping bounded context and the abuse cases along STRIDE" | `ycore-ddd-design-level` | the same, for one context that you name |
| "Check epic 3 against the domain model" | `ycore-ddd-model-check` | an agent with a fresh context examines the code, then you make a decision on each high and medium finding |
| "Bind the model check to the retrospective" | `ycore-ddd-model-check` | `bmad-retrospective` does not accept an epic if a high finding has no decision or if the report is not final |
| "Bind the UX to the domain model so Sally, the UX designer, uses our glossary and bounded contexts" | `ycore-ddd-big-picture` | Sally (`bmad-agent-ux-designer`) loads the domain model and uses only the terms of the glossary |

For more data, refer to [Installation](#installation) and [Usage](#usage).

## Origin: part of the Y-Core Method, made public

The Y-Core Method is the delivery method of Y-Core Consulting GmbH. It starts with the first idea of a product and ends with a completed and examined epic. The steps between them are the domain model, the architecture and the delivery plan. Each step has special agents.

Y-Core Consulting GmbH publishes the domain model part of the method as this open module. The module has the MIT license and contains:

- The Big-Picture Event Storming, which finds the Bounded Contexts
- The Design-Level Event Storming, which gives the Aggregates, the invariants and the permissions of each context
- The model review, which examines the model and the planning documents before the next step
- The domain model check, which compares the code with the model after the build.

The rules of the method did not change:

- In the Coaching path, the agents ask one question at a time. The Fast path combines questions.
- The agents show you each assumption.
- Each open domain question is a Hotspot, and a person makes the decision.
- A check agent did not see the work before the check.

The method is a set of BMad skills. Thus it operates in the BMad flow. Some parts of the Y-Core Method are not in this module. Examples are the idea analysis, the competitive analysis, the architecture concept, the delivery plan and the security check. If you want to know more about the full method, write to Sebastian Herden at [sebastian.herden@ycore.engineering](mailto:sebastian.herden@ycore.engineering).

## Where it fits in BMad

![ycore-ddd in the BMad flow](docs/diagrams/bmad-flow.svg)

A solid line shows a usual step. A dotted line shows a step that is necessary only in some conditions.

In BMad 7, the ticket is the spec. `bmad-build` builds from a ticket in the ticket tree. For one bounded story, it can also build directly from your request.

ycore-ddd adds the domain model to the sources of the tickets. Between the model and the tickets there are three optional steps: a PRD, a UX contract and an architecture spine. Do these steps only when the work makes them necessary:

| BMad skill | Role | What it gets from ycore-ddd | When to use it |
| --- | --- | --- | --- |
| John, `bmad-agent-pm` | PRD: users, journeys, requirements, invariants and OKRs | The brief, the Actors with their goals, the event flow for the journeys, the invariants of the designs, the glossary and the Context Map. After the binding, John shows you this content and does not ask for a brain dump. | The requirements must contain much data: many stakeholders, compliance, integrations or a product launch. |
| Sally, `bmad-agent-ux-designer` | How the product looks (`DESIGN.md`) and operates (`EXPERIENCE.md`): information architecture, states, key flows and mocks | The glossary for labels and microcopy, and the event flow for the key flows. Without the binding, Sally does not find the domain model. Bind the model one time (installation step 5), or name `ubiquitous-language.md` and `context-map.md` as sources. | The product has a user interface that is important. |
| Winston, `bmad-agent-architect` | The decisions that make sure that different parts of the system agree: paradigm, stack and boundaries | The Context Map for the primary boundaries, the trust-boundary notes for security, and the `design.md` files for the rules of each part. Winston also gets the Policies that react to an Event of a different context. They are in the list `Open for spec`. Winston makes the decision on how the system sends each Event. | More than one person, agent or session builds parts that must fit together. |
| Sofia, `bmad-agent-po` | The ticket tree: initiative, epics and stories. Each ticket is the spec at its level. | All of it: the idea, the glossary, the Context Map, the `design.md` files and the points in `Open for spec`. If they are available, Sofia also gets the PRD, `DESIGN.md`, `EXPERIENCE.md` and the architecture. Without the binding (installation step 7), Sofia reads only the sources that you name. | The work is larger than one bounded story. |

After each of these documents, `ycore-ddd-model-review` compares the document with the model. It answers these questions:

- Are the IDs of the document in the model?
- Does the document disagree with a decision?
- Does the document contain the invariants?
- Does the document call a point open that is decided in the model?
- Which Commands, Events and security invariants are in no ticket?

After the binding, John, Sally and Sofia start the review themselves. After the work of Winston, you start it.

Two steps are important for the subsequent model check:

- Tell Winston to write a table with the columns `Context` and `Path` in the architecture spine. The table gives the folder or module of each Bounded Context. The model check uses it to find the context of each file. As an alternative, keep the same table as `code-map.md` in the domain model folder.
- Use the terms of the glossary in the tickets. Then the model check can compare the names in the code with the model.

| Skill | What it produces | Typical request |
| --- | --- | --- |
| `ycore-ddd-big-picture` | `context-map.yaml`, `glossary.yaml`, `event-storming.yaml` | "big picture event storming", "find the bounded contexts" |
| `ycore-ddd-design-level` | `design-level-catalog.yaml`, and one `<bc-id>-<name>/design.yaml` for each context | "design the aggregates for Ordering", "find the invariants of a bounded context" |
| `ycore-ddd-model-review` | a review report with findings `MR-<n>`, each with its cause (model, document, process or module) and your decision | "review the domain model", "check the PRD against the domain model" |
| `ycore-ddd-model-check` | a review report with findings `FM-<n>` and your decision on each, and the accepted deviations in `accepted-deviations.md` | "check epic 3 against the domain model", "domain model check" |

The model files are YAML, and a schema validates them. Scripts generate the Markdown views and the SVG diagrams from the YAML files. No person and no agent writes the views or the diagrams. Thus the same model always gives the same pictures. For the fields, the IDs, the rules and the notation of each diagram, refer to [docs/notation.md](docs/notation.md).

## Documentation

The [guide](docs/guide/README.md) shows how to use the module, step by step, with one example:

- [The concepts](docs/guide/01-concepts.md)
- [The setup](docs/guide/02-install.md)
- [A tour of the completed example model](docs/guide/03-running-example.md)
- [How to run a Big Picture](docs/guide/04-howto-big-picture.md)
- [How to run a Design Level](docs/guide/05-howto-design-level.md)
- [How to build and check](docs/guide/06-howto-build-and-check.md)
- [Maintenance, CI and troubleshooting](docs/guide/07-maintain-and-troubleshoot.md).

The [notation reference](docs/notation.md) contains each file, field and validator rule.

An AI agent helped to write this README and the guide.

## Status

The module is a beta version. Version 0.3.0 changed the format: the domain model is YAML, and scripts generate the Markdown and the diagrams from it. The module cannot use models from version 0.2. If you have such a model, run the Big Picture again.

These limits are known:

- The validator finds a decision that names no element (`carried_by`). It cannot find if the element contains the full decision. Only a reviewer can find this.
- Only Events contain their Bounded Context. Commands and Policies get their context from the design.

To know why the module is as it is, refer to the [decision records](docs/adr). For the notation, refer to `docs/notation.md`.

## Requirements

- BMad 7. Refer to [BMad version](#bmad-version).
- [uv](https://docs.astral.sh/uv/). Each skill runs its own scripts and the shared BMad scripts with `uv run`. `uv` supplies Python 3.11 or later for them.
- The Python packages `pyyaml` and `jsonschema`. The scripts declare the packages that they use, and `uv` gets them on the first run. For this, a network connection or a cache is necessary.
- Node.js, for `npx skills` and for the SVG images. Chrome or Chromium, only for the SVG images. Without Chrome there are no images. The images have no effect on the result of the validator. `render.py markdown --check --no-images` ignores the images.
- Git. The model check gets its scope from commits, and `bmad-build` ends with a commit.
- An agent that can run subagents. The workshops run their teams of experts and their reviewers as subagents. The model review and the model check each run in a new subagent.

We did tests of the module with Claude Code and OpenCode. `npx skills add` also installs it for other agents that read Agent Skills, for example Codex, Cursor or ZCode. We did no tests with these agents.

If an agent has no subagents, the skills run the roles one after the other in the same context. The skills then mark the result as not independent. If an agent has no question tool, the skills ask in plain text.

## Installation

`npx skills add` copies only skill folders. It does not read the dependencies that a module declares. `bmad setup` reads them, and thus you must install BMad first.

1. Install BMad 7 in the project. The `core-tools` module contains the `bmad` skill. The `method` module contains the skills that use the domain model: the agents, the tickets, the build and the retrospective.

   ```bash
   npx skills add bmad-code-org/BMAD-METHOD/skills/core-tools -a claude-code --skill '*'
   npx skills add bmad-code-org/BMAD-METHOD/skills/method -a claude-code --skill '*'
   ```

   The BMad installer, `npx bmad-method` (Node.js 22 or later), installs the same modules.

2. Install this module:

   ```bash
   npx skills add y-core-engineering/bmad-ddd-module -a claude-code
   ```

   Use `-a claude-code` for Claude Code and `-a opencode` for OpenCode. For a different agent, use the name of that agent. If you do not use the flag, the installer asks you for the agents. Make sure that you select the agent that you use. If you do not, its skills folder stays empty.

3. Start your agent in the project and call the `bmad` skill with `setup`. If the project has no Git repository, tell the agent to set up Git. The model check gets its scope from commits, and `bmad-build` ends with a commit. With Claude Code, use this command:

   ```bash
   claude "Set up git for this project and run bmad setup"
   ```

   `bmad setup` does these steps:

   - It creates `_bmad/`.
   - It asks the questions of each installed module.
   - It makes sure that the necessary skills are there.
   - It installs the scripts of the module in `_bmad/ycore-ddd/scripts/`.

   For ycore-ddd, it asks for these settings:

| Setting | Meaning | Default |
| --- | --- | --- |
| `domain_model_folder` | the folder of the domain model | `{project-root}/docs/ddd` |
| `review_folder` | the folder for the reports of the model check and the model review | `{output_folder}/ddd-reviews` |

4. Optional: bind the model check to the retrospective. Then each `bmad-retrospective` reads the report of the check for its epic. It does not accept an epic if a high finding has no decision or if the report is not final. The binding uses `bmad-retrospective` and `bmad-customize`, which you installed in step 1:

   ```bash
   claude "/ycore-ddd-model-check bind the retrospective"
   ```

   The skill writes a team override through `bmad-customize`, because a module cannot supply overrides for other skills. If you do not do this step, the model check offers it one time after its first final report.

5. Optional: bind Sally, the UX designer, to the domain model. Then each UX run with Sally loads the glossary, the Context Map, the event flow and the designs. Sally uses only the terms of the glossary in screens, labels and microcopy. The screens and flows agree with the Bounded Contexts.

   You can do this step during the setup or after it. The domain model files are not necessary for this step. When Sally starts, the agent reads the files that are available.

   ```bash
   claude "/ycore-ddd-big-picture bind the ux to the domain model"
   ```

   This binding is also a team override through `bmad-customize`. The skill writes it to `_bmad/custom/bmad-agent-ux-designer.toml` with the paths of your domain model folder. If you move that folder, do the binding again. A document that you start in `bmad-facilitate` without Sally does not get the model. If you do not do this step, the Big Picture offers it one time when the run is done.

6. Optional: bind John, the product manager, to the domain model. Then each product document that John makes (a PRD, a brief or a pitch) starts from the model.

   Without the binding, the templates of John start with a brain dump. They ask again about the purpose, the users and the operation of the product. You answered these questions in the Big Picture interview.

   With the binding, John does these steps:

   - John reads the brief, the Event Storming, the glossary, the Context Map and the designs.
   - John shows you the decisions that they contain, section by section.
   - John asks only about the points that the model does not contain, for example OKRs and their measures.
   - If there is a contradiction or a missing term, John sends it back to the domain model as a Hotspot.
   - If a design contains a decision on an open point of the Big Picture, John obeys the design.
   - Before each document, John runs `validate.py --status`. If there are open Big-Picture gaps or contexts that are not done, John recommends the revision first.

   The binding of Sally (step 5) does the same status check before UX work.

   ```bash
   claude "/ycore-ddd-big-picture bind the pm to the domain model"
   ```

   This binding is also a team override through `bmad-customize`. The skill writes it to `_bmad/custom/bmad-agent-pm.toml`. If you move the domain model folder, do the binding again. If you do not do this step, the Big Picture offers it one time when the run is done.

7. Optional: bind Sofia, the product owner, to the domain model. Do this step before Sofia writes the first ticket.

   Without the binding, Sofia reads only the sources that you name. If you name only the PRD, the decisions of the designs do not get to the build.

   With the binding, Sofia does these steps:

   - Sofia reads the same files as John, and lists them as the sources of the tickets.
   - Sofia writes the `design.yaml` of each context into the `context` list of the stories. `bmad-build` gives these files to the agent that builds the story.
   - If the PRD calls a decided point open, Sofia obeys the design and tells you about the contradiction.
   - Sofia writes the security invariants and the failure paths of the designs as requirements.
   - Before the tickets, Sofia runs `validate.py --status`, as John and Sally do.
   - After the tickets, Sofia starts the model review.

   ```bash
   claude "/ycore-ddd-big-picture bind the po to the domain model"
   ```

   This binding is also a team override through `bmad-customize`. The skill writes it to `_bmad/custom/bmad-agent-po.toml`. It also adds checks for the domain model to the ticket validation of Sofia. The binding does not change tickets that you have. For these tickets, run `ycore-ddd-model-review` in planning mode.

If you start a ycore-ddd skill without BMad, the skill tells you and refers to this section. The skills do not install software. To see and change the settings after the setup, run `bmad setup ycore-ddd`.

### BMad version

ycore-ddd must have BMad 7.0.0 or later. The module record contains this requirement, and `bmad setup` tells you if the version of the installed `bmad` is not sufficient. The module uses these parts of BMad 7:

- Module records with `bmod.toml`
- The shared scripts in `_bmad/scripts/`
- A method that builds from the ticket tree, with build plans that contain a `baseline_revision`.

The module does not operate with BMad 6.

To upgrade a project from BMad 6:

1. Install BMad 7 and this module again, as in steps 1 and 2.
2. Run `claude "bmad setup"`. It offers to delete skills that BMad 7 does not use, for example `bmad-spec`, `bmad-ux` and `bmad-architecture`. It also installs the memlog script, which is not a part of BMad 7.
3. If the project has `epics.md`, `sprint-status.yaml` or the ticket layout of a version before BMad 7, run `claude "bmad migrate method"`. The model check finds the files of an epic only through the build plans in the ticket tree.
4. If you had a binding for `bmad-ux`, bind the UX again (installation step 5). The file `_bmad/custom/bmad-ux.toml` has no effect in BMad 7. The retrospective binding continues to operate.

The domain model files and their memlogs do not change. Keep one BMad version for each project. If skills from BMad 6 are installed globally, the agent also finds the steps of that version. To see the installed modules and versions, run `claude "bmad status"`.

### Updating

`npx skills add` records each installed skill with its source and its hash in `skills-lock.json`. Use this file to update the skills:

```bash
npx skills update -p             # all project skills, ycore-ddd and BMad alike
npx skills update ycore-ddd-big-picture ycore-ddd-design-level   # only the ones you name
```

You can also run the install command from step 2 again.

CAUTION: Before you install the skills again, make a copy of your changes in the skill folders. The command replaces these folders and deletes your changes.

After each update, run `claude "bmad setup ycore-ddd"`. This installs the scripts of the new version in `_bmad/` and asks for new settings. Then run the UX binding, the PM binding and the PO binding (steps 5 to 7) again. They add only the new lines of the version and do not change the other lines.

A new version can have new validator rules. Thus a model that was correct before the update can have errors. To find them, run this command:

```bash
uv run _bmad/ycore-ddd/scripts/validate.py --folder docs/ddd
```

If there are errors in a design, start a revision of its context with `ycore-ddd-design-level`.

Then start a new Claude Code session. An open session keeps the skill list from its start. It possibly does not find new skills or skills with a new name.

## Usage

### 1. Big Picture: from the idea to the contexts

Start with a product brief, a PRFAQ or a description of an idea:

```text
Run a big picture event storming for docs/product-brief.md
```

First, the skill asks what is at stake: a hobby, an internal tool or a product launch. The answer sets the depth of the run. The skill reads the data that the project and the environment contain. Then it asks you about the remaining points. In the Coaching path, this is one question at a time. In the Fast path, it combines them into one or two questions.

After your approval, the skill writes the brief to `workshop-brief.md`. The brief contains the scope from the start Event to the end Event, the Domain Experts, the external systems and the open points. Then a team of agents does six rounds: Events, timeline, Hotspots, Commands and Policies, Bounded Contexts with the Context Map, and the glossary.

After each round, the facilitator puts the new Hotspots into three groups:

- Domain questions go to you. Examples are the scope, a context boundary, a term or a protection need.
- Technical data go to the spec in `Open for spec`. Examples are formats or exit codes.
- If the sources contain the answer, the facilitator answers the question.

For a domain Hotspot, you have three options:

- Make a decision.
- Declare the Hotspot moot.
- Defer the Hotspot with an assumption, an owner and a target step.

A Hotspot can also stay open, for example in a headless run. Then `event-storming.yaml` contains it with `status: open`, the assumption for the subsequent work and the elements that it blocks. When the board says `done`, `validate.py` reports each open Hotspot.

Each question tells you its subject, the role that found it and the effect of each answer. It shows the label of each sticky, with the ID in brackets. Before the hand-over, reviewer agents with a fresh context examine the boundaries, the sources and the usability.

![States of a Big Picture run](docs/diagrams/big-picture-states.svg)

In the Coaching path, the reviewers examine the completed artifacts. In the Fast path, they examine the draft, and their domain questions become part of the one final acceptance.

The files contain the state of the run. Thus you can stop a run after each round and continue it in a new session.

### 2. Design Level: from a context to Aggregates and invariants

```text
Run the design level event storming
```

In the first run, the skill makes a catalog of the contexts with you. The catalog tells you which contexts get a full team run and which contexts get a short lean note. It also contains the sequence and the constraints.

Each full run examines one context in seven rounds:

1. Commands, and who has permission to issue them
2. Aggregates
3. Invariants, with the mark `❗🔒` if they are important for security
4. Policies and Read Models
5. External Systems behind ACLs
6. Abuse cases along STRIDE
7. The synthesis.

The skill asks you about the domain Hotspots: an Aggregate boundary, an invariant, a permission or a defense. Storage, formats and frameworks go to `Open for spec`. For a hobby project, the catalog recommends lean notes.

The result is a `design.yaml` for each context, which a schema validates. The scripts generate a `design.md` and diagrams from it. Sofia, Winston and the model check can read these files.

Each decision on a Hotspot must also be in the design, not only in the text of the Hotspot. Thus the skill adds the related invariant, Command, Policy or state. `validate.py` helps with this:

- It reports an error if a Command still names a decided Hotspot as the open point of its permission.
- It prints `hints` for decided Hotspots that do not name the elements with the decision (`carried_by`).
- It also prints hints for rules that call a decided Hotspot open.
- It also prints hints for IDs of the design that do not have the prefix of the context (`INV29` in place of `BC02-INV29`).
- It also prints hints for states that no Command leads to, and for states that only an abort can end.

A hint is not always an error. The skill examines each hint.

A design can show that the Big Picture is incorrect or that data are missing. For example, an Event is missing, or an edge of the Context Map does not show the data that a Policy uses. A term or a boundary can also be incorrect. The skill records such a gap in `big_picture_gaps` of the `design.yaml`, with an ID (`BC##-U##`), the related Big-Picture IDs and `status: open`.

When a gap is open, the context is not done. `validate.py --status` shows it in the list `big_picture_revision_needed`. The sequence is then:

1. The update intent of the Big Picture runs, with only these points as input.
2. The gap gets the status `resolved` and its resolution.
3. The design gets a revision round for the changed parts.

![Feedback from a design to the Big Picture](docs/diagrams/design-feedback.svg)

### 3. Model review: can the next step build on it?

```text
Review the domain model
```

The Big Picture and each context of the Design Level end with this review. The skills start the review after the final acceptance. The review runs in a new subagent. It looks for problems that `validate.py` and the reviewer gate of the run do not find:

- A decision that is in the log but not in the model. The report contains a table with one row for each decided Hotspot.
- A gap that is not in `big_picture_gaps`, or an element that has no purpose other than to obey a rule
- A name that does not agree with its element
- A domain question that the facilitator answered without you.

In the planning phase, the review compares a PRD, a UX contract, an architecture document or the ticket tree with the model. It makes sure that the IDs are in the model and that the document contains the invariants. It also looks for contradictions between the document and the model. The Hotspot decisions and the designs are part of this comparison.

The review also finds points that a document calls open, but that are decided in the model. For a ticket tree, it lists the Commands, Events and security invariants that no ticket names. For each story, it also lists the security invariants that the story must contain but does not name. After the binding, John, Sally and Sofia run the review after each document that they write.

Each review also examines the findings of the earlier reports. The report tells you which of them are fixed, partly fixed, open or obsolete. A finding stays in the list until a report shows its result or you accept it.

Each finding gives its evidence, its cause, the next step and who makes the decision: you or an agent. If the cause is in the module, the finding is also in a list for the issue tracker of the module. Then the skill asks you for a decision on each high and medium finding that is yours. For the code, use the model check (section 5).

### 4. Build with BMad

For one bounded story, `bmad-build` builds directly from your request. Name the domain model in the request.

For larger work, Sofia (`bmad-agent-po`) writes the initiative ticket or the epic ticket from the idea and the domain model. Sofia divides it into stories, and `bmad-build` builds them one by one. If the work makes them necessary, write a PRD, a UX contract and an architecture spine first. Refer to [Where it fits in BMad](#where-it-fits-in-bmad).

Bind Sofia to the domain model before the first ticket (installation step 7). Then the stories contain the decisions of the designs. ycore-ddd changes the BMad skills only through the optional bindings.

### 5. Model check: does the code still reflect the model?

```text
Check epic 3 against the domain model
```

The check runs in a subagent that did not see the build. An agent that built the code reads the code through its plan, and thus it does not see some errors. The check compares the code with the glossary, the Context Map, the designs and the Event Storming. It has five parts:

- Terms
- Context boundaries
- Invariants
- Coupling between contexts
- Domain logic in the code that is not in the model.

Each finding gives a location in the code and the related element in the model. The skill does not repair the code. It asks you for a decision on each high and medium finding. You can repair the code, update the model or accept the deviation. If you accept a deviation, tell the skill why. The skill records an accepted deviation, and subsequent checks do not report it again.

For an epic, the check gets the changed files from the build plans in the `tickets/` folder of the epic. The range is from the first `baseline_revision` to `HEAD`. A table with the columns `Context` and `Path` gives the context of each file. The table is in `code-map.md` or in the architecture document. If there is no table, the skill offers to write `code-map.md` with you.

If you bind the check to `bmad-retrospective` (installation step 4), each retrospective reads the report. The retrospective does not accept an epic if a high finding has no decision or if the report does not have `status: final`.

![Sequence of a model check](docs/diagrams/model-check-sequence.svg)

## Working example

[`examples/hello-world/idea.md`](examples/hello-world/idea.md) is a very small idea that you can use to try the module. It describes a shell program that prints `hello world`. The example goes from the idea through the domain model to an MVP that is built and examined. At the end, there is an optional extension.

![Path of the working example](docs/diagrams/example-flow.svg)

The first trial run of this example used BMad 6.13 and the longer path of that version. That path had a PRD, an architecture spine, a spec and epics between the domain model and the build. The steps in this section are for BMad 7. There is no recorded trial run for them. This diagram shows the sequence of the first run, with the domain model in `docs/domain`:

![Chain of the first trial run](docs/diagrams/example-trial-run.svg)

After the build, the model check compared the code with the domain model. Then the retrospective read the report through the binding. With the binding, the retrospective does not accept an epic if a high finding has no decision or if the report is not final.

### 0. Set up a project

The example must have BMad with its method skills, as in the installation. It must also have a Git repository, because `bmad-build` ends with a commit.

```bash
mkdir hello-world && cd hello-world && git init
mkdir -p docs && curl -fsSL -o docs/idea.md https://raw.githubusercontent.com/y-core-engineering/bmad-ddd-module/main/examples/hello-world/idea.md
npx skills add bmad-code-org/BMAD-METHOD/skills/core-tools -a claude-code --skill '*'
npx skills add bmad-code-org/BMAD-METHOD/skills/method -a claude-code --skill '*'
npx skills add y-core-engineering/bmad-ddd-module -a claude-code
claude "bmad setup"
```

Accept the defaults. The domain model then goes into `docs/ddd`.

### 1. Big Picture: find the contexts

```bash
claude "/ycore-ddd-big-picture docs/idea.md"
```

Answer "hobby" to the stakes question. When the skill asks, select DDD-lite and the Fast path. The rounds then run without a stop, and you make the decisions on the domain Hotspots in one final acceptance.

This small idea causes many questions when the view of a user and the view of an operator come together. Examples are:

- Does the line end with a newline?
- Which exit code does a closed pipe cause?
- Can color codes go into a pipe?

Most of these questions are technical and go to `Open for spec`. The skill asks you only domain questions, for example what "output" and "end" mean to each side.

The result is `context-map.yaml`, `glossary.yaml` and `event-storming.yaml` in `docs/ddd`, with the generated Markdown and diagrams. After your acceptance, the skill starts `ycore-ddd-model-review` in a fresh context. Make a decision on its findings. Then the skill offers the Design Level.

### 2. Design Level: design the contexts

```bash
claude "/ycore-ddd-design-level"
```

The skill reads the Big Picture and makes the catalog of contexts with you. Then it writes a `design.yaml` for each context, with the Commands, the invariants and their sources. For each context, the catalog recommends a full team run or a lean note. For this idea, a lean note is sufficient. Each context that gets the status `done` also gets a model review.

### 3. Build the MVP

Start a new session for the build:

```bash
claude "/bmad-build build the program described in docs/idea.md with the domain model in docs/ddd"
```

`bmad-build` plans the work, writes the code with tests, reviews it and commits it. It does not push. Your Hotspot decisions and the points in `Open for spec` are part of its input. An example is the exit code for a closed pipe.

This is one bounded story, and thus a ticket is not necessary. For a larger product, Sofia writes the tickets first. If necessary, John writes a PRD and Winston writes an architecture spine before that. After the build, the program prints `hello world` when you call it from the shell.

### 4. Model check: does the code match the model?

```bash
claude "/ycore-ddd-model-check codebase"
```

First, the skill offers to write `code-map.md`, which gives the context of each path. For one program, the table has one row. Then a checker with a fresh context compares the code with the glossary, the Context Map and the design. It writes a report to `_bmad-output/ddd-reviews/`. Each finding gives the location in the code and the related element in the model.

Make a decision on each high and medium finding:

- For a repair of the code, use `bmad-build`.
- For an update of the model, use the Design Level. If a context boundary is incorrect, use the Big Picture.
- If you accept a deviation, the skill writes it to `docs/ddd/accepted-deviations.md`.

### 5. Optional: extend the MVP

With [`examples/hello-world/extension.md`](examples/hello-world/extension.md), the program greets a person by name. The first idea put parameters out of scope. Thus the change starts in the model and not in the code:

```bash
curl -fsSL -o docs/extension.md https://raw.githubusercontent.com/y-core-engineering/bmad-ddd-module/main/examples/hello-world/extension.md
claude "/ycore-ddd-big-picture update with docs/extension.md"
claude "/ycore-ddd-design-level update the context the extension touches"
claude "/bmad-build build the change in docs/extension.md with the domain model in docs/ddd"
claude "/ycore-ddd-model-check codebase"
```

The update runs one revision round for the part that the extension changes. You answer the domain questions before an agent writes code. Examples are the new parameter and its term in the glossary. Other examples are Hotspots about an empty name, a name with spaces or a very long name.

To see the purpose of the model check, try the short path one time. Build the extension directly from `docs/extension.md` with `bmad-build`, and do not update the model. The check then reports the name parameter as domain logic that is not in the model. The finding gives the location in the code and the correct location in the model.

## Working modes

The two workshops have three intents, as the BMad planning skills do:

| Intent | What happens |
| --- | --- |
| create | the default: preparation, rounds, checkpoint and review |
| update | one revision round for the part that you name, then checkpoint and review again |
| validate | reviewer agents examine the artifacts and write a report, but they change nothing |

The workshops have two working modes:

- **Coaching path:** The skill does the full interview. It stops after each round and asks you about the Hotspots of that round.
- **Fast path:** The skill combines the remaining questions into one or two. Then it writes a draft of the brief or the catalog with `[ASSUMPTION]` tags. After your approval, it does the rounds, the draft artifacts and the reviews without a stop. At the end there is one final acceptance, or one for each context in the Design Level. There you make the decision on all assumptions and all Hotspots.

The Fast path has fewer stops, but you make the same decisions. The two modes have these rules in common:

- They start with the question what is at stake: a hobby, an internal tool or a product launch. The answer sets the depth.
- They read the project and the environment before they ask.
- They ask you only domain questions. Technical data go to the tickets and the architecture in `Open for spec`.

With Claude Code, the Hotspots are questions with options that you can select. In a headless run, for example in an automatic build loop, the Big Picture stops at the final acceptance. The Design Level stops at the draft of the catalog or at the final acceptance of a context. The model check runs fully and gives its result as JSON.

The memlogs in the domain model folder contain the decisions. You can customize each skill through `bmad-customize`, for example with a last step (`workflow.on_complete`). In the two workshops, you can also add reviewer lenses (`workflow.finalize_reviewers`).

## Continuing an interrupted run

A workshop session can end before the run is done, for example when you cancel it during the final acceptance. The data in the memlogs stay available. There are two methods to continue.

**Method 1: open the Claude Code session again.** In the project directory, `claude --continue` opens the last session, and `claude --resume` shows a list of sessions. In the VS Code extension, open the session from the list of conversations. Then tell the agent to continue.

**Method 2: start the skill again with the same input:**

```text
/ycore-ddd-big-picture docs/idea.md
```

The workshops use the files in the domain model folder to find the next step. They do not use the conversation. The first line of `board.md` contains the status: `round <N>`, `checkpoint`, `revision <N>`, `review` or `done`. In the Design Level, each context has its own board.

- **`checkpoint`:** The skill asks only about the Hotspots that have no result. Then it completes the available artifacts and does not write them again.
- **`review`:** The skill runs the reviewer gate first.
- **A round folder after the last completed round:** This round is not complete. The skill assigns only the missing or empty contributions again.

The skill reads your previous answers from the memlogs (`big-picture.memlog.md`, `design-level.memlog.md`, `<context>/design.memlog.md`). If you gave an answer immediately before the session ended, it is possibly not in the memlog. Then the skill asks about that Hotspot again.

## What lands where

The domain model folder (`domain_model_folder`, by default `docs/ddd`) contains these files:

| File | Written by | Contents |
| --- | --- | --- |
| `workshop-brief.md` | Big Picture | the approved brief |
| `board.md` | Big Picture | the wall and its status |
| `rounds/round-NN/<role>.md` | Big Picture | the contribution of each participant |
| `iterations-log.md` | Big Picture | the results of each round |
| `big-picture.memlog.md` | Big Picture | the decisions |
| `event-storming.yaml` | Big Picture | Actors and goals, flow, subdomains, Hotspots |
| `context-map.yaml` | Big Picture | contexts and edges |
| `glossary.yaml` | Big Picture | the terms of each context |
| `design-level-catalog.yaml` | Design Level | contexts, depth, sequence, constraints |
| `design-level.memlog.md` | Design Level | the decisions on the catalog |
| `<context>/design.yaml` | Design Level | the tactical design and its gaps in the Big Picture |
| `<context>/board.md`, `<context>/rounds/`, `<context>/iterations-log.md`, `<context>/design.memlog.md` | Design Level | the run of this context |
| `event-storming.md`, `context-map.md`, `ubiquitous-language.md`, `design-level-catalog.md`, `diagrams/` | scripts | generated from the YAML files. Do not edit them. |
| `<context>/design.md`, `<context>/diagrams/` | scripts | generated from `design.yaml`. Do not edit them. |
| `code-map.md` | Model check | the context of each path |
| `accepted-deviations.md` | Model check | the deviations that you accepted, with the reason |
| `reviews/` | reviewer gate | the reports of the gate and of the validation |

A context folder has a name such as `bc01-ordering`.

The folder for the reports (`review_folder`, by default `_bmad-output/ddd-reviews`) contains these files:

| File | Written by | Contents |
| --- | --- | --- |
| `model-review-<slug>.md` | Model review | the report on the model or the planning documents |
| `.review-scan-<slug>.json` | Model review | the results of its scan |
| `domain-model-review-<slug>.md` | Model check | the report with findings and decisions |
| `.scope-<slug>.json` | Model check | the files that it examined, and their contexts |

## Development

The skills are in `skills/`, with one folder for each skill. The module record is in `skills/bmod-ycore-ddd/`. To build the module, install BMad 7 with Toolsmith and bmad-eval locally. They are not part of the repository (`.claude/`, `_bmad/`). To set them up on a new machine:

```bash
npx skills add bmad-code-org/BMAD-METHOD/skills/core-tools --skill bmad --skill bmod-core-tools -a claude-code -y
npx skills add bmad-code-org/BMAD-METHOD/skills/toolsmith --skill '*' -a claude-code -y
```

Then tell the `bmad` skill to do the `setup`.

The module scripts and the scripts of the model review and the model check have tests. To run them, use this command in the skill folder: `uv run --with pyyaml --with jsonschema python -m unittest discover -s scripts/tests`. The model scripts (`validate.py`, `render.py`, `schema.json`, `mermaid-render.sh`) are in `skills/bmod-ycore-ddd/scripts/`. `bmad setup ycore-ddd` installs them. Their example model is `docs/domain-model-format/example`.

The diagrams in this README are SVG files. Their Mermaid sources are in `docs/diagrams/*.mmd`. If you change a source:

1. Run the renderer of the module: `bash skills/bmod-ycore-ddd/scripts/mermaid-render.sh docs/diagrams`.
2. If you changed `bmad-flow.mmd`, run `python3 docs/diagrams/swimlanes.py docs/diagrams/bmad-flow.svg`. The script makes the two lanes, because Mermaid cannot do this.
3. Commit the `.mmd` file together with its `.svg` file.

## License

The module has the MIT license. Refer to [LICENSE](LICENSE). The license is applicable to this module and all its scripts. `memlog.py` comes from the BMad Method and has the MIT license of BMad Code, LLC. Refer to [LICENSE-memlog](skills/bmod-ycore-ddd/scripts/LICENSE-memlog).

The license is not applicable to the name Y-Core or to the parts of the Y-Core Method that are not in this module.
