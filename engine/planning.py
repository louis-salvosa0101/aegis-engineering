"""Compose activities from signals and revise only affected branches."""
import re
from copy import deepcopy

from .state import event
from .model import VERSION, descendants, needed, order, require, task, validate

DOMAINS = [
    ("database", r"\b(database|schema|sql|storage|migrations?|postgres\w*|sqlite)\b", "persistence and migration behavior"),
    ("backend", r"\b(api|server|backend|endpoint\w*|microservice\w*|service|fastapi|express|django|flask)\b", "service contracts and errors"),
    ("mobile", r"\b(ios|android|mobile|flutter|react-native|expo|swift|kotlin)\b", "device behavior and lifecycle"),
    ("desktop", r"\b(desktop|electron|tauri|winui)\b", "desktop integration and packaging"),
    ("frontend", r"\b(ui|website|web|frontend|react|vue|angular|svelte|screen|dashboard|form|page|css)\b", "interface behavior and accessibility"),
    ("ai", r"\b(ai|ml|llm|inference|model training|chatbot|embedding\w*|torch)\b", "model behavior and evaluation set"),
    ("devops", r"\b(ci|infrastructure|pipeline|deployment|docker|kubernetes|terraform)\b", "infrastructure and recovery"),
]


def estimate(tasks, goal):
    for node in tasks.values():
        scope = len(goal["criteria"]) if node["id"] == "verify" else len(node["deps"])
        node["complexity"] = ("high" if node["approval"] or scope > 3 else
                              "medium" if node["write"] or scope > 1 else "low")


def compose(goal, context, *, existing=False, lessons=()):
    intent, risks = goal["intent"], goal["risks"]
    text = " ".join([goal["request"], goal["outcome"], *goal["requirements"]]).lower()
    domains = [(name, scope) for name, pattern, scope in DOMAINS if re.search(pattern, text)]
    if not domains:
        hints = " ".join([*context["frameworks"], *context["matches"], *context["languages"]]).lower()
        domains = [(n, s) for n, p, s in DOMAINS if re.search(p, hints)][:1]
    large = intent == "product" or len(domains) >= 3 or len(goal["requirements"]) >= 5
    mode = ("critical" if risks else "comprehensive" if large else
            "lightweight" if existing or intent in ("fix", "review") else "standard")
    tasks = {}

    def add(key, agent, skill, scope, gate, reason, deps=(), write=False, tools=()):
        tasks[key] = task(key, agent, skill, scope, gate, reason, deps, write=write,
                          approval=bool(write and risks), tools=tools)
        return key

    base = []
    toolset = list(dict.fromkeys(context["builds"].values())) or ["workspace"]
    if goal["questions"]:
        base = [add("clarify", "goal-interpreter", "goal-driven-engineering",
                    "Resolve " + " ".join(goal["questions"]), "Record decisions with their source",
                    "Ambiguity affects acceptance")]
    if existing:
        pass  # A confirmed existing solution needs only the original acceptance checks.
    elif intent == "review":
        base = [add("review", "code-reviewer", "independent-code-review", goal["outcome"],
                    "Trace findings to paths, impacts and reproduction steps", "Requested assessment", base)]
    else:
        if context["matches"] or (context["languages"] and intent in ("feature", "refactor")):
            base = [add("trace", "context-analyst", "context-analysis",
                        "Trace existing behavior and reuse points", "Identify the actual gap or show existing coverage",
                        "Existing code may satisfy part or all of the goal", base)]
        if large:
            base = [add("spec", "product-analyst", "specification-engineering",
                        "Define users, journeys, constraints and exclusions", "Map journeys to observable criteria",
                        "Multiple decisions affect the product contract", base)]
        if intent in ("performance", "fix", "refactor") or "baseline" in lessons:
            perf = intent == "performance"
            base = [add("baseline", "performance-engineer" if perf else "qa-engineer",
                        "evaluation-engineering" if perf else "tdd-workflow",
                        "Measure a representative workload" if perf else "Characterize behavior before edits",
                        "Record workload, environment and timings" if perf else "Record reproducer and prior behavior",
                        "Need a comparison before changing behavior", base, tools=toolset)]
        design = []
        if large or len(domains) > 1:
            design.append(add("architecture", "architect", "architecture-design",
                              "Set boundaries and integration contracts", "Trace data flow and a failure path",
                              "Multiple components must interoperate", base))
        if (large or re.search(r"\b(design|ux|layout|accessibility)\b", text)) and any(
                n in ("frontend", "desktop", "mobile") for n, _ in domains):
            design.append(add("interface", "ui-ux-designer", "architecture-design",
                              "Map interaction, states and accessibility", "Check keyboard or touch and error recovery",
                              "Users interact with this surface", base))
        base = design or base
        if large:
            base = [add("plan", "workflow-architect", "implementation-planning",
                        "Sequence vertical slices and prepare test strategy", "Identify owners and integration checks",
                        "Cross-component changes need an integration plan", base)]
        if risks:
            base = [add("risk", "security-reviewer", "security-review", "Assess " + ", ".join(risks),
                        "Describe exposure, safe test environment and rollback", "Consequential scope", base)]
        if intent != "release":
            assignments = domains or [("execution-controller", "requested behavior")]
            for name, area in assignments:
                agent = name + "-engineer" if domains else name
                key = "implement" if len(assignments) == 1 else name
                base = [add(key, agent, "agent-execution", f"{goal['outcome']} ({area})",
                            f"Demonstrate {area} against relevant requirements",
                            f"Own {area} and preserve adjacent contracts", base, True, toolset)]
        if intent == "performance":
            base = [add("compare", "performance-engineer", "evaluation-engineering",
                        "Repeat baseline on integrated change", "Compare measured delta and output parity",
                        "A speed claim needs a controlled comparison", base, tools=toolset)]
        checks = []
        if context["tests"] or large or intent in ("fix", "refactor") or "regression" in lessons:
            checks.append(add("regression", "qa-engineer", "tdd-workflow",
                              "Exercise affected behavior and adjacent cases", "Report actual cases and results",
                              "Prevent regressions in the affected surface", base, tools=toolset))
        if mode != "lightweight" or "review" in lessons:
            checks.append(add("review", "code-reviewer", "independent-code-review",
                              "Challenge the integrated diff", "Resolve or report counterexamples and gaps",
                              "Check assumptions independently", base))
        base = checks or base
    if risks or (large and not existing):
        base = [add("security", "security-reviewer", "security-review",
                    "Inspect trust boundaries and sensitive paths", "Check denial paths and data exposure",
                    "Review residual risk before acceptance", base)]
    if not existing and intent in ("release", "product"):
        base = [add("release", "devops-engineer", "release-engineering",
                    "Prepare release and perform only explicitly requested authorized actions",
                    "Check artifact, target, rollback and smoke results", "Distribution is in scope", base, True, toolset)]
    add("verify", "verification-agent", "evaluation-engineering", goal["outcome"],
        "Check every original success criterion", "Determine goal satisfaction", base, tools=toolset)
    estimate(tasks, goal)
    return validate(dict(schema=1, version=VERSION, goal=goal, context=context, mode=mode, tasks=tasks,
                         history=[], outcome="inconclusive", lessons=list(lessons)))


def reset(node):
    node.update(status="pending", evidence=[], report="", authorization="")


def revise(state, changes, reason):
    """Apply an atomic graph patch. Null removes a node. Lists replace dependencies."""
    needed(reason)
    proposed = deepcopy(state)
    tasks = proposed["tasks"]
    require(isinstance(changes, dict) and changes and not any(n["status"] == "running" for n in tasks.values()), "Pause work before replanning")
    before = state["tasks"]
    affected = descendants(before, changes)
    for key, patch in changes.items():
        if patch is None:
            require(key != "verify" and key in tasks, "Cannot remove task")
            del tasks[key]
            continue
        allowed = {"agent", "skill", "scope", "gate", "reason", "deps", "write", "approval", "tools"}
        require(set(patch) <= ({"deps"} if key == "verify" else allowed), "Invalid patch fields")
        if key in tasks:
            require(not tasks[key]["approval"] or patch.get("approval", True), "Cannot waive approval")
            require(not tasks[key]["write"] or patch.get("write", True), "Cannot demote a writer")
            tasks[key].update(patch)
        else:
            require({"write", "approval", "deps"} <= patch.keys(), "New tasks need write, approval and deps")
            tasks[key] = task(key, **patch)
        if tasks[key]["write"] and state["goal"]["risks"]:
            tasks[key]["approval"] = True
    order(tasks)
    affected |= descendants(tasks, changes)
    for key in affected & tasks.keys():
        reset(tasks[key])
        tasks[key]["external"] = None
    event(proposed, "replan", reason=reason, changes=changes,
          previous={k: before[k] for k in affected & before.keys()})
    proposed["outcome"] = "inconclusive"
    estimate(tasks, proposed["goal"])
    validate(proposed)
    state.update(proposed)
    return state
