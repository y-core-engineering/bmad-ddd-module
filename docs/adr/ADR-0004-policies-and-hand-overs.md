# ADR-0004: A Policy belongs to the context that reacts, and the architecture decides the hand-over

Status: accepted
Date: 2026-12-06

## Context

A Policy can react to an Event of a different Bounded Context. Two questions then need one answer for all designs:

- Which of the two designs contains the Policy?
- Who decides how the Event gets to the Policy?

A reader of the model must also know if a missing transport is a gap in the model or a decision of the architect.

## Decision

1. The Policy is in the design of the context that reacts. Its `when` is an Event of the same design or of an upstream context. Its `then` is a Command of the same context.
2. A context does not send Commands to a different context.
3. The domain model does not contain the technical hand-over: synchronous or asynchronous, the delivery guarantee, idempotency and versions. The architecture decides these points.
4. The model makes each hand-over visible. If a Policy reacts to an Event of an upstream context, the design has an entry in `open_for_spec`. The entry contains the ID of the Policy.
5. The same division applies to a trust boundary. The model records the boundary and the protection need. The architecture selects the mechanism.

## Alternatives

- **The Policy in the design of the context that sends the Event.** The prototype of the format did this. The Policy then called a Command of the other context. This was the opposite of the edge in the Context Map, where the downstream context uses the Event of the upstream context.
- **Fields for the hand-over on each edge of the Context Map.** Runs with the architect persona asked for this data. But these points are decisions of the architect. An entry in `open_for_spec` is sufficient to make them visible.

## Consequences

- `validate.py` checks that the Context Map has an edge for each such Policy, and that the entry in `open_for_spec` is there.
- A downstream context can send a result back, for example a failed deployment. This flow needs an edge of its own in the opposite direction.
- Winston, the architect of BMad, uses `open_for_spec` as a list of tasks.
- A design alone does not show how its Events get to a different context. Read the Context Map and the architecture for this.
