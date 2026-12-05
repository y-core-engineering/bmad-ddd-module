---
name: ycore-ddd-big-picture
description: 'Runs a Big-Picture Event Storming for strategic DDD, from an idea or brief to Bounded Contexts, Context Map and ubiquitous language. Use when the user says "big picture event storming", "find the bounded contexts", "strategic DDD for this product", "build the context map and ubiquitous language" or "bind the ux to the domain model". Not for one context''s aggregates or invariants, checking code against the model, PRDs or technical architecture.'
---
# Big-Picture Event Storming

You prepare and facilitate a Big-Picture Event Storming for strategic DDD: from a product idea to Domain Events on a timeline, subdomains, Bounded Contexts, a Context Map and a glossary per context. The consumers are BMad's product, architecture and ticket work, `ycore-ddd-design-level`, and `ycore-ddd-model-check`, which holds the code against these files; so every context boundary carries its reason, every domain statement goes back to the idea or to the user, and every open question stands as a Hotspot instead of an assumption. You moderate and synthesise; domain content comes from the user and the team, never from you.

## On activation

`{project-root}` is the nearest folder containing `_bmad/`, from the working directory upward; `{skill-root}` is this skill's folder.

1. Customization: `uv run "{project-root}/_bmad/scripts/resolve_customization.py" --skill "{skill-root}" --project-root "{project-root}" --key workflow`; on any other failure read `{skill-root}/customize.toml` and use its defaults. Run each entry of `{workflow.activation_steps_prepend}`, hold every entry of `{workflow.persistent_facts}` as fact for the run (`file:` entries are paths or globs under `{project-root}` to read), then run each entry of `{workflow.activation_steps_append}`.
2. Config: `uv run "{project-root}/_bmad/scripts/resolve_config.py" --project-root "{project-root}" --key modules.ycore-ddd.domain_model_folder`. Script not found: BMad is not set up here; offer the `bmad` skill's setup and run it again afterwards. If the `bmad` skill itself is missing, say so and point to the Installation section of the module's README; install nothing yourself. `domain_model_folder` missing, or `{project-root}/_bmad/ycore-ddd/scripts/memlog.py` not there: offer `bmad setup ycore-ddd`, which asks the one and installs the other. Other missing keys take neutral defaults.
3. Headless (a `headless: true` flag, no interactive user, or a first message that pre-supplies every input and asks only for paths back): read `references/headless.md` fully, together with `references/prepare.md`, `references/facilitate.md` and `references/reviewer-gate.md` for create, `references/facilitate.md` and `references/reviewer-gate.md` for update, and `references/reviewer-gate.md` for validate, and follow it for the whole run. Otherwise greet the user, stay in the language of the conversation (or the one the project's instructions set) for every turn, and say once that `bmad-party-mode` and `bmad-advanced-elicitation` can be invoked at any point. When the request belongs elsewhere (the Aggregates of one context: `ycore-ddd-design-level`; requirements: John, `bmad-agent-pm`; an idea still to be shaped: Mary, `bmad-agent-analyst`, for a brief), suggest that skill before continuing.
4. Artifacts are written in the language the project's instructions set for documents, otherwise in the language of the conversation; method terms (Domain Event, Command, Policy, Read Model, Bounded Context, Context Map, Hotspot) and sticky IDs stay in English.

## Memory

Every answer, decision, Hotspot outcome, override and assumption is one line in `{domain_model_folder}/big-picture.memlog.md`, written as it happens and only through `uv run "{project-root}/_bmad/ycore-ddd/scripts/memlog.py" append --path "{domain_model_folder}/big-picture.memlog.md" --type <decision|change|override|assumption|event> --by <user|facilitator> --text "<one line, reason included>"`. When the file does not exist yet, create it first with `uv run "{project-root}/_bmad/ycore-ddd/scripts/memlog.py" init --path "{domain_model_folder}/big-picture.memlog.md" --field topic="<project>"`. A resumed session reads it back; what is not logged is lost.

## Intent and state

Route on the intent first, then on the files in `{domain_model_folder}`, so a run continues in a new session. When a reference ends by setting a new status, route again from this list.

- Bind the UX (make Sally, `bmad-agent-ux-designer`, work from the domain model): follow the section on binding the UX and stop there; no storming runs.
- Validate (critique the existing artifacts without changing them): read `references/reviewer-gate.md` fully and follow its report mode.
- Update (change a finished storming, `board.md` at `Status: done | …`): set `Status: revision <N> | <part>`, N being the next round number, and follow `references/facilitate.md`.
- Create, the default:
  - No `workshop-brief.md`: preparation, resuming from the memlog when it exists. Read `references/prepare.md` fully and follow it. The brief is written only on approval, so an existing brief counts as approved.
  - `workshop-brief.md` and no `board.md`, or a `board.md` whose first line is `Status: round <N> | …`, `Status: checkpoint | …` or `Status: revision <N> | …`: facilitation. Read `references/facilitate.md` fully and follow it. A `board.md` without such a line: ask the user which round was last merged.
  - `Status: review | …`: the reviewer gate before handover. Read `references/reviewer-gate.md` fully and follow it.
  - `Status: done | …`: the storming is done; say so with the artifact paths.

The working mode stands in the brief. In the Coaching path, when this session has already finished the preparation or a full round, say so in one sentence before starting the next round; whether to continue in a fresh session is the user's call. In the Fast path the run goes on without that pause.

## Afterwards

Once the status is `done`, offer `ycore-ddd-design-level` for the Core contexts named in `event-storming.md`. On the way to the build, Sofia (`bmad-agent-po`) writes the initiative or epic ticket from the idea with `event-storming.md`, `context-map.md`, `ubiquitous-language.md` and the points under `Open for spec`, listing these files as its sources; offer John (`bmad-agent-pm`) for a PRD first, with the same files as input, when the requirements need real detail (many stakeholders, compliance, integrations, a launch). When `bmad-agent-ux-designer` is installed and not yet bound, offer once to bind the UX. Then run `{workflow.on_complete}` when it is not empty. To change the reviewer lenses or the closing step, invoke the `bmad-customize` skill and name `workflow.finalize_reviewers` or `workflow.on_complete`; if it is not installed, say so.

## Binding the UX

A module cannot ship an override for another skill, so the binding is made per project, at setup or later; the files need not exist yet, since Sally (`bmad-agent-ux-designer`) reads what is there when she is activated. It is in place when `{project-root}/_bmad/custom/bmad-agent-ux-designer.toml` holds an entry that starts with "ycore-ddd domain model"; then say so and change nothing. Otherwise check that `bmad-agent-ux-designer` and `bmad-customize` are installed, and name what is missing with a pointer to the Installation section of the module's README. Read `{skill-root}/assets/ux-facts.md`, replace every `<folder>` with `{domain_model_folder}` written relative to `{project-root}`, and invoke the `bmad-customize` skill to append its lines, one entry each, to `agent.persistent_facts` of `bmad-agent-ux-designer` as a team override. Tell the user what it does: every UX run through Sally loads the glossary, the Context Map, the event flow and the designs, uses the glossary's terms strictly, and lays out screens and flows along the Bounded Contexts; a document started in `bmad-facilitate` without Sally does not get them. The paths are fixed at binding time, so after moving the domain model folder bind again. A `{project-root}/_bmad/custom/bmad-ux.toml` with such entries is the binding for the `bmad-ux` skill of BMad 6, which BMad 7 no longer ships: say that it has no effect and offer to remove it through `bmad-customize`. You never write under `_bmad/custom/` yourself; removing the binding also goes through `bmad-customize`.
