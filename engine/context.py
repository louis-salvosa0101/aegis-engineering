"""Bounded inspection. Never execute project configuration or retain source snippets."""
import os
import re
import shutil
import stat
from collections import Counter
from pathlib import Path

LANG = dict(py="Python", js="JavaScript", ts="TypeScript", tsx="TypeScript", jsx="JavaScript",
            kt="Kotlin", swift="Swift", cs="C#", rs="Rust", go="Go", java="Java", rb="Ruby",
            cpp="C++", c="C", php="PHP", sql="SQL", dart="Dart", vue="Vue", ps1="PowerShell",
            html="HTML", css="CSS", scala="Scala", ex="Elixir", lua="Lua", sh="Shell")
BUILD = {"package.json": "npm", "pyproject.toml": "python", "requirements.txt": "python",
         "go.mod": "go", "Cargo.toml": "cargo", "Makefile": "make", "pom.xml": "mvn",
         "build.gradle": "gradle", "build.gradle.kts": "gradle", "Dockerfile": "docker",
         "pubspec.yaml": "flutter", "Gemfile": "bundle", "composer.json": "composer",
         "CMakeLists.txt": "cmake", "pnpm-lock.yaml": "pnpm", "yarn.lock": "yarn"}
SKIP = {"vendor", "node_modules", "dist", "build", "target", "coverage", "__pycache__", "venv"}
FRAME = r"\b(react-native|react|vue|angular|next|express|django|flask|fastapi|flutter|electron|spring|svelte|tauri|expo|torch)\b"


def linked(path):
    return path.is_symlink() or bool(getattr(path.lstat(), "st_file_attributes", 0) &
                                     stat.FILE_ATTRIBUTE_REPARSE_POINT)


def sample(path, size=8192):
    with path.open("rb") as stream:
        return stream.read(size).decode("utf-8-sig", errors="replace")


def inspect(root, request):
    root = Path(root).resolve()
    words = set(re.findall(r"[a-z0-9]{3,}", request.lower())) - set(
        "the for from with and new add fix build app bug this that users should".split())
    languages, scores = Counter(), Counter()
    docs, instructions, tests, builds, areas = [], {}, [], {}, set()
    frameworks, tools = set(), {"git"}
    seen = sampled = directories = 0
    for folder, sub, files in os.walk(root):
        directories += 1
        sub[:] = sorted(d for d in sub if d not in SKIP and not d.startswith(".")
                        and not linked(Path(folder) / d))
        if directories > 200 or seen >= 1200:
            break
        for name in sorted(files):
            if seen >= 1200:
                break
            seen += 1
            path = Path(folder) / name
            if name.startswith(".") or linked(path) or not path.is_file():
                continue
            rel = path.relative_to(root).as_posix()
            ext = path.suffix.lstrip(".").lower()
            if name in ("AGENTS.md", "AGENTS.override.md", "CLAUDE.md", "CLAUDE.local.md"):
                # Record actionable topics without persisting the instructions themselves.
                data = sample(path).lower()
                instructions[rel] = [w for w in ("test", "build", "lint", "security", "deploy")
                                     if w in data]
            if ext in ("md", "rst"):
                docs.append(rel)
            if name in BUILD or ext in ("csproj", "sln"):
                tool = BUILD.get(name, "dotnet")
                tools.add(tool)
                builds[rel] = tool
                frameworks.update(re.findall(FRAME, sample(path).lower()))
            if ext not in LANG:
                continue
            languages[LANG[ext]] += 1
            areas.add(rel.split("/")[0] if "/" in rel else ".")
            if re.search(r"(^|[./_-])(tests?|specs?|e2e)([./_-]|$)|test\.", rel.lower()):
                tests.append(rel)
            score = sum(4 for w in words if w in rel.lower())
            if sampled < 90 or (score and sampled < 140):
                data = sample(path).lower()
                sampled += 1
                score += sum(1 for w in words if w in data)
            if score:
                scores[rel] = score
    claude = root / ".claude"
    if claude.is_dir() and not linked(claude):
        extra = claude / "CLAUDE.md"
        if extra.is_file() and not linked(extra):
            data = sample(extra).lower()
            instructions[".claude/CLAUDE.md"] = [w for w in ("test", "build", "lint", "security", "deploy")
                                                  if w in data]
    return dict(languages=dict(languages), frameworks=sorted(frameworks), areas=sorted(areas)[:30],
                builds=dict(list(builds.items())[:30]), instructions=instructions, docs=docs[:16],
                tests=tests[:20], matches=[p for p, _ in scores.most_common(12)],
                tools={name: bool(shutil.which(name)) for name in sorted(tools)},
                scanned=seen, truncated=seen >= 1200 or directories > 200 or sampled >= 90)
