# Troubleshooting

**Doctor reports a missing command.** Check Get-Command python,codex and python --version in the same shell. Use a Python installation with tomllib. Follow your organization's script policy.

**A name already exists.** Inspect the reported path. Aegis will not take ownership of another agent or skill. Keep the existing setup intact and run the checkout locally if the names cannot be reconciled.

**A managed file drifted.** Preserve local changes separately. Compare the manifest, the matching distribution and aegis-backups. Restore the exact managed bytes from a trusted copy before retrying. Never discard an entire shared AGENTS file. If an update was interrupted, compare each affected path and the manifest with the latest backup before recovery.

**Codex missed the instructions.** Check for an active override, a different CODEX_HOME, project guidance, instruction size limits or disabled capabilities. Start a new session and ask which rules and roles are available. Doctor validates disk contents, not live model behavior.

**A goal is blocked.** Inspect show and the last evidence. Check for a real unresolved permission, dependency or failing case. Capture the reason for retry. After a crash use recover only after checking for live jobs and partial edits. A concurrent controller can hold the goal lock.

**The scan missed a component.** Inspect it directly, then supply the appropriate outcome, intent, risk and criteria. Use a graph patch for additional work. The [storage example](../core/templates/storage-patch.json) applies to a graph with baseline and implement nodes. Review IDs and effects before use.
