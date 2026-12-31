---
name: agent-execution
description: "Implement an assigned engineering change within a defined scope. Use for the corresponding Aegis engineering task."
---

# Implement an assigned engineering change within a defined scope

Use the task handoff, acceptance gate and relevant files.

## Procedure

1. Inspect the current diff and applicable instructions. Reproduce the gap and use the existing harness. Make the smallest coherent change with appropriate error handling and tests.
2. Read the integrated diff. Exercise success, boundary and relevant failure paths. Record actual checks and uncertainty. Hand control back to the parent.

## Output

Return the changed paths, rationale, evidence and residual risks.

## Verification

Compare observed behavior with the gate and check unrelated work is preserved.

## Failure handling

Stop at a permission boundary. Report the counterexample and required prerequisite for replanning.
