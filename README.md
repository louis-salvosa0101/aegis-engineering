# Aegis Engineering 2.1

Give Claude Code, Codex or another coding agent an engineering outcome. Aegis helps the session decide what to investigate, who should do the work, and how to prove the result.

> Fix the checkout redirect after sign-in. Keep the intended cart, reject external return URLs, and show me the regression test.

Your agent reads the project instructions and traces the redirect. It can reproduce the defect, review the authentication boundary, implement the change and check both cases. If the behavior already works, it can skip edits and verify the existing implementation. A timing problem instead starts with a measured baseline.

## Choose a host

Use Python 3.11 or newer. Run these commands from the Aegis checkout. Install only the targets you need.

### Claude Code

With the Claude CLI on PATH, install the personal guidance, twenty Markdown subagents and thirteen skills.

```powershell
.\scripts\install.ps1 -Target claude
.\scripts\doctor.ps1 -Target claude
```

Start a new Claude Code session in your working project. Give it a goal directly. Check /memory and /agents if the instructions or roles seem unavailable.

### Other coding agents

For a client that reads AGENTS.md, select an existing project folder.

```powershell
.\scripts\install.ps1 -Target portable -Project "C:\Projects\my-app"
.\scripts\doctor.ps1 -Target portable -Project "C:\Projects\my-app"
```

If the client skips AGENTS.md, ask it to read the Aegis section there. The [host guide](docs/hosts.md) explains how to use task briefs with clients that lack native roles, skills or command execution.

### Codex on Windows

Install the Codex CLI and Python 3.11 or newer with both commands on PATH. Review the distribution, then run from this repository in PowerShell.

```powershell
codex --version
python --version
.\scripts\install.ps1
.\scripts\doctor.ps1
```

Open a fresh Codex session in the project you want to change. State the desired outcome, material constraints and any important examples. Aegis handles routine implementation choices. Provide decisions when alternatives affect costs, access, irreversible actions or the meaning of success. Keep credentials and private data out of requests and records.

For a local trial without installing anything, run `python -I -B .\aegis.py scan "Find the workflow verifier"`. See [getting started](docs/getting-started.md) for a complete local exercise.

## What happens during work

1. The agent refines the goal into requirements and observable checks. The local engine samples relevant paths, project instructions, technologies, available build tools and tests. It writes each project record under `.aegis/`. Keep that directory out of commits. For strictly read-only requests, the agent uses scan and keeps the workflow in the session.
2. The composer builds a dependency graph, chooses lightweight, standard, comprehensive or critical handling, and records reasons, tools and gates. Scope and risk determine which branches exist. A review can stay read-only.
3. The session follows only the assigned [specialist profiles](agents) and [built-in skills](skills). It can delegate independent work when the client and user permit. The same session can carry out a role directly. Host permissions apply to every role.
4. Optional skills are discovered only on demand. Metadata narrows the candidates. The agent inspects instructions and dependencies, checks compatibility and records a specific benefit. Changed or missing instructions fall back to the built-in procedure. No extras are required or installed.
5. The agent performs edits and tool calls. The controller tracks handoffs, blocks unapproved sensitive tasks, records failures and supports recovery and graph changes. Retrying upstream work invalidates affected results. It never automatically replays a stored command.
6. A report alone leaves a task open. Commands capture exit status and an output digest. Human and review observations include a procedure, reference and limits. Final verification covers every original criterion. Results distinguish achieved, partially achieved, not achieved and inconclusive.

The framework works with web, desktop, mobile, API, CLI, AI, data, infrastructure, distributed and legacy projects. Use the target project's own tools. Aegis has no mandatory project language, database or cloud provider.

## Example goals

| Task | Tell your agent |
| --- | --- |
| New app | Build an offline mobile field log. Entries must survive restart and sync without duplicates. |
| Feature | Add CSV export for the current filters and preserve Unicode labels. |
| Bug | Fix the cart quantity reset after reload. Verify zero and multiple items. |
| Refactor | Separate file parsing from I/O while preserving public errors and output. |
| Performance | Reduce p95 search latency below 150 ms on the supplied fixture. Keep result order. |
| Security | Harden document access so another tenant cannot read or update a record. |
| Review | Review this diff for compatibility problems. Cite locations and leave the tree unchanged. |
| Release | Prepare a local release candidate, smoke test it and document rollback. Do not publish. |

## Maintenance

Run `.\scripts\update.ps1` from the reviewed new checkout, then `.\scripts\doctor.ps1`. Run `.\scripts\uninstall.ps1` and confirm removal when desired. Pass the same target and path flags used during installation to every command. The scripts preserve unrelated files, reject ownership conflicts and keep backups. Read [installation](docs/installation.md) before using custom paths.

## Limits

Aegis runs inside a participating agent session. The CLI alone records plans, executes explicitly supplied checks and manages state. It does not call an LLM or generate code unattended. Text rules and bounded scans can miss risk or context. The agent must correct the draft, judge whether evidence proves the goal and respect actual permissions. Approvals are recorded attestations. Local JSON is editable. Project instructions, client capabilities and organization policy can change what is available.

## Repository guide

| Path | Purpose |
| --- | --- |
| [core](core) | Global guidance, [operator commands](core/operator.md), [standards](core/principles/engineering.md) and templates |
| [engine](engine) and [entry point](aegis.py) | Standard-library controller, graph validation, capability checks and evidence |
| [agents](agents) and [skills](skills) | Twenty shared role definitions and thirteen Agent Skills |
| [scripts](scripts) | Python and PowerShell lifecycle entry points and ownership checks |
| [tests](tests) | Executable scenarios, integration and lifecycle checks |
| [docs](docs) | [Architecture](docs/architecture.md), [compatibility](docs/compatibility.md) and [troubleshooting](docs/troubleshooting.md) |

Run `python -m unittest discover -v` for the test suite. See [contributing](CONTRIBUTING.md), [changes](CHANGELOG.md) and the [MIT license](LICENSE).
