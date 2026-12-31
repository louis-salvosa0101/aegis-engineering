---
name: architecture-design
description: "Design interfaces when changes cross boundaries or require new interaction patterns. Use for the corresponding Aegis engineering task."
---

# Design interfaces when changes cross boundaries or require new interaction patterns

Use the scope, existing patterns and operational limits.

## Procedure

1. Identify ownership and dependencies. Compare extending an existing boundary with adding one. Trace state through success, cancellation, denial and recovery.
2. Specify contracts, migration order and rollback. For interfaces define focus, responsive layout, loading, empty and error states. Record the chosen trade-off.

## Output

Return the decision record and integration examples.

## Verification

Trace at least one complete flow and failed dependency through the design.

## Failure handling

Prototype disputed assumptions locally or narrow the design before committing.
