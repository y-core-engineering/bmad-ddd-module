# ADR-0006: The module supports only BMad 7 and supplies memlog.py itself

Status: accepted
Date: 2026-12-05

## Context

BMad 7 changed parts that this module uses:

- Module records with `bmod.toml` describe and install a module.
- Planning skills such as `bmad-ux` were removed. Personas such as Sally do their work.
- The tickets and the build plans are in a ticket tree. The model check finds the files of an epic there.
- BMad 7 does not install the shared script `memlog.py`. The skills of this module use it to record decisions.

## Decision

1. The module requires BMad 7.0.0 or later. The module record contains this requirement.
2. The module does not support BMad 6.
3. The module contains a copy of `memlog.py` from BMad 6.13, with the MIT notice of BMad Code, LLC. `bmad setup` installs it with the other scripts.

## Alternatives

- **Support for BMad 6 and BMad 7.** BMad 6 is out of date. This module uses the current version of BMad, and projects with BMad 6 must upgrade.

## Consequences

- The skills contain one set of names, paths and handoffs.
- A project with BMad 6 must upgrade before it can use this version of the module. The [README](../../README.md#bmad-version) gives the steps.
- A binding for `bmad-ux` has no effect in BMad 7. The user must bind the UX again.
- This module maintains its copy of `memlog.py`. Corrections in BMad do not come into the copy automatically.
