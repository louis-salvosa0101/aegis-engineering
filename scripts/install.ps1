[CmdletBinding()]
param(
    [string]$CodexHome,
    [string]$SkillsHome,
    [ValidateSet('codex', 'claude', 'opencode', 'portable')]
    [string]$Target = 'codex',
    [string]$ClaudeHome,
    [string]$OpencodeHome,
    [string]$Project
)
$ErrorActionPreference = 'Stop'
$manager = Join-Path $PSScriptRoot 'manage.py'
$arguments = @('install')
if ($CodexHome -or $SkillsHome) {
    if ($Target -ne 'codex' -or -not $CodexHome -or -not $SkillsHome) {
        throw 'Specify CodexHome and SkillsHome together for Codex only.'
    }
    $arguments += @($CodexHome, $SkillsHome)
}
$arguments += @('--target', $Target)
if ($ClaudeHome) { $arguments += @('--claude-home', $ClaudeHome) }
if ($OpencodeHome) { $arguments += @('--opencode-home', $OpencodeHome) }
if ($Project) { $arguments += @('--project', $Project) }
& python -I -B $manager @arguments
if ($LASTEXITCODE -ne 0) { throw 'Aegis install failed. See diagnostics above.' }
