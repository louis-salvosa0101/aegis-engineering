---
name: release-engineering
description: "Prepare a reproducible release or authorized rollout. Use for the corresponding Aegis engineering task."
---

# Prepare a reproducible release or authorized rollout

Use the version, target, artifact, approvals and rollback constraints.

## Procedure

1. Verify source revision, changelog and dependency state. Build with the documented process. Inspect packaged contents and run an isolated smoke test.
2. Record the artifact identifier, compatibility, rollback steps and health checks. Publish only on explicit request with separate target authorization. Verify target health after rollout.

## Output

Return the release candidate, checks and recovery instructions.

## Verification

Confirm the tested artifact matches the proposed release.

## Failure handling

Stop on mismatch, missing authorization or failed smoke test. Report recovery options.
