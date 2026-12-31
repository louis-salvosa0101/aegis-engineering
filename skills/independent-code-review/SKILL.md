---
name: independent-code-review
description: "Challenge implementation or review existing code for actionable defects. Use for the corresponding Aegis engineering task."
---

# Challenge implementation or review existing code for actionable defects

Use the goal, integrated diff and relevant tests.

## Procedure

1. Follow changed interfaces to callers before reading author conclusions. Look for invalid inputs, error handling, concurrency and compatibility issues. Try to disprove the strongest claim.
2. Rank concrete findings by impact. Cite a path and observed or reasoned counterexample for each. State what was inspected even if no defect was found.

## Output

Return the findings, coverage gaps and reviewer provenance.

## Verification

Reproduce important findings or mark them as unconfirmed.

## Failure handling

Disclose same-session review when independent delegation is unavailable and seek a second opinion if required.
