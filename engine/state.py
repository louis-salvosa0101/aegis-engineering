"""Project-local snapshots with atomic replacement and single-writer locking."""
from contextlib import contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import tempfile

from .context import linked
from .model import identifier, require, results, validate


def now():
    return datetime.now(timezone.utc).isoformat()


def event(state, action, **fields):
    state["history"].append(dict(at=now(), event=action, **fields))


def directory():
    folder = Path.cwd() / ".aegis"
    folder.mkdir(mode=0o700, exist_ok=True)
    require(not linked(folder), "Refusing linked state directory")
    ignore = folder / ".gitignore"
    if not ignore.exists() and not ignore.is_symlink():
        try:
            with ignore.open("x", encoding="ascii") as stream:
                stream.write("*\n")
        except FileExistsError:
            pass
    return folder


def load(goal_id):
    path = directory() / (identifier(goal_id) + ".json")
    require(not linked(path), "Refusing linked state file")
    state = validate(json.loads(path.read_text(encoding="utf-8")))
    require(state["goal"]["id"] == goal_id, "Goal ID does not match its filename")
    return state


def save(state):
    validate(state)
    folder = directory()
    path = folder / (identifier(state["goal"]["id"]) + ".json")
    with tempfile.NamedTemporaryFile(mode="w", dir=folder, delete=False, encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
    try:
        os.replace(f.name, path)
    finally:
        Path(f.name).unlink(missing_ok=True)


@contextmanager
def lock(folder, name):
    path = folder / name
    if path.exists() or path.is_symlink():
        require(not linked(path), "Linked lock file")
    with path.open("a+b") as stream:
        if os.name == "nt":
            import msvcrt
            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield  # Closing the handle also releases the lock on process exit.


def insights():
    from collections import Counter
    failures, successes, gaps = Counter(), Counter(), Counter()
    revisions, patterns = Counter(), Counter()
    for file in directory().glob("g*.json"):
        state = load(file.stem)
        for item in state["history"]:
            if item["event"] in ("failed", "blocked"):
                failures[item["task"]] += 1
            if item["event"] == "replan":
                revisions.update(item["changes"].keys())
        if state["outcome"] == "achieved":
            successes[state["goal"]["intent"]] += 1
            patterns[", ".join(sorted(state["tasks"]))] += 1
        else:
            gaps.update([state["goal"]["intent"]] if any(
                v in ("missing", "unknown") for v in results(state, "verify").values()) else [])
    return dict(failures=failures, verified_intents=successes, incomplete_checks=gaps,
                revised_tasks=revisions, verified_activity_sets=patterns,
                suggestions=(["baseline", "regression"] if sum(failures.values()) >= 2 else [])
                + (["review"] if gaps else []))
