# ADR-0001: The domain model is YAML with a JSON Schema

Status: accepted
Date: 2026-12-06

## Context

Before version 0.3.0, the skills wrote the domain model as Markdown tables. The check scripts read these tables back with regular expressions. This method was fragile because of escaped pipes, the column order and free text in the cells. Each new reader of the model had to parse the tables again.

## Decision

1. The domain model is a set of YAML files. One JSON Schema (`skills/bmod-ycore-ddd/scripts/schema.json`) describes all of them. The field `kind` selects the part of the schema.
2. The YAML files are the only source. `render.py` generates the Markdown views from them. Nobody edits a view manually.
3. `validate.py` checks the schema and the references between the files.
4. The model has two layers of IDs. The Big Picture gives its elements global numbers (`C01`). A design gives its elements numbers for each context (`BC01-C01`) and refers to the Big Picture with `from`. An Event of the Big Picture keeps its ID in a design.
5. The state of a run stays in Markdown: the board, the rounds, the memlogs, the brief and the reviews.

The fields and the rules are in [the notation](../notation.md).

## Alternatives

- **Markdown tables as the source.** This was the previous solution, with the problems in the context section.
- **CML, the language of Context Mapper.** It has no element for security invariants, permissions (`may`), Hotspots, the glossary or the IDs of this module. It also needs a Java toolchain.
- **A language of our own.** It is the easiest to read. But a grammar, good error messages and editor support need permanent maintenance.

## Consequences

- The schema finds errors in the structure. The validator contains only the rules that a schema cannot express.
- Other tools can read the model without a parser of their own.
- The scripts need the Python packages `pyyaml` and `jsonschema`. `uv` installs them.
- YAML needs quotes in some positions, for example around a text with a comma in a flow mapping.
- Persons read the generated Markdown, not the source.
- The module cannot use models from version 0.2, and there is no migration script.
- An export to CML is possible, but it does not exist. It would lose the elements that CML does not have.
