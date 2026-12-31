[CmdletBinding()]
param(
    [string]$CodexHome,
    [string]$SkillsHome,
    [switch]$Yes
)
$ErrorActionPreference = 'Stop'
if ($CodexHome -and -not $SkillsHome) {
    throw 'When overriding CodexHome, specify SkillsHome as well.'
}
if (-not $CodexHome) {
    $CodexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
}
if (-not $SkillsHome) { $SkillsHome = Join-Path $HOME '.agents/skills' }
if (-not $Yes) {
    $answer = Read-Host "Remove managed Aegis files from $CodexHome and $SkillsHome? Type REMOVE"
    if ($answer -cne 'REMOVE') { Write-Output 'Cancelled'; return }
}
$manager = Join-Path $PSScriptRoot 'manage.py'
& python -I -B $manager uninstall $CodexHome $SkillsHome --confirmed
if ($LASTEXITCODE -ne 0) { throw 'Aegis uninstall failed. See diagnostics above.' }
