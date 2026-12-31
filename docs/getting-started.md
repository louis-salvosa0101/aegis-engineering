# First run

For normal use, [install](installation.md), start a new agent session and describe your goal. For example, “Fix sorting by due date. Empty dates should come last.” Look for a reproduction and an explicit check for empty dates. If interrupted, tell the agent to resume the goal ID in the same directory and inspect pending work before retrying.

## Try the controller alone

This PowerShell exercise uses a disposable project to check existing behavior. Run it from the checkout. It does not change global configuration.

```powershell
$a = (Resolve-Path .\aegis.py).Path
$demo = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ([guid]::NewGuid().ToString()))
Push-Location $demo
try {
    Set-Content -Encoding ascii total.py 'def total(xs): return sum(xs)'
    python -I -B $a scan "Check empty totals"
    Get-Content total.py
    $plan = python -I -B $a plan "Check empty totals" --existing --criterion "Empty input gives zero" | ConvertFrom-Json
    $id = $plan.goal.id
    python -I -B $a start $id verify
    python -I -B $a check $id verify -- python -c "from total import total; assert total([]) == 0"
    python -I -B $a status $id
} finally {
    Pop-Location
}
```

The status should be achieved. The demo directory retains the JSON record and example. A second criterion would require another check with --index 2 before the separator. See the [operator guide](../core/operator.md) for recovery, review, approvals and replanning.
