# Aegis Engineering 2.0.0 implementation report

## Delivered

The repository implements a Codex-hosted engineering loop with a dependency-free Python 3.11+ controller. Codex handles natural-language judgment, edits, delegation and tool authorization. The engine makes the workflow inspectable, enforces readiness, executes explicit checks and records results. The local workspace began empty. A new Git repository was initialized on main. No remote publication or personal installation was performed. The checkout uses the MIT license as a distribution choice.

| Directory | Delivered responsibility |
| --- | --- |
| [engine](../engine) | Goal interpretation, bounded inspection, graph construction, optional capabilities, persistence, controller and verification |
| [core](../core) | Global instructions, operating guide, engineering standards and six reusable templates |
| [agents](../agents) | 20 standalone Codex TOML profiles |
| [skills](../skills) | 13 self-contained Agent Skills |
| [scripts](../scripts) | Install, update, diagnostic and removal commands with shared ownership checks |
| [tests](../tests) | Contract, workflow, subprocess and isolated installation tests |
| [docs](../docs) | Design, use, operational limits and troubleshooting |

## From goal to result

1. Codex preserves the sanitized request and supplies observable requirements, assumptions, constraints, risks and success criteria. Local rules provide an initial interpretation. The scanner limits traversal to 200 directories and 1,200 files and samples up to 140 source files. It records file paths, stack, instruction topics, tests and tool availability. Codex checks material details against the source.
2. The composer uses intent, scope, risk and project evidence to select activities and connect them to final verification. It can choose review only, verification of existing behavior or a multi-domain implementation. Task records include reasons, gates, ordinal complexity, explicit ownership and approval needs.
3. The parent starts eligible work and receives scoped handoffs. Multiple independent reads are allowed. A running writer excludes other running tasks within a goal. Native delegation depends on client support and authority. Codex can use the same profiles directly. Built-in procedures cover interpretation through release.
4. Optional skill metadata is inventoried on demand. A reviewed candidate requires matching instructions, a recorded benefit and a content digest. Conflicting or missing candidates leave the built-in path available. The engine never imports third-party code. Compatibility still requires judgment.
5. Failed attempts retain evidence. The response identifies affected tasks. Codex can retry with a reason or submit a validated graph patch. Patches can add storage prerequisites, split or merge work and reorder dependencies. Affected approvals and evidence reset. Recovery puts interrupted work into review without automatically re-executing it. Project-only insights summarize recurring failures, revised tasks, verified activity sets and verification gaps. Planning with --learn opts into suggestions for one goal.
6. Each gate must be checked. Automated evidence includes the command, timestamp, exit result and output digest. Human or review observations include the method, specific evidence and uncertainty. The final task checks each original criterion independently. See the [outcome rules](verification-model.md).

## Validation performed

On Windows with PowerShell 5.1, Python 3.12.10 and Codex CLI 0.180.0, `python -m unittest discover -v` ran **34 tests with no failures or skips**. The [PowerShell walkthrough](getting-started.md) also reached achieved on an empty-input assertion.

| Coverage | Results |
| --- | --- |
| 22 workflow tests | Scenarios A through L, approval reset, intent correction, parallel reads, exclusive writes, invalid graphs, reordering, merged work, incomplete checks and fallback |
| 4 CLI integration tests | Real failing Python fixture, recovery and re-verification, denied premature execution, goal ID isolation and opt-in learning |
| 4 contract tests | Profile and skill structure, relative links, concurrent installer drift and rollback after simulated I/O failure |
| 4 lifecycle tests | PowerShell parsing, complete disposable-home lifecycle, installed planning, duplicate names, managed drift, unrelated data preservation and incomplete distribution rejection |

An independent reviewer inspected the repository and exercised planning in memory. The review identified problems with optional-skill ownership, installer races and rollback, incomplete distributions, goal IDs, inserted tasks, intent classification and read-only requests. Fixes and regression checks followed. The reviewer did not sign off on a second snapshot. All lifecycle tests targeted temporary directories. No real deployment, credential access or account changes were exercised.

## Installation and manual acceptance

From the checkout run `.\scripts\install.ps1` followed by `.\scripts\doctor.ps1` in PowerShell. See [installation](installation.md) for updates, confirmation and removal. [Compatibility](compatibility.md) links to the official platform contracts.

The following require an authenticated, permitted client session and remain manual.

- Start a new Codex session with the intended home. Verify the marked guidance, a personal Aegis profile and a built-in skill are actually loaded.
- Ask for a small fix, then a read-only review. Compare the graph with the actual diff. Verify independent delegation where allowed and disclosure where unavailable.
- Use a disposable sensitive fixture. Confirm the session stops before a consequential action and that declining does not change protected state.
- Review a benign optional skill in an isolated home. Confirm it is enabled in that client and the session applies only the reviewed enhancement. Remove it and repeat using the built-in fallback.

## Limits and future work

Keyword matching, directory sampling and plain single-line metadata parsing are conservative approximations. An exit code cannot establish semantic relevance. Local state and approval records are editable and do not authenticate anyone. Commands and supplied notes must be sanitized. A timeout may leave subprocesses requiring inspection. The controller coordinates one goal at a time per lock. Coordinate separate goals touching the same project in the parent session.

Recommended next improvements are an authenticated client acceptance suite, revision-bound evidence freshness checks and a wider multilingual corpus for intent and risk evaluation. These are future work.
