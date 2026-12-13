# ADR-0003: The goals of the Actors use the notation of GRL

Status: accepted
Date: 2026-12-06

## Context

A Big Picture shows what an Actor does, but not why. The goals had to become a part of the model. They also needed a notation. The goals must not be in each diagram that shows an Actor.

## Decision

1. The model uses GRL, the goal language of the User Requirements Notation (ITU-T Z.151). It takes the vocabulary, the textual syntax and the shapes of the elements from GRL.
2. An Actor owns goals and softgoals. A softgoal is a quality. A Command is the task that achieves a goal. A Read Model is a resource that can help a goal of an Actor that it serves.
3. The model has three types of links: decomposition, means-ends and contribution.
4. Each goal must have a Command as its means, directly or through its sub-goals. Each softgoal must get a positive contribution from a Command, a goal or a Read Model. `validate.py` checks these rules.
5. The goals have a diagram of their own. They are in no other diagram.

The fields and the shapes are in [the notation](../notation.md#goals-grl).

## Not included

- The GRL tools, for example jUCMNav.
- The evaluation of goals, importance, beliefs, dependency links and correlation links.

## Change on 2026-12-13

At first, a Read Model could not help a goal. In a test run, a softgoal about visible progress thus got its contribution from the Command that starts the run. This Command does not make progress visible. The model review found the incorrect link. Now a Read Model can have `contributions`. It cannot be the means to a goal, because the Actor does nothing with it.

## Consequences

- A goal without a Command, and a Command of an incorrect Actor, are errors that the validator finds.
- `render.py grl` writes the goals in the textual syntax of GRL. This output comes from the examples in the GRL ontology. No GRL parser examined it.
- The sources show the shapes of the elements, but not how to draw the links. The drawing of the links is a decision of this module. The full text of Z.151 was not available.

## Sources

- [GRL ontology](https://www.cs.toronto.edu/km/GRL/grl_syntax.html)
- [ITU-T Z.151, table of contents](https://www.itu.int/dms_pubrec/itu-t/rec/z/T-REC-Z.151-201810-I!!TOC-HTM-E.htm)
- [iStar 2.0 guide](https://ifi.uzh.ch/dam/jcr:dc1e764b-3e84-4ae0-a5fb-f7d2b4645b4e/iStar2.0_guide.pdf)
