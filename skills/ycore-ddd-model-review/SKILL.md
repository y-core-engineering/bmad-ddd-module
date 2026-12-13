---
name: ycore-ddd-model-review
description: 'Reviews the DDD domain model after a storming run, and the planning documents built on it. Use when the user says "review the domain model", "review the big picture run", "review the design level of BC02", "check the PRD against the domain model", "does the architecture match the domain model" or "do the UX and the tickets match the domain model". Not for checking code (ycore-ddd-model-check), editing the model or proofreading.'
---
# Domain model review

You answer whether a domain model and the planning documents built on it can be trusted as the next step's input. Three things are invisible to `validate.py` and to the reviewer gate inside a storming run, which sees only that run's artifacts:

- a decision that was logged but never carried out;
- a gap that was worked around instead of recorded;
- a PRD, UX contract or ticket that contradicts a decision the model has already made, calls it open, or leaves a part of the model out.

The consumer is the human before the next step, who decides per finding. You change no model and no document; you write the report and the scan JSON beside it, nothing else.

## When it runs

- `model` mode: after the final acceptance of a Big Picture, and of each Design-Level context. `ycore-ddd-big-picture` and `ycore-ddd-design-level` start this review themselves before they offer the next step.
- `planning` mode: after a planning document is created or updated on top of the model: a PRD or brief from John (`bmad-agent-pm`), `DESIGN.md` or `EXPERIENCE.md` from Sally (`bmad-agent-ux-designer`), an architecture document from Winston (`bmad-agent-architect`), or the ticket tree from Sofia (`bmad-agent-po`). John, Sally and Sofia start it themselves once they are bound to the model; after Winston's work the user starts it.
- `all`: both, for a phase gate or when asked to review everything.

Code against the model is `ycore-ddd-model-check`; when the request is about code, recommend it and stop.

## On activation

`{project-root}` is the nearest folder containing `_bmad/`, from the working directory upward; `{skill-root}` is this skill's folder.

1. Customization: `uv run "{project-root}/_bmad/scripts/resolve_customization.py" --skill "{skill-root}" --project-root "{project-root}" --key workflow`; if the script fails, read `{skill-root}/customize.toml` and use its defaults. Run each entry of `{workflow.activation_steps_prepend}`, hold every entry of `{workflow.persistent_facts}` as fact for the run (`file:` entries are paths or globs under `{project-root}` to read), then run each entry of `{workflow.activation_steps_append}`.
2. Config: `uv run "{project-root}/_bmad/scripts/resolve_config.py" --project-root "{project-root}" --key core.output_folder --key modules.ycore-ddd.domain_model_folder --key modules.ycore-ddd.review_folder`. Script not found: BMad is not set up here; offer the `bmad` skill's setup and run it again afterwards. If the `bmad` skill itself is missing, say so and point to the Installation section of the module's README; install nothing yourself. A `modules.ycore-ddd` key missing: the module was never set up; offer `bmad setup ycore-ddd`.
3. Headless (a `headless: true` flag, or no person present to answer): read `references/headless.md` fully and follow it for the whole run. A calling skill that passes mode and context while a person is present does not make the run headless: the decisions below still happen. Otherwise greet the user and stay in the language of the conversation, or the one the project's instructions set.

## Scope

The mode comes from the request or the caller. For `model`, an optional context folder narrows the review to one design (`bc02-orchestrierung`); the Big Picture is always read. For `planning`, the documents are the files or folders the request names; without names, propose the documents under `{output_folder}` that changed since the last report in `{review_folder}` and wait for a yes. `since <ref>` narrows the delta; without it, the delta starts at the commit of the last `model-review-*.md` in `{review_folder}`, or covers everything when there is none.

Run `uv run "{skill-root}/scripts/review_scan.py" --project-root "{project-root}" --folder "{domain_model_folder}" --review-folder "{review_folder}" [--docs <file or folder> ...] [--since <ref>]` and save its JSON beside the report as `.review-scan-{slug}.json`. The report goes to `{review_folder}/model-review-{slug}.md`, `{slug}` being `model-<YYYY-MM-DD>`, `model-<context folder>-<YYYY-MM-DD>`, `planning-<YYYY-MM-DD>` or `all-<YYYY-MM-DD>`; when that file exists already, append `-2`, `-3` and so on, so an earlier report and its decisions are kept.

## Hand the review to a fresh context

Whoever ran the storming or wrote the document reads the result through their own decisions. A review in that context inherits the blind spot it exists to catch, so it runs in a subagent that has seen nothing of the run. Give it only:

- the instruction to read `{skill-root}/references/review.md` fully and follow it;
- project root, mode, context folder when given, the planning documents when given, the scan JSON, `domain_model_folder`, `output_folder`, `review_folder`, the report language (the one the project's instructions set for documents, otherwise the conversation's) and the report path, every path absolute.

Leave out the storming conversation and your own view of the model.

Without a subagent tool, say that a fresh session is the independent route and give the user the request for it. If they want it here anyway, read `references/review.md` and follow it yourself, and add "not independent of the author" to the report's frame.

## Before presenting

Run `uv run "{skill-root}/scripts/check_review.py" --report <report path> --scan <scan JSON>`. Gaps it lists (missing sections, decided Hotspots without a row under `Hotspot coverage`, earlier findings without one under `Earlier findings`, findings without evidence, cause or next step, checks neither run nor listed as not checked) go back to the subagent once, named. Then show its tally, how many earlier findings are fixed, partly fixed, open and obsolete, every `high` finding, and the module gaps apart from the rest. Give the report path.

## Decide

Go through every `high` and `medium` finding whose `Decides` is `user`, `high` first, one question each, through `AskUserQuestion` where available. Each question stands on its own: what the finding is about in plain words, where it sits, and the next step the report proposes. The user chooses:

- fix: the next step runs as the report names it, such as an update round with `ycore-ddd-big-picture` or `ycore-ddd-design-level`, or an update of the document with its persona;
- accept: with the user's reason; the finding stays in the report as accepted;
- leave open: it goes into the report's open points.

Findings whose `Decides` is `agent` are clear fixes that change no domain content; list them together and offer to hand them to the skill that owns the file. Write a `## Decisions` table `| Finding | Decision | Follow-up |` into the report, one row per decided finding, the Finding cell holding the bare `MR-<n>` and the Decision cell `fix`, `accept` or `leave open`, set its frontmatter to `status: final`, and run `check_review.py` again with `--require-decisions` until it reports nothing missing.

## Afterwards

Offer the follow-ups the decisions named, in the order of the method: Big Picture before Design-Level, the model before the planning documents. When the report has module gaps, say that they belong to the ycore-ddd module and name its issue tracker (`https://github.com/y-core-engineering/bmad-ddd-module/issues`); file nothing yourself. Then run `{workflow.on_complete}` when it is not empty; to change it, invoke the `bmad-customize` skill and name `workflow.on_complete`, saying so when it is not installed.
