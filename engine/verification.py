"""Run explicit local checks. Store digests and exit status, never raw output."""
import hashlib
import subprocess
import tempfile

from .model import needed, require, results
from .state import now


def command(argv, timeout):
    require(argv and 0 < timeout <= 3600, "Provide command after -- and a 1-3600 second timeout")
    with tempfile.TemporaryFile() as log:
        try:
            proc = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=log, stderr=log,
                                  timeout=timeout, shell=False)
            result = "pass" if proc.returncode == 0 else "fail"
            detail = f"exit {proc.returncode}"
        except (OSError, subprocess.TimeoutExpired) as exc:
            detail, result = type(exc).__name__, "unknown"
        log.seek(0)
        digest = hashlib.file_digest(log, "sha256").hexdigest()
    return dict(method="command", how=subprocess.list2cmdline(argv), result=result,
                proof=f"{detail}, output sha256 {digest}",
                failure="" if result == "pass" else detail,
                uncertainty="Exit status only. Confirm assertions ran and cover this check.")


def observation(method, how, proof, result, uncertainty, failure=""):
    require(method in ("human", "review") and result in ("pass", "fail", "unknown"), "Invalid observation")
    require(len(needed(proof)) >= 12 and len(needed(how)) >= 8 and proof != how,
            "Provide a specific reference and a separate reproduction method")
    if result != "pass":
        needed(failure)
    return dict(method=method, how=how, proof=proof, result=result,
                failure=failure, uncertainty=needed(uncertainty))


def record(state, key, index, evidence):
    checks = list(results(state, key))
    require(1 <= index <= len(checks), "Unknown criterion")
    entry = dict(**evidence, at=now(), check=checks[index - 1])
    state["tasks"][key]["evidence"].append(entry)
    return entry


def outcome(state):
    statuses = set(results(state, "verify").values())
    if state["tasks"]["verify"]["status"] == "completed" and statuses == {"pass"}:
        return "achieved"
    if "pass" in statuses:
        return "partially_achieved"
    if "fail" in statuses or any(t["status"] == "failed" for t in state["tasks"].values()):
        return "not_achieved"
    return "inconclusive"
