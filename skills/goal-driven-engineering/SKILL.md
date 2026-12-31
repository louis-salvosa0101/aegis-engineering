---
name: goal-driven-engineering
description: "Convert an engineering objective into an executable Aegis goal. Use for the corresponding Aegis engineering task."
---

# Convert an engineering objective into an executable Aegis goal

Use the request, examples, constraints and working directory.

## Procedure

1. Identify actor, trigger, expected result and exceptions. Split the request into independently observable criteria. Separate constraints from assumptions. Ask only about consequential unknowns.
2. Inspect the relevant project context. Run plan with the original sanitized request and repeated --criterion arguments. Include --risk for any consequential scope. Compare the returned graph with the request.

## Output

Return the goal ID and testable acceptance contract.

## Verification

Every requested effect has a check and every assumption is visible.

## Failure handling

Resolve material ambiguity with the user and record the answer before edits.
