---
name: security-review
description: "Assess authorization and data exposure on sensitive paths. Use for the corresponding Aegis engineering task."
---

# Assess authorization and data exposure on sensitive paths

Use the data classes, actors, trust boundaries and requested changes.

## Procedure

1. Trace inputs through validation, authorization, persistence and logs. Check least privilege, dependency provenance, default denial, output handling and secret redaction.
2. Use synthetic fixtures for valid, invalid and unauthorized operations. Record exposure, mitigation and remaining risk. Check approval scope before any consequential action.

## Output

Return the prioritized risks and defensive evidence.

## Verification

Confirm denied operations leave protected state unchanged.

## Failure handling

Block unsafe work and describe the missing permission or safe test setup.
