"""Shared lifecycle for personal Codex, Claude Code and OpenCode installs and portable projects."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.capabilities import metadata
from engine.context import linked
from engine.model import VERSION, require
from engine.state import lock

BEGIN = b"<!-- BEGIN AEGIS ENGINEERING -->"
END = b"<!-- END AEGIS ENGINEERING -->"
MANIFEST = "aegis/manifest.json"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def safe(path):
    for p in (path, *path.parents):
        if p.exists() or p.is_symlink():
            require(not linked(p), f"Refusing link or junction at {p}")
    return path


def read(path):
    safe(path)
    if not path.exists():
        return None
    require(path.is_file(), f"File conflict at {path}")
    return path.read_bytes()


def package(target="codex"):
    files = {}
    for pattern in ("VERSION", "aegis.py", "engine/*.py", "core/operator.md", "core/principles/*.md",
                    "core/templates/*"):
        for source in ROOT.glob(pattern):
            files["aegis/" + source.relative_to(ROOT).as_posix()] = source.read_bytes()
    required = {"VERSION", "aegis.py", "core/operator.md", "core/principles/engineering.md"}
    required.update(f"engine/{name}.py" for name in (
        "__init__", "__main__", "goal", "context", "model", "planning", "capabilities",
        "execution", "verification", "state"))
    require(all(files.get("aegis/" + name) for name in required), "Missing essential controller file")
    names = set()
    for source in (ROOT / "agents").glob("*.toml"):
        agent = tomllib.loads(source.read_text(encoding="utf-8"))
        name = "aegis_" + source.stem.replace("-", "_")
        require(agent["name"] == name and name not in names and agent["description"]
                and agent["developer_instructions"], f"Invalid agent {source}")
        if target == "codex":
            files[f"agents/{name}.toml"] = source.read_bytes()
        else:
            name = "aegis-" + source.stem
            description = json.dumps(agent["description"], ensure_ascii=False)
            mode = "mode: subagent\n" if target == "opencode" else ""
            header = f"---\nname: {name}\ndescription: {description}\n{mode}---\n\n"
            files[f"agents/{name}.md"] = (header + agent["developer_instructions"]).encode()
        names.add(name)
    for source in (ROOT / "skills").glob("*/SKILL.md"):
        name, desc = metadata(source.read_text(encoding="utf-8"))
        require(name == source.parent.name and re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name)
                and len(name) <= 64 and 0 < len(desc) <= 1024, f"Invalid skill {source}")
        files[f"skills/{name}/SKILL.md"] = source.read_bytes()
    require(len(names) == 20 and sum(k.startswith("skills/") for k in files) == 13, "Incomplete package")
    return files, names


def write(path, data):
    safe(path)
    if data is None:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        temp.write(data)
    try:
        os.replace(temp.name, path)
    finally:
        Path(temp.name).unlink(missing_ok=True)


def apply(home, paths, changes, baseline):
    before = {k: baseline[k] for k in changes}
    for k, data in before.items():
        require(read(paths[k]) == data, f"Changed after preflight: {k}")
    backup = home / "aegis-backups" / uuid4().hex
    for k, data in before.items():
        if data is not None:
            write(backup / k, data)
    if backup.exists():
        print("Backup", backup)
    missing = {folder for k in changes for folder in paths[k].parents if not folder.exists()}
    done = []
    try:
        for k, data in changes.items():
            require(read(paths[k]) == before[k], f"Concurrent change to {k}")
            write(paths[k], data)
            done.append(k)
    except BaseException:
        for k in reversed(done):
            write(paths[k], before[k])
        for folder in sorted(missing, key=lambda p: len(p.parts), reverse=True):
            try:
                safe(folder).rmdir()
            except OSError:
                pass
        raise


def conflicts(home, skills, paths, names, target):
    config = read(home / "config.toml") if target == "codex" else None
    if config is not None:
        print("Existing config.toml preserved")
        configured = tomllib.loads(config.decode("utf-8-sig")).get("agents", {})
        require(not names.intersection(configured), "Agent name already registered in config.toml")
    pattern = "*.toml" if target == "codex" else "**/*.md"
    for other in (home / "agents").glob(pattern):
        if other not in paths.values():
            body = read(other).decode("utf-8-sig")
            name = tomllib.loads(body).get("name") if target == "codex" else metadata(body)[0]
            if not name and target == "opencode":
                name = other.relative_to(home / "agents").with_suffix("").as_posix()
            require(name not in names, f"Duplicate agent name at {other}")
    builtin = {k.split("/")[1] for k in paths if k.startswith("skills/")}
    for root in {skills, home / "skills"}:
        for other in root.glob("*/SKILL.md"):
            if other in paths.values():
                continue
            if linked(other) or linked(other.parent):
                require(other.parent.name not in builtin, f"Linked skill name conflict at {other}")
                print(f"Skipped metadata for linked third-party skill {other.parent.name}")
                continue
            with safe(other).open("rb") as f:
                name, _ = metadata(f.read(4096).decode("utf-8-sig", errors="replace"))
            require(name not in builtin, f"Duplicate skill name at {other}")


def manage(action, home, skills, target="codex"):
    files, names = package(target)
    skill_location = "skills" if target == "portable" else str(skills)
    paths = {k: skills / k[7:] if k.startswith("skills/") else home / k for k in files}
    paths[MANIFEST] = home / MANIFEST
    raw = read(paths[MANIFEST])
    baseline = {MANIFEST: raw}
    old = json.loads(raw) if raw is not None else {}
    require(raw is None or old.get("schema") == 1, "Invalid manifest")
    require(old or action == "install", "Aegis is not installed")
    if old:
        require(old.get("target", "codex") == target, "Different host already installed here")
        print("Installed version", old["version"])
        require(Path(old["skills"]) == Path(skill_location), "Skills root differs from recorded installation")
        require(isinstance(old["files"], dict) and old["files"] and all(
                re.fullmatch(r"[a-f0-9]{64}", value) for value in old["files"].values()), "Invalid ownership hashes")
        require(set(old["files"]) <= files.keys(), "Unknown managed path. Use matching distribution")
    elif (home / "aegis").exists():
        raise ValueError("Unmanaged aegis directory. Resolve the conflict first")
    if action != "uninstall":
        conflicts(home, skills, paths, names, target)
    for k in files:
        current = baseline[k] = read(paths[k])
        recorded = old.get("files", {}).get(k)
        if recorded:
            require(current is not None and digest(current) == recorded, f"Missing or edited managed file {k}")
        else:
            require(current is None, f"Unmanaged file conflict at {paths[k]}")
            if k.startswith("skills/"):
                require(not paths[k].parent.exists() or not any(paths[k].parent.iterdir()),
                        f"Occupied skill folder {paths[k].parent}")
    base = home.parent.parent if target == "portable" else home
    override = read(home / "AGENTS.override.md") if target == "codex" else None
    guidance = "CLAUDE.md" if target == "claude" else "AGENTS.md"
    if override and override.strip():
        guidance = "AGENTS.override.md"
    if old:
        if action != "uninstall":
            require(old["guidance"] == guidance, "Active guidance file changed")
        guidance = old["guidance"]
    allowed = {"claude": ("CLAUDE.md",), "portable": ("AGENTS.md",), "opencode": ("AGENTS.md",),
               "codex": ("AGENTS.md", "AGENTS.override.md")}
    require(guidance in allowed[target], "Invalid guidance path")
    paths[guidance] = base / guidance
    original = baseline[guidance] = read(paths[guidance])
    content = original or b""
    content.decode("utf-8-sig")
    launcher = home / "aegis/aegis.py"
    location = launcher.relative_to(base) if target == "portable" else launcher
    template = (ROOT / "core/global-AGENTS.md").read_text(encoding="utf-8")
    rendered = template.replace("{controller}", location.as_posix()).strip()
    block = BEGIN + b"\n" + rendered.encode() + b"\n" + END
    if old:
        require(content.count(BEGIN) == content.count(END) == 1, "Missing or duplicate guidance markers")
        start = content.index(BEGIN)
        end = content.index(END) + len(END)
        require(digest(content[start:end]) == old["block"], "Edited managed guidance")
        prefix, suffix = content[:start], content[end:]
    else:
        require(BEGIN not in content and END not in content, "Unmanaged guidance marker")
        prefix, suffix = content + (b"\n\n" if content else b""), b"\n"
    new = dict(schema=1, version=VERSION, target=target, skills=skill_location, guidance=guidance,
               created=old.get("created", original is None), separator=old.get("separator", bool(content)),
               block=digest(block), files={k: digest(data) for k, data in files.items()})
    owned = set(old.get("directories", []))
    candidates = {k: paths[k].parent for k in files if k.startswith("skills/")}
    require(owned <= candidates.keys(), "Unrecognized skill directories")
    new["directories"] = sorted(owned | {k for k, p in candidates.items() if not p.exists()})
    if action == "doctor":
        require(new == old, "Distribution, manifest or version mismatch")
        print(f"Healthy Aegis {VERSION}, {len(files)} managed files. Active file {guidance}")
        return
    if action == "uninstall":
        if old["separator"] and prefix.endswith(b"\n\n"):
            prefix = prefix[:-2]
        remaining = prefix + suffix.removeprefix(b"\n")
        changes = {k: None for k in old["files"]}
        changes[guidance] = None if old["created"] and not remaining else remaining
        changes[MANIFEST] = None
    else:
        if old and action == "install":
            require(new == old, "Distribution changed. Use the update action for the same target")
            print("Already installed and intact")
            return
        changes = dict(files)
        changes[guidance] = prefix + block + suffix
        changes[MANIFEST] = json.dumps(new, indent=2).encode()
    print(f"{action} Aegis {VERSION} for {target} in {home}, guidance {paths[guidance]}")
    apply(home, paths, changes, baseline)
    if action == "uninstall":
        folders = {paths[k].parent for k in old["files"] if k.startswith("aegis/") or k in owned}
        folders.update([home / "aegis/core", home / "aegis"])
        for folder in sorted(folders, key=lambda p: len(p.parts), reverse=True):
            try:
                folder.rmdir()  # Never recursively remove unrelated content.
            except OSError:
                pass
    print("Done")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("install", "update", "doctor", "uninstall"))
    parser.add_argument("--target", choices=("codex", "claude", "opencode", "portable"), default="codex")
    parser.add_argument("--confirmed", action="store_true")
    parser.add_argument("--project", type=Path, help="Existing project for portable mode")
    parser.add_argument("--claude-home", type=Path)
    parser.add_argument("--opencode-home", type=Path)
    parser.add_argument("codex_paths", nargs="*", help="Optional Codex home and skills directory")
    args = parser.parse_args()
    target, action = args.target, args.action
    require(action != "uninstall" or args.confirmed, "Confirmation required. Supply --confirmed")
    require(not args.codex_paths or (target == "codex" and len(args.codex_paths) == 2),
            "Provide both paths for Codex only")
    require(not args.claude_home or target == "claude", "--claude-home requires --target claude")
    require(not args.opencode_home or target == "opencode", "--opencode-home requires --target opencode")
    require(bool(args.project) == (target == "portable"), "Use --project with --target portable only")
    if target == "portable":
        require(args.project.is_dir(), "Specify an existing project")
        home = args.project / ".aegis/portable"
        skills = home / "skills"
    elif target == "claude":
        home = Path(args.claude_home or os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
        skills = home / "skills"
    elif target == "opencode":
        config = Path(os.environ["XDG_CONFIG_HOME"]) / "opencode" if os.environ.get("XDG_CONFIG_HOME") \
            else Path.home() / ".config" / "opencode"
        home = Path(args.opencode_home or os.environ.get("OPENCODE_CONFIG_DIR") or config)
        skills = home / "skills"
    else:
        home, skills = args.codex_paths or (os.environ.get("CODEX_HOME") or Path.home() / ".codex",
                                           Path.home() / ".agents/skills")
    home, skills = [safe(Path(os.path.abspath(p))) for p in (home, skills)]
    require(home != skills and home / "aegis" not in [skills, *skills.parents], "Overlapping roots")
    if target != "portable" and action != "uninstall":
        exe = shutil.which(target)
        require(exe, f"{target} CLI missing from PATH")
        key = {"codex": "CODEX_HOME", "claude": "CLAUDE_CONFIG_DIR",
               "opencode": "OPENCODE_CONFIG_DIR"}[target]
        result = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=15,
                                env={**os.environ, key: str(home)})
        print(result.stdout.strip())
        require(result.returncode == 0, f"{target} CLI check failed")
    if action == "install":
        home.mkdir(parents=True, exist_ok=True)
        if target == "portable":
            ignore = home.parent / ".gitignore"
            if read(ignore) is None:
                with ignore.open("x", encoding="ascii") as stream:
                    stream.write("*\n")
    require(home.is_dir(), "Missing host directory")
    if action == "doctor":
        manage(action, home, skills, target)
    else:
        safe(home / ".aegis-install.lock")
        with lock(home, ".aegis-install.lock"):
            manage(action, home, skills, target)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        sys.exit(f"Aegis: {exc}")
