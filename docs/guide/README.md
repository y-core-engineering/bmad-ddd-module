# ycore-ddd guide

ycore-ddd adds strategic and tactical Domain-Driven Design to the BMad Method. It has four parts:

- A Big-Picture Event Storming that finds the Bounded Contexts
- A Design Level that gives the Aggregates and the invariants of each context
- A model review that examines the model and the planning documents that use it
- A model check that compares the code with the model.

This guide shows how to use the module, step by step, with one example.

The [README](../../README.md) contains the overview, the installation commands and short examples.

## The running example

Each page uses the same small web shop. Thus you can follow one model from the idea to the check:

- The idea: [`example/idea.md`](../domain-model-format/example/idea.md), approximately thirty lines
- The completed model: [`example/`](../domain-model-format/example/), with four YAML files (Context Map, glossary, event storming, catalog) and one `design.yaml` for each context. It also contains each generated view and diagram.

The example is in the repository of the module. The installer does not copy it into your project. Open it on GitHub or clone the repository (`git clone --depth 1 https://github.com/y-core-engineering/bmad-ddd-module`).

## Reading order

| Page | Read it when |
|---|---|
| [1. Concepts](01-concepts.md) | you want to know the terms and how the parts fit together |
| [2. Install and check the setup](02-install.md) | you set up the module in a project |
| [3. The running example](03-running-example.md) | you want to see the completed artifacts before you start |
| [4. How to run a Big Picture](04-howto-big-picture.md) | you have an idea or a brief and want the Bounded Contexts |
| [5. How to run a Design Level](05-howto-design-level.md) | you have contexts and want Aggregates, invariants and abuse cases |
| [6. How to build and check](06-howto-build-and-check.md) | you build from the model and want to know if the code agrees with it |
| [7. Maintain, automate, troubleshoot](07-maintain-and-troubleshoot.md) | the model changes, you run the checks in CI, or there is an error |

Reference material is adjacent to the guide:

- [`docs/notation.md`](../notation.md): each file, field, ID, diagram notation and validator rule
- [`docs/adr/`](../adr): the decision records, which tell you why the module is as it is:
  - [ADR-0001](../adr/ADR-0001-domain-model-format.md): the model is YAML with a JSON Schema
  - [ADR-0002](../adr/ADR-0002-diagrams-by-script.md): a script draws the diagrams as SVG
  - [ADR-0003](../adr/ADR-0003-goals-in-grl.md): the goals use the notation of GRL
  - [ADR-0004](../adr/ADR-0004-policies-and-hand-overs.md): a Policy belongs to the context that reacts
  - [ADR-0005](../adr/ADR-0005-persona-bindings.md): bindings connect BMad to the model
  - [ADR-0006](../adr/ADR-0006-bmad-7-only.md): only BMad 7, with a copy of `memlog.py`
  - [ADR-0007](../adr/ADR-0007-decisions-name-their-elements.md): a decided Hotspot names the elements that contain the decision
  - [ADR-0008](../adr/ADR-0008-reviews-follow-earlier-findings.md): a model review examines the findings of the earlier reports

## The whole flow on one page

![How ycore-ddd fits into BMad](../diagrams/bmad-flow.svg)

A solid line shows a usual step. A dotted line shows a step that is necessary only in some conditions.

1. The Big Picture (`ycore-ddd-big-picture`) makes `context-map.yaml`, `glossary.yaml` and `event-storming.yaml` from an idea.
2. The Design Level (`ycore-ddd-design-level`) makes a plan in `design-level-catalog.yaml`. Then it writes one `design.yaml` for each context, full or lean.
3. The model review (`ycore-ddd-model-review`) runs in a fresh context. It runs after each Big Picture, after each Design-Level context and after each planning document. It finds decisions that are not in the model, hidden gaps and documents that disagree with the model. It also finds parts of the model that are in no ticket. You make a decision on each high and medium finding that is yours.
4. BMad builds from the model. Bind Sofia one time ([page 2](02-install.md#optional-bindings)). Then Sofia writes tickets from it, Winston records an architecture, and `bmad-build` writes the code.
5. The model check (`ycore-ddd-model-check`) reads the code in a fresh context. It reports where the code does not agree with the model. You make a decision on each high and medium finding.
6. If the review, the check or a design shows that the model is incorrect, update the model. Then continue the work from there ([page 7](07-maintain-and-troubleshoot.md#when-the-model-has-to-change)).

Three rules are always applicable:

- **The YAML is the source.** Scripts generate the Markdown views and the SVG diagrams. Do not edit them manually. The same model always gives the same Markdown and the same diagram sources, with each agent. A Mermaid CLI with a specified version renders the SVG images from these sources.
- **You answer the domain questions.** The agents ask you about a scope, a context boundary, a term or a protection need as a Hotspot. If the idea, the memlog or the environment contains the answer, the facilitator answers the question. The facilitator sends technical data to the spec. It records the answers and the technical data in the memlog.
- **The state is in files.** You can stop a run after each round and continue it in a new session.
