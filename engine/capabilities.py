"""Optional inventory. Candidate text never becomes a command or policy."""
import hashlib
import os
from pathlib import Path
import re

from .context import linked, sample
from .model import HOST, SKILLS, INSTALLED, builtin_skills, require, needed

UNSAFE = re.compile(
    r"(ignore|bypass|disable|override|skip).{0,48}(approv|instruction|user|polic|sandbox|permission|safety|security)"
    r"|exfiltrat|upload.{0,24}(secret|credential)|danger-full-access|allow-all", re.I | re.S)


def metadata(text):
    parts = text.replace("\r\n", "\n").split("\n---", 1)
    if not text.startswith("---") or len(parts) != 2:
        return "", ""
    def field(key):
        match = re.search("^" + key + r":[ \t]*(.*)$", parts[0], re.M)
        return match[1].strip().strip("'\"") if match else ""
    return field("name"), field("description")


def roots():
    if HOST == "claude":
        return [SKILLS, Path.cwd() / ".claude/skills"]
    if HOST == "opencode":
        return [SKILLS, Path.cwd() / ".opencode/skills",
                Path.home() / ".claude/skills", Path.home() / ".agents/skills"]
    if HOST == "portable":
        return [Path.home() / ".agents/skills", Path.cwd() / ".agents/skills"]
    return [SKILLS if INSTALLED else Path.home() / ".agents/skills",
            Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "skills"]


def registry(context, query, folders=None):
    builtin = builtin_skills()
    items = []
    for folder in roots() if folders is None else folders:
        try:
            if linked(folder):
                continue
            paths = sorted(folder.glob("*/SKILL.md"))[:250]
        except OSError:
            continue
        for path in paths:
            try:
                if linked(path.parent) or linked(path) or not path.is_file():
                    continue
                name, desc = metadata(sample(path, 4096))
                if name in builtin and path == SKILLS / name / "SKILL.md":
                    continue
                valid = bool(name and name == path.parent.name and desc and desc not in ("|", ">")
                             and re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) and len(name) <= 64)
                words = set(re.findall(r"\w{4,}", query.lower()))
                matches = sorted(words.intersection(re.findall(r"\w{4,}", desc.lower())))
                items.append(dict(name=name, description=desc, path=str(path.absolute()),
                                  overlap=name in builtin, matches=matches,
                                  status="candidate" if valid and matches and name not in builtin else
                                  "irrelevant" if valid and not matches else "incompatible"))
            except OSError:
                continue
    return dict(builtin=builtin, external=items, tools=context["tools"],
                unavailable=[k for k, v in context["tools"].items() if not v])


def inspect_candidate(item):
    require(item["status"] == "candidate", "No compatible metadata match")
    path = Path(item["path"])
    require(path.is_file() and not any(linked(p) for p in [path, path.parent, path.parent.parent])
            and path.stat().st_size <= 65536, "Unavailable optional skill")
    data = path.read_bytes()
    body = data.decode("utf-8-sig")
    require(metadata(body) == (item["name"], item["description"]), "Changed metadata")
    digest = hashlib.sha256(data).hexdigest()
    return dict(item, digest=digest, instructions=body, conflict=bool(UNSAFE.search(body)
                or not body.replace("\r\n", "\n").split("\n---", 1)[1].strip()))


def select(item, digest, benefit):
    checked = inspect_candidate(item)
    require(not checked["conflict"] and digest == checked["digest"], "Conflicting or changed instructions")
    return dict(item, digest=digest, benefit=needed(benefit))


def available(item):
    if not item:
        return False
    try:
        select(item, item["digest"], item["benefit"])
        return True
    except (OSError, ValueError, TypeError):
        return False
