[CmdletBinding()]
param(
    [string]$CodexHome,
    [string]$SkillsHome
)
$ErrorActionPreference = 'Stop'
if ($CodexHome -and -not $SkillsHome) {
    throw 'When overriding CodexHome, specify SkillsHome as well.'
}
if (-not $CodexHome) {
    $CodexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
}
if (-not $SkillsHome) { $SkillsHome = Join-Path $HOME '.agents/skills' }
$manager = Join-Path $PSScriptRoot 'manage.py'
& python -I -B $manager install $CodexHome $SkillsHome
if ($LASTEXITCODE -ne 0) { throw 'Aegis install failed. See diagnostics above.' }
