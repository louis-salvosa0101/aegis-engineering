# Platform evidence

See [host setup](hosts.md) for Claude Code, OpenCode and portable projects. The following details cover Codex.

Designed for local Windows 11 sessions with Windows PowerShell 5.1 and Python 3.11+ (tomllib and hashlib.file_digest). Python is a controller dependency only. The installed launcher uses -I to isolate imports from the target project and -B to avoid caches. No pip packages are required.

- [OpenAI global instructions](https://developers.openai.com/codex/guides/agents-md/) describe CODEX_HOME, active global guidance and project precedence.
- [OpenAI subagents](https://developers.openai.com/codex/subagents/) describes standalone personal TOML definitions. Aegis uses name, description and developer_instructions. No agent sets permissions or forces a model.
- [OpenAI skills](https://developers.openai.com/codex/skills/) documents the user skill root and progressive loading. [Agent Skills](https://agentskills.io/specification) defines the directory and metadata contract.
- Aegis can additionally inventory accessible CODEX_HOME/skills folders for compatibility. Filesystem discovery cannot establish whether a skill is enabled in a client.
- [OpenCode instructions](https://opencode.ai/docs/rules/) describe the global AGENTS.md and project discovery; [agents](https://opencode.ai/docs/agents/) describe Markdown agents with description and mode; [skills](https://opencode.ai/docs/skills/) and [configuration](https://opencode.ai/docs/config/) describe the config directory (OPENCODE_CONFIG_DIR or ~/.config/opencode) and skill roots. Aegis installs Markdown subagents and skills there without forcing a model or permissions.

The controller has no dependency on a proprietary orchestration endpoint. UI availability, approval dialogs and automatic delegation vary by client and policy. Validate actual profile discovery, skill activation and permission prompts in a fresh authenticated session after installation. Hosted workspaces may require a separate installation.
