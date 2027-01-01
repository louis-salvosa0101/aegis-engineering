"""Transitions owned by the parent agent session."""
from .capabilities import available
from .model import HOST, SKILLS, profile, descendants, needed, order, passed, require, results
from .planning import reset
from .state import event
from .verification import outcome, record


def refresh(state):
    tasks = state["tasks"]
    for node in tasks.values():
        if node["status"] == "pending" and all(tasks[d]["status"] == "completed" for d in node["deps"]):
            node["status"] = "ready"
    state["outcome"] = outcome(state)
    return state


def summary(state):
    refresh(state)
    return dict(id=state["goal"]["id"], mode=state["mode"], outcome=state["outcome"],
                criteria=results(state, "verify"),
                tasks={k: ("awaiting_approval" if n["status"] == "ready" and n["approval"]
                           else n["status"]) for k in order(state["tasks"]) for n in [state["tasks"][k]]})


def dispatch(state, key, action, note="", *, evidence=None, index=1):
    tasks = state["tasks"]
    node = tasks[key]
    status = node["status"]
    running = [n for n in tasks.values() if n["status"] == "running"]
    if action == "approve":
        require(status == "ready" and node["approval"], "No pending approval")
        node.update(status="approved", authorization=needed(note))
    elif action == "start":
        require(status == ("approved" if node["approval"] else "ready"), "Not ready or missing approval")
        require(not running or not node["write"] and not any(n["write"] for n in running), "Writer conflict")
        node.update(status="running", attempt=node["attempt"] + 1)
        if node["external"] and not available(node["external"]):
            event(state, "fallback", task=key, skill=node["external"]["name"])
            node["external"] = None
        event(state, action, task=key, attempt=node["attempt"])
        goal = state["goal"]
        role = profile(node["agent"])
        name = role.stem if HOST in ("claude", "portable", "opencode") else "aegis_" + node["agent"].replace("-", "_")
        return dict(agent=name, skill=node["skill"], host=HOST,
                    role_file=str(role), skill_file=str(SKILLS / node["skill"] / "SKILL.md"),
                    scope=node["scope"], tools=node["tools"], write=node["write"],
                    complexity=node["complexity"], rationale=node["reason"], authorization=node["authorization"],
                    constraints=goal["constraints"], risks=goal["risks"], checks=list(results(state, key)),
                    inputs={d: tasks[d]["report"] for d in node["deps"]},
                    paths=state["context"]["matches"], enhancement=node["external"])
    elif action == "report":
        require(status in ("running", "needs_review"), "Task not active")
        node.update(report=needed(note), status="needs_review")
    elif action in ("failed", "blocked"):
        require(status in ("ready", "approved", "running", "needs_review"), "Task not active")
        node.update(status=action, authorization="", report=needed(note))
    elif action == "retry":
        require(status in ("failed", "blocked", "completed", "needs_review"), "No work to reopen")
        needed(note)
        affected = descendants(tasks, [key])
        require(not any(tasks[k]["status"] == "running" for k in affected), "Pause affected work")
        for k in sorted(affected):
            reset(tasks[k])
        event(state, "invalidate", tasks=sorted(affected))
    elif action == "evidence":
        require(status in ("running", "needs_review"), "Task not active")
        entry = record(state, key, index, evidence)
        event(state, "evidence", task=key, evidence=entry)
        node["status"] = "needs_review"
        if entry["result"] == "fail":
            return dispatch(state, key, "failed", entry["failure"])
        if passed(state, key):
            node["status"] = "completed"
            if not node["report"]:
                node["report"] = entry["proof"]
            event(state, "completed", task=key, report=node["report"])
        return summary(state)
    else:
        raise ValueError("Unknown transition")
    event(state, action, task=key, note=note)
    response = summary(state)
    if action in ("failed", "blocked"):
        if node["attempt"] > 1:
            advice = "Repeated failure. Stop retries and isolate the missing prerequisite or escalate."
        elif key == "verify" or not node["write"]:
            advice = "Trace the counterexample to the earliest affected prerequisite and reopen it."
        else:
            advice = "Inspect partial changes. Insert missing prerequisites or retry with a changed approach."
        response["recovery"] = dict(reason=note, action=advice,
                                    affected=sorted(descendants(tasks, [key])))
    return response


def recover(state, note):
    needed(note)
    for key, node in state["tasks"].items():
        if node["status"] == "running":
            node["status"] = "needs_review"
            event(state, "interrupted", task=key, note=note)
    return summary(state)
