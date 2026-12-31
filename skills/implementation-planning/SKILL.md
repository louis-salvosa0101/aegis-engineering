---
name: implementation-planning
description: "Break broad changes into verifiable slices. Use for the corresponding Aegis engineering task."
---

# Break broad changes into verifiable slices

Use the contracts, test infrastructure and constraints.

## Procedure

1. Order changes around contracts and reversible checkpoints. Assign paths to one writer. Identify existing fixtures, missing harnesses and the first testable vertical slice.
2. Name the owning role, scope, dependency, expected result and smallest check per slice. Patch the task graph if the current boundaries differ.

## Output

Return the ordered implementation slices and check commands.

## Verification

Confirm integration is tested after dependent changes.

## Failure handling

Split a slice with unrelated failure modes or combine duplicate checks.
