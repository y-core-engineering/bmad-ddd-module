# ADR-0002: A script draws the diagrams, and the views show them as SVG

Status: accepted
Date: 2026-12-06

## Context

Before version 0.3.0, the agents wrote the Mermaid diagrams themselves. The check script only examined if a Mermaid block was there. The layout, the direction, the labels and the colors came from the language model. Thus two language models made different diagrams of the same domain model.

## Decision

1. Agents do not write diagrams of the domain model. `render.py` generates the Mermaid source of each diagram from the YAML ([ADR-0001](ADR-0001-domain-model-format.md)).
2. The notation is fixed. The renderer sets the shapes, the colors and the direction. The labels come from the model.
3. `mermaid-render.sh` makes one SVG file from each Mermaid source. It uses a specified version of the Mermaid CLI and a local browser. It sends no data to an external render service.
4. The Markdown views show the SVG files. They contain no Mermaid blocks.

The notation of each diagram is in [the notation](../notation.md).

## Alternatives

- **Mermaid blocks in the Markdown.** The goal diagram uses cloud shapes. Many Markdown viewers have a Mermaid version that cannot draw them. An SVG file looks the same in each viewer.
- **Graphviz.** It has the better layout for Context Maps, but it is one more system dependency. Examine this alternative again if the Mermaid layout becomes difficult to read, for example with more than 10 contexts.

## Consequences

- The same model always gives the same diagram source. A change of the model is visible in the diff.
- `render.py markdown --check` reports a view that does not agree with the YAML, and an image that is missing.
- The images need Node and a Chrome or Chromium browser. Without them, the model stays valid, but the images are missing.
- Mermaid sets limits. For example, it cannot draw the overlapping ellipses that are usual for a language map, so the contexts are boxes.
