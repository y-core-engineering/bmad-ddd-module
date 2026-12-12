# ADR-0005: Bindings through bmad-customize connect BMad to the domain model

Status: accepted
Date: 2026-12-12 (first binding: 2026-10-14)

## Context

The skills of BMad do not know the domain model. Runs of the module showed the effects:

- John asked again for answers that the Big Picture already contained.
- John and Sally continued with notes from the Big Picture that a design had already replaced.
- Sofia made tickets without one of the designs as a source. The tickets called decided Hotspots open, and security rules were missing.

The retrospective compares the code with the plan, and a plan can omit parts of the model.

A BMad module cannot supply an override for a skill of a different module.

## Decision

1. The module connects four skills of BMad to the domain model: the retrospective, Sally (UX), John (PM) and Sofia (PO).
2. Each connection is a binding that the user makes one time for each project. The binding is optional, and the skills of this module offer it.
3. `bmad-customize` writes the binding as a team override in `_bmad/custom/`. This module does not write there itself.
4. The text of each binding is a file in the `assets/` folder of a skill. The binding is current only if it contains all lines of this file. If you bind again after an update, only the missing lines are added.
5. Sofia gets facts and also checks, because the agents that validate the tickets do not see the facts.

How to make the bindings is in [page 2 of the guide](../guide/02-install.md#optional-bindings).

## Alternatives

- **A question in `bmad setup` that makes the binding.** The setup only records the answer. It does not start a skill, so `bmad-customize` must make the binding in all cases.
- **A binding only after the first report of the model check.** The first binding, for the retrospective, operated like this. Then the first retrospective possibly did not use the domain model. Thus a user can make each binding immediately after the setup.

## Consequences

- An update of BMad does not remove the bindings, because they are not in the skills of BMad.
- The user must do one more step for each binding, and must bind again after an update of this module.
- The paths are fixed in the binding. If the domain model folder moves, bind again.
- A binding does not correct documents that already exist. Use `ycore-ddd-model-review` for them.
- A binding gives instructions to an agent. It does not guarantee the result. The model review examines the result.
