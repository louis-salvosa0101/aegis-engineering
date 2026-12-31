---
name: tdd-workflow
description: "Reproduce a defect or protect an observable behavior during edits. Use for the corresponding Aegis engineering task."
---

# Reproduce a defect or protect an observable behavior during edits

Use the expected behavior, input fixture and available test runner.

## Procedure

1. Create or select the smallest deterministic test. Capture the expected failure for a defect, or characterize current output for a refactor. Distinguish harness errors from behavioral failures.
2. Make the focused change when assigned edit ownership. Repeat the same case, add an adjacent negative case and run the affected suite. Refactor only while checks remain green.

## Output

Return the before and after observations plus a reusable regression case.

## Verification

Confirm assertions would catch the original fault and tests actually ran.

## Failure handling

If no harness exists use a repeatable local probe and document missing coverage.
