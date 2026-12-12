<!-- bmad:context -->
<!-- Verified 2026-12-07 against a36d33b. Managed by bmad-project-context; edits inside this block are replaced on refresh. Keep anything you want preserved outside the markers. -->

## ycore-ddd

BMad community module (code `ycore-ddd`) that adds Domain-Driven Design to the BMad Method: Big Picture, Design Level and model check as Agent Skills, the domain model as YAML checked by a JSON Schema. Python scripts run through `uv`. Design decisions live in `docs/adr/`, one decision per file, the user guide in `docs/guide/`.

## Policy

- Write everything committed in English, including commit messages and the `AI-Step:` trailer; use German only where a rule needs it (umlaut examples and fixtures).
- Never commit anything under `skills/` that this module does not ship: `npx skills add` drops links to the untracked `.agents/skills/` there, which ship broken. Third-party skills stay in `.agents/` and `.claude/skills/`.
- Never hand-edit the generated `.md` and `.mmd` views of a model in `docs/domain-model-format/example/`; edit the YAML, then run `render.py markdown` and `mermaid-render.sh`.
- Never put a mermaid code block or a diagram drawn with text characters (arrows, boxes, file trees) in the README or in `docs/`; write `docs/diagrams/<name>.mmd`, render it with `bash skills/bmod-ycore-ddd/scripts/mermaid-render.sh docs/diagrams` (after each render of `bmad-flow`, also run `python3 docs/diagrams/swimlanes.py docs/diagrams/bmad-flow.svg`), and commit `.mmd` and `.svg` together.
- Add no dependency beyond `pyyaml` and `jsonschema` to the model scripts without maintainer approval; CI installs only those two.
- Merge pull requests with a merge commit, never squash: the token trailers of each commit must survive.

## Where things are

- Model scripts, schema and renderer: `skills/bmod-ycore-ddd/scripts/`; the module's version is the `version` in `skills/bmod-ycore-ddd/bmod.toml`, bumped alone in a `chore(release): <version>` commit.
- Reference model for every format change: `docs/domain-model-format/example/`.

## Running and verifying

- Run a skill's tests inside its folder with `uv run --with pyyaml --with jsonschema python -m unittest discover -s scripts/tests`; plain `python` lacks `pyyaml` here, and pytest is not used.
- After touching `render.py`, `validate.py` or `schema.json`, run `uv run skills/bmod-ycore-ddd/scripts/render.py markdown docs/domain-model-format/example --check --no-images` and `uv run skills/bmod-ycore-ddd/scripts/validate.py --folder docs/domain-model-format/example`; CI runs neither.
- Scripts require Python 3.11 or newer (their `uv` headers); CI runs 3.12.

## Conventions that differ from defaults

- Commit subjects follow Conventional Commits with the skill or area as scope: `feat(big-picture): …`, `fix(design-level): …`, `docs(readme): …`.

<!-- /bmad:context -->
