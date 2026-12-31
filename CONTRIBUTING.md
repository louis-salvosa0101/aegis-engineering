# Contributing

Use Python 3.11 or newer. Run `python -m unittest discover -v` from the checkout. Full lifecycle tests need Windows PowerShell, Python and Codex on PATH. They copy the distribution into temporary homes. Never use a personal Codex installation for automated tests.

For a behavior change, add a failing example first. Include a case where the activity should be absent. Assert dependency order, evidence and permission handling. For installer changes, test collision, repeat installation, upgrade and removal with unrelated files present. Update the operator guide and compatibility notes alongside any contract changes. Keep example inputs synthetic and free of secrets.
