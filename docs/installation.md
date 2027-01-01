# Windows installation

Use Python 3.11+ and a reviewed checkout. The commands below default to Codex. For Claude Code append -Target claude. For OpenCode append -Target opencode (add -OpencodeHome PATH for an isolated config directory). For other agents append -Target portable -Project PATH. Repeat these flags for every command. See [host setup](hosts.md) for details. Run PowerShell as the intended user. No elevation, PATH edits, execution-policy changes or package installs are needed by Aegis.

| Command | Effect |
| --- | --- |
| `.\scripts\install.ps1` | Preflight ownership and names, back up existing guidance, install or confirm an intact identical installation |
| `.\scripts\doctor.ps1` | Check CLI availability, TOML, skill metadata, active instructions, installed hashes and version against this checkout |
| `.\scripts\update.ps1` | Check drift, back up managed files and replace them with this checkout |
| `.\scripts\uninstall.ps1` | Type REMOVE to remove tracked components. Use -Yes only as explicit unattended confirmation |

## Codex paths

Codex home defaults to $HOME/.codex and honors CODEX_HOME. Aegis appends one marked block to the active global AGENTS.md or nonempty AGENTS.override.md. Agent profiles use agents/aegis_*.toml. The controller and manifest live under aegis. User skills go to $HOME/.agents/skills, separately from Codex home. A session restart lets Codex reload guidance and tools.

The scripts read config.toml for name conflicts. They never write it or manage credentials, MCP servers or third-party skills. They preserve edits outside the marked block. Backups in aegis-backups can contain prior instructions. Protect them like the originals. Backups, the lifecycle lock, parent directories, generated caches and project records may remain after removal. No recursive cleanup is used.

For isolated testing pass both -CodexHome and -SkillsHome with absolute disposable paths on every call. An explicit CodexHome alone is rejected to prevent accidental use of personal skills. Point CODEX_HOME at the same directory for a custom Codex runtime. A custom SkillsHome does not change where Codex searches for skills.

Updates require the prior file set to be recognized by this distribution. For renamed or retired files, uninstall with the matching prior checkout first. Resolve edited or missing files using [troubleshooting](troubleshooting.md).
