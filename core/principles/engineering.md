# Working standards

- Choose the smallest change that satisfies the acceptance contract. Reuse established patterns, separate policy from I/O and make dependencies explicit. Prefer readable names, narrow interfaces and documented trade-offs over speculative abstractions. Handle errors where the caller can recover. Document externally visible changes.
- Start with a reproducible example. Choose unit tests for logic, integration tests for boundaries and end-to-end tests for essential journeys. Add neighboring, invalid and boundary inputs. Protect the previous contract with regression tests. Compare representative repeated measurements for performance claims.
- Validate input at trust boundaries. Check ownership for every protected operation. Deny unexpected access by default. Minimize privileges, collected data, logs and dependencies. Keep credentials in approved secret stores and inspect lockfile changes.
- For user interfaces check controls, visible focus, labels, contrast, resizing, loading, empty content, errors and recovery. Follow platform interaction and visual conventions. Skip interface checks for nonvisual tasks.
- Assign a single writer per integrated change. Use isolated branches or worktrees when authorized and justified. Check results again on the integrated revision. State the independence and limits of each review.
