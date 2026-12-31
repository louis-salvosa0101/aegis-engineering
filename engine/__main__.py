"""Command surface for coding agents and local inspection."""
import argparse
import json
from pathlib import Path
import sys

from . import capabilities, execution, verification
from .context import inspect
from .goal import interpret
from .model import SKILLS, VERSION, needed, profile, require, results
from .planning import compose, revise
from .state import directory, event, insights, load, lock, save


def parser():
    p = argparse.ArgumentParser(prog="aegis")
    p.add_argument("--version", action="version", version=VERSION)
    commands = p.add_subparsers(dest="action", required=True)
    plan = commands.add_parser("plan", help="Create a local workflow from an objective")
    plan.add_argument("request")
    plan.add_argument("--outcome")
    plan.add_argument("--intent", choices="review fix feature performance product refactor release".split())
    for option in "criterion constraint assumption risk requirement question".split():
        plan.add_argument("--" + option, action="append", default=[])
    plan.add_argument("--existing", action="store_true", help="Evidence suggests verification only")
    plan.add_argument("--learn", action="store_true", help="Include suggestions from project history")
    commands.add_parser("insights")
    commands.add_parser("scan").add_argument("request")
    for action in ("status show replan recover start approve report failed blocked retry check observe "
                   "skills inspect select fallback brief").split():
        sub = commands.add_parser(action)
        sub.add_argument("id")
        if action not in ("status", "show", "replan", "recover"):
            sub.add_argument("task")
        if action in ("approve", "report", "failed", "blocked", "retry", "replan", "recover", "fallback"):
            sub.add_argument("note")
        if action == "replan":
            sub.add_argument("patch", type=Path)
        if action in ("check", "observe"):
            sub.add_argument("--index", type=int, default=1, help="One-based success criterion")
        if action == "check":
            sub.add_argument("--timeout", default=300, type=int)
        if action == "observe":
            sub.add_argument("method", choices=["human", "review"])
            sub.add_argument("result", choices=["pass", "fail", "unknown"])
            for field in ("how", "proof", "uncertainty", "failure"):
                sub.add_argument("--" + field, required=field != "failure", default="")
        if action in ("inspect", "select"):
            sub.add_argument("path")
        if action == "select":
            sub.add_argument("digest")
            sub.add_argument("benefit")
            sub.add_argument("--reviewed", required=True, action="store_true")
    return p


def run(args, argv):
    action = args.action
    if action == "scan":
        return inspect(Path.cwd(), args.request)
    if action == "insights":
        return insights()
    if action == "plan":
        goal = interpret(args.request, outcome=args.outcome, intent=args.intent, criteria=args.criterion,
                         constraints=args.constraint, risks=args.risk, requirements=args.requirement,
                         assumptions=args.assumption, questions=args.question)
        context = inspect(Path.cwd(), goal["request"])
        hints = insights()["suggestions"] if args.learn else []
        state = compose(goal, context, existing=args.existing, lessons=hints)
        event(state, "planned", existing=args.existing, lessons=hints)
        execution.refresh(state)
        save(state)
        return state
    state = load(args.id)
    if action == "show":
        return state
    if action == "status":
        return execution.summary(state)
    if action == "recover":
        response = execution.recover(state, args.note)
    elif action == "replan":
        revise(state, json.loads(args.patch.read_text(encoding="utf-8-sig")), args.note)
        response = execution.summary(state)
    else:
        key = args.task
        node = state["tasks"][key]
        if action == "brief":
            role = profile(node["agent"])
            instructions = role.read_text(encoding="utf-8")
            if role.suffix == ".toml":
                import tomllib
                instructions = tomllib.loads(instructions)["developer_instructions"]
            return dict(goal=state["goal"]["outcome"], task=key, scope=node["scope"],
                        status=node["status"], dependencies={k: state["tasks"][k]["status"] for k in node["deps"]},
                        write=node["write"], approval_required=node["approval"],
                        constraints=state["goal"]["constraints"], risks=state["goal"]["risks"],
                        checks=list(results(state, key)), role=instructions,
                        procedure=(SKILLS / node["skill"] / "SKILL.md").read_text(encoding="utf-8"))
        if action in ("check", "observe"):
            require(node["status"] in ("running", "needs_review"), "Start task before checking")
            require(1 <= args.index <= len(results(state, key)), "Invalid criterion")
            evidence = (verification.command(argv, args.timeout) if action == "check" else
                        verification.observation(args.method, args.how, args.proof, args.result,
                                                 args.uncertainty, args.failure))
            response = execution.dispatch(state, key, "evidence", evidence=evidence, index=args.index)
            response["last_check"] = evidence
        elif action in ("skills", "inspect", "select"):
            query = node["scope"] + " " + state["goal"]["request"]
            reg = capabilities.registry(state["context"], query)
            if action == "skills":
                return reg
            item = next((v for v in reg["external"] if v["path"] == args.path), None)
            require(item, "Unavailable candidate. Continue with built-in skill")
            if action == "inspect":
                return capabilities.inspect_candidate(item)
            require(node["status"] in ("pending", "ready", "approved"), "Select before starting")
            node["external"] = capabilities.select(item, args.digest, args.benefit)
            event(state, "selected", task=key, item=node["external"])
            response = node["external"]
        elif action == "fallback":
            event(state, "fallback", task=key, note=needed(args.note))
            node["external"] = None
            response = dict(skill=node["skill"])
        else:
            response = execution.dispatch(state, key, action, getattr(args, "note", ""))
    save(state)
    return response


def main():
    tokens = sys.argv[1:]
    split = tokens.index("--") if "--" in tokens and tokens[0] == "check" else len(tokens)
    args = parser().parse_args(tokens[:split])
    try:
        if hasattr(args, "id"):
            from .model import identifier
            with lock(directory(), identifier(args.id) + ".lock"):
                response = run(args, tokens[split + 1:])
        else:
            response = run(args, [])
        print(json.dumps(response, indent=2))
        return 1 if response.get("last_check", {}).get("result", "pass") != "pass" else 0
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        print(f"Aegis: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
