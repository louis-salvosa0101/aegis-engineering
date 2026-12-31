"""Draft interpretation. The host agent refines the observable contract in context."""
import re
from uuid import uuid4

from .model import needed

RISK = {
    "destructive": r"\b(delete|drop|erase|wipe|destroy|truncate|purge|irreversible|remove (?:all |the )?(?:data|records?|files?|tables?|accounts?))\b",
    "production": r"\b(prod|production|deploy\w*|publish|go live)\b",
    "access or sensitive data": r"\b(auth|authentication|authorization|authenticate|sign[ -]?in|login|credentials?|secrets?|permissions?|passwords?|tokens?|access control|security|payments?|personal data|pii|oauth\w*)\b",
    "cost": r"\b(bill\w*|paid|purchase|expensive|provision\w*|spend)\b",
}


def interpret(request, *, outcome=None, criteria=(), constraints=(), assumptions=(), risks=(),
              requirements=(), questions=(), intent=None):
    request = needed(request)
    goal = needed(outcome or request)
    text = " ".join([request, goal, *requirements, *criteria]).lower()
    objective = (outcome or request).lower()
    kinds = [
        ("review", r"^(review|audit|inspect|assess|explain|analy[sz]e)\b"),
        ("performance", r"slow|latency|performance|optimi[sz]|speed up|throughput|faster"),
        ("fix", r"\b(bug|fix|crash\w*|broken|regression|fails?|failure|debug)\b"),
        ("release", r"^(?:please )?(deploy|publish|release|roll out)\b|\b(?:prepare|package|cut|ship)\b.{0,40}\b(?:release|rollout|deployment)\b"),
        ("product", r"^(?:please )?(build|create|develop)\s+(?:an? )?(?:\w+ ){0,2}(?:mobile|desktop|web)\b"),
        ("product", r"\b(from scratch|greenfield|new (?:\w+ ){0,2}(?:app(?:lication)?|service|platform|system)|(?:create|build|develop) (?:an? )?(?:\w+ ){0,3}(?:app(?:lication)?|platform|system|saas|service|website|cli|game|api))\b"),
        ("refactor", r"refactor|moderni[sz]|restructure"),
    ]
    kind = intent or next((k for k, pattern in kinds if re.search(pattern, objective)), "feature")
    extra = {
        "fix": "Exercise the original failing input and a neighboring valid case",
        "performance": "Compare the same workload before and after with unchanged output",
        "refactor": "Compare public behavior and errors against the original contract",
        "review": "Ground findings in inspected paths and identify gaps in coverage",
        "release": "Verify the candidate artifact and recovery procedure",
        "product": "Exercise the primary journey and a failure path",
        "feature": "Exercise a boundary case and check related existing behavior",
    }
    detected = [name for name, pattern in RISK.items() if re.search(pattern, text)]
    limits = re.findall(r"\b(?:without|must|do not|only|avoid|keep|under)\b[^.;\n]*", request, re.I)
    missing = list(questions)
    if len(request.split()) < 3 and not criteria and not outcome:
        missing.append("Which target and observable result define success?")
    return dict(id="g" + uuid4().hex[:12], request=request, outcome=goal, intent=kind,
                requirements=list(requirements) or [s.strip() for s in re.split(r"[;\n]", goal) if s.strip()],
                constraints=list(dict.fromkeys([*constraints, *limits])),
                assumptions=list(assumptions) or ["Preserve unrelated behavior and existing conventions"],
                criteria=list(criteria) or [goal, extra[kind]],
                questions=missing, risks=list(dict.fromkeys([*detected, *risks])))
