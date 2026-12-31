---
name: dynamic-workflow-composition
description: "Select or revise engineering activities when scope or evidence changes. Use for the corresponding Aegis engineering task."
---

# Select or revise engineering activities when scope or evidence changes

Use the goal JSON, constraints, traces and available tools.

## Procedure

1. Work backward from each criterion to the smallest required change and prerequisite. Include baseline measurements for comparison goals and explicit gates for sensitive writes.
2. Inspect status. Use replan with a reviewed JSON patch to add, split, reorder or remove tasks. Join every branch at verify. Record why a change is necessary.

## Output

Return the acyclic task graph with reasons, owners and evidence gates.

## Verification

Check that prerequisite completion unlocks only safe work and the graph covers all criteria.

## Failure handling

Resolve cycles or missing owners before dispatch. Fall back to the built-in role.
