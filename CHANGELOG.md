# Changelog

## 2.2.0

Added personal OpenCode installation. The installer uses the OpenCode config directory (OPENCODE_CONFIG_DIR, XDG_CONFIG_HOME/opencode, or ~/.config/opencode) for the global AGENTS.md block, twenty Markdown subagents and thirteen skills. Existing Codex and Claude Code installations can upgrade with update.ps1 -Target <target>.

## 2.1.0

Added personal Claude Code installation and portable project support. The same goals and evidence can be resumed across hosts. The brief command supplies one role and skill as JSON. Existing Codex installations can upgrade with update.ps1.

## 2.0.0

Initial implementation in this repository. Includes the Codex operating guidance, structured goal and task graph, twenty role profiles, thirteen built-in skills, optional skill inspection, local evidence and recovery, and Windows lifecycle tooling.
