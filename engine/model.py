"""JSON contract shared by planning, persistence and execution."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION = (ROOT / "VERSION").read_text().strip()
MANIFEST = ROOT / "manifest.json"
INSTALLED = MANIFEST.is_file()
INSTALL = json.loads(MANIFEST.read_text(encoding="utf-8")) if INSTALLED else {}
HOST = INSTALL.get("target", "codex" if INSTALLED else "source")
SKILLS = (ROOT.parent / "skills" if HOST == "portable" else
          Path(INSTALL["skills"]) if INSTALLED else ROOT / "skills")


def builtin_skills():
    if INSTALLED:
        return sorted(k.split("/")[1] for k in INSTALL["files"]
                      if k.startswith("skills/"))
    return sorted(p.name for p in SKILLS.iterdir() if (p / "SKILL.md").is_file())


def profile(name):
    if INSTALLED:
        path = ("agents/aegis_" + name.replace("-", "_") + ".toml" if HOST == "codex"
                else f"agents/aegis-{name}.md")
        require(path in INSTALL["files"], "Unknown agent")
        return ROOT.parent / path
    return ROOT / "agents" / (name + ".toml")


STATES = {"pending", "ready", "running", "blocked", "failed", "completed", "needs_review", "approved"}
OUTCOMES = {"achieved", "partially_achieved", "not_achieved", "inconclusive"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def identifier(value):
    require(isinstance(value, str) and re.fullmatch(r"[a-z][a-z0-9_-]{0,63}", value), "Invalid ID")
    return value


def needed(value):
    require(isinstance(value, str) and value.strip(), "Expected non-empty text")
    return value.strip()


def task(key, agent, skill, scope, gate, reason, deps=(), *, write=False, approval=False, tools=()):
    require(isinstance(deps, (tuple, list)) and isinstance(tools, (tuple, list)), "Expected lists")
    return dict(id=identifier(key), agent=agent, skill=skill, scope=scope, gate=gate,
                reason=reason, deps=list(deps), write=write, approval=approval,
                tools=list(tools) or ["workspace"], status="pending", evidence=[],
                report="", authorization="", external=None, attempt=0)


def order(tasks):
    """Topological order, rejecting unknown edges and cycles."""
    result = []
    pending = set(tasks)
    while pending:
        ready = sorted(k for k in pending if set(tasks[k]["deps"]) <= set(result))
        require(ready, f"Cycle or unknown dependency among {sorted(pending)}")
        result.extend(ready)
        pending.difference_update(ready)
    return result


def descendants(tasks, keys):
    affected = set(keys)
    for k in order(tasks):
        if affected.intersection(tasks[k]["deps"]):
            affected.add(k)
    return affected


def validate(state):
    require(state["schema"] == 1 and state["outcome"] in OUTCOMES, "Unsupported record")
    g, tasks = state["goal"], state["tasks"]
    identifier(g["id"])
    for key in ("request", "outcome", "intent"):
        needed(g[key])
    for key in ("requirements", "constraints", "assumptions", "criteria", "risks", "questions"):
        require(isinstance(g[key], list), key)
        for item in g[key]:
            needed(item)
    require(g["intent"] in ("fix", "product", "feature", "review", "refactor", "release", "performance"),
            "Invalid intent")
    require(g["requirements"] and g["criteria"] and len(set(g["criteria"])) == len(g["criteria"]),
            "Provide distinct criteria")
    require(state["mode"] in ("lightweight", "standard", "comprehensive", "critical"), "Invalid mode")
    require(isinstance(state["context"], dict) and isinstance(state["history"], list), "Missing context/history")
    require("verify" in tasks and not tasks["verify"]["write"], "Missing final verification")
    skills = builtin_skills()
    connected = {"verify"}
    for key in reversed(order(tasks)):
        node = tasks[key]
        require(key in connected, "Every activity must lead to verification")
        connected.update(node["deps"])
        require(identifier(key) == node["id"] and node["status"] in STATES, "Invalid task")
        require(node["complexity"] in ("low", "medium", "high"), "Invalid complexity")
        for name in ("scope", "gate", "reason"):
            needed(node[name])
        require(profile(identifier(node["agent"])).is_file(), "Unknown agent")
        require(identifier(node["skill"]) in skills and (SKILLS / node["skill"] / "SKILL.md").is_file(),
                "Unknown built-in skill")
        require(isinstance(node["deps"], list) and len(set(node["deps"])) == len(node["deps"])
                and isinstance(node["tools"], list) and node["tools"], "Invalid dependencies/tools")
        for tool in node["tools"]:
            needed(tool)
        require(type(node["write"]) is bool and type(node["approval"]) is bool, "Expected boolean flags")
        require(isinstance(node["evidence"], list) and isinstance(node["report"], str)
                and isinstance(node["authorization"], str), "Invalid record fields")
        require(not (node["write"] and g["risks"]) or node["approval"], "Missing approval gate")
        if node["status"] in {"approved", "running", "completed", "needs_review"}:
            require(all(tasks[d]["status"] == "completed" for d in node["deps"]), "Unmet dependencies")
            require(not node["approval"] or node["authorization"], "Missing approval")
        for e in node["evidence"]:
            require(e["result"] in ("pass", "fail", "unknown") and e["method"] in
                    ("command", "human", "review"), "Invalid evidence")
            for field in ("check", "proof", "how", "uncertainty"):
                needed(e[field])
            if e["result"] == "fail":
                needed(e["failure"])
        if node["status"] == "completed":
            require(passed(state, key), "Missing passing evidence")
    require(state["outcome"] != "achieved" or tasks["verify"]["status"] == "completed", "Unverified")
    return state


def results(state, key):
    node = state["tasks"][key]
    checks = state["goal"]["criteria"] if key == "verify" else [node["gate"]]
    return {**dict.fromkeys(checks, "missing"),
            **{e["check"]: e["result"] for e in node["evidence"] if e["check"] in checks}}


def passed(state, key):
    return set(results(state, key).values()) == {"pass"}
