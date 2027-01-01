# Running Aegis with different agents

Aegis uses a Python controller and JSON records shared across hosts. The agent interprets the request, edits the project, checks the result and operates the controller. Python 3.11+ is the only required runtime for portable mode. Each native target also checks its own CLI on PATH.

| Target | Guidance | Roles and skills |
| --- | --- | --- |
| codex (default) | Active global AGENTS file | Personal TOML profiles and user Agent Skills |
| claude | Personal CLAUDE.md | Markdown subagents under agents and SKILL.md files under skills |
| opencode | Global AGENTS.md in the OpenCode config directory | Markdown subagents (`mode: subagent`) under agents and skills under skills |
| portable | Project AGENTS.md | Markdown roles and procedures read from .aegis/portable |

## Claude Code

From the Aegis checkout run the following commands. On Unix systems use python3 if needed.

```sh
python -I -B scripts/manage.py install --target claude
python -I -B scripts/manage.py doctor --target claude
```

The installer uses CLAUDE_CONFIG_DIR or ~/.claude. For an isolated home, add --claude-home PATH to every operation and configure Claude Code to use that directory. Restart Claude Code, inspect /memory and /agents, and try a small goal. A role such as aegis-mobile-engineer is available for delegation when allowed. The session can also follow its instructions directly.

See Anthropic's documentation on [personal instructions](https://code.claude.com/docs/en/memory), [subagents](https://code.claude.com/docs/en/sub-agents) and [skills](https://code.claude.com/docs/en/skills). Client policies control whether each feature loads. Doctor checks the CLI and files. A live model response is a separate check.

## OpenCode

From the Aegis checkout run the following commands, with the OpenCode CLI on PATH. On Unix systems use python3 if needed.

```powershell
opencode --version
.\scripts\install.ps1 -Target opencode
.\scripts\doctor.ps1 -Target opencode
```

```sh
python -I -B scripts/manage.py install --target opencode
python -I -B scripts/manage.py doctor --target opencode
```

The installer uses OPENCODE_CONFIG_DIR, else $XDG_CONFIG_HOME/opencode, else ~/.config/opencode (the directory `opencode debug paths` reports as config). It appends the marked guidance block to AGENTS.md there, installs twenty Markdown agents with `mode: subagent` under agents/, and the thirteen skills under skills/. For an isolated directory, add --opencode-home PATH (PowerShell: -OpencodeHome PATH) to every operation and run OpenCode with OPENCODE_CONFIG_DIR pointing at that same directory. Restart OpenCode after install or update so it reloads agents, skills and instructions, then try a small goal. The primary agent delegates to roles such as aegis-mobile-engineer when allowed, or follows the role instructions directly.

See OpenCode's documentation on [instructions](https://opencode.ai/docs/rules/), [agents](https://opencode.ai/docs/agents/), [skills](https://opencode.ai/docs/skills/) and [configuration](https://opencode.ai/docs/config/). Doctor checks the CLI and files. A live model response is a separate check.

## OpenCode

From the Aegis checkout run the following commands. On Unix systems use python3 if needed.

```sh
python -I -B scripts/manage.py install --target opencode
python -I -B scripts/manage.py doctor --target opencode
```

The installer uses OPENCODE_CONFIG_DIR, otherwise XDG_CONFIG_HOME/opencode, otherwise ~/.config/opencode. For an isolated home, add --opencode-home PATH to every operation and run OpenCode with OPENCODE_CONFIG_DIR set to that directory. Restart OpenCode so it reloads the global AGENTS.md block, the Markdown subagents under agents (each declares mode: subagent) and the SKILL.md files under skills. The primary agent delegates to a role such as aegis-mobile-engineer when allowed, or follows its instructions directly. Optional skill discovery also sees .opencode/skills in the project plus the ~/.claude/skills and ~/.agents/skills compatibility roots.

## Portable projects

Run these commands from the checkout with an existing project path.

```sh
python -I -B scripts/manage.py install --target portable --project /path/to/project
python -I -B scripts/manage.py doctor --target portable --project /path/to/project
```

The installer appends a marked block to AGENTS.md and places local runtime files, backups and state under .aegis. It creates .aegis/.gitignore if absent. Check existing ignore rules before committing. Each collaborator needs a local installation. Install locally before sharing instructions that reference this runtime. If a collaborator already committed the managed block, reconcile it first as the installer refuses to claim an unowned block.

Open the project in the client. For clients with custom rules, include this instruction in the client's project settings.

> Read the Aegis Engineering section of AGENTS.md in the project root. Use its controller for software goals. Perform the assigned roles yourself if delegation is unavailable.

Clients with terminal access can run the workflow from the target project. For example, in PowerShell use the following commands to inspect a review task.

```powershell
$a = '.aegis/portable/aegis/aegis.py'
$plan = python -I -B $a plan "Review the checkout flow" --criterion "Identify reproducible failures or document coverage gaps" | ConvertFrom-Json
$id = $plan.goal.id
python -I -B $a status $id
python -I -B $a brief $id review
python -I -B $a start $id review
```

The brief supplies the scope, role, procedure, prerequisites and gate. It leaves the task state unchanged. Start enforces readiness and returns host-specific names and file paths. Follow the [operator guide](../core/operator.md) to record evidence, retry or verify. Clients without terminal access can receive the brief as text while a human or an authorized tool runs the commands. A chat-only model cannot operate the controller autonomously.

## Switching hosts and maintenance

Use one controller at a time on the same working tree. Supply the goal ID to the next session and use status or show before resuming. Reassess optional enhancements against the current host and use fallback for unavailable skills. Always honor the active client's permissions.

Repeat the same target and directory flags with update, doctor or uninstall. Python removal requires --confirmed. PowerShell prompts for REMOVE. Personal installations can coexist in separate homes. Backups and execution history are retained. A portable uninstall removes only the managed project block and managed assets.
