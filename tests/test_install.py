"""All lifecycle calls use disposable homes, including the child Codex process."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from engine.model import ROOT


@unittest.skipUnless(shutil.which("powershell") and shutil.which("codex"), "Windows PowerShell and Codex required")
class Lifecycle(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="aegis test ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.home = self.root / ".codex"
        self.home.mkdir()
        self.skills = self.root / ".agents/skills"
        self.src = self.root / "package"
        for name in ("agents", "skills", "scripts", "core", "engine"):
            shutil.copytree(ROOT / name, self.src / name, ignore=shutil.ignore_patterns("__pycache__"))
        for name in ("VERSION", "aegis.py"):
            shutil.copy(ROOT / name, self.src)
        self.manifest = self.home / "aegis/manifest.json"
        self.env = dict(os.environ, CODEX_HOME=str(self.home), USERPROFILE=str(self.root),
                        HOME=str(self.root), PYTHONDONTWRITEBYTECODE="1")

    def script(self, action, *extra, ok=True, answer=""):
        proc = subprocess.run(["powershell", "-NoProfile", "-File", self.src / "scripts" / (action + ".ps1"),
                               "-CodexHome", self.home, "-SkillsHome", self.skills, *extra],
                              cwd=self.root, env=self.env, input=answer, capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode == 0, ok, proc.stdout + proc.stderr)
        return proc.stdout + proc.stderr

    def test_lifecycle(self):
        existing = {self.home / "AGENTS.md": b"user instructions\r\n",
                    self.home / "config.toml": b'[mcp_servers.local]\ncommand="fixture"\n',
                    self.home / "auth.json": b'{"fixture":true}',
                    self.home / "agents/custom.toml": b'name="other"',
                    self.skills / "third-party/SKILL.md": b"---\nname: third-party\ndescription: Fixture\n---\nKeep"}
        for p, data in existing.items():
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
        self.script("install")
        self.assertIn("Already installed", self.script("install"))
        self.script("doctor")
        project = self.root / "example"
        project.mkdir()
        installed = self.home / "aegis/aegis.py"
        output = subprocess.check_output([sys.executable, "-I", "-B", installed, "plan",
                                          "Build a desktop application"], cwd=project, env=self.env)
        plan = json.loads(output)
        self.assertEqual(plan["mode"], "comprehensive")
        patch = project / "patch.json"
        patch.write_text(json.dumps({"spec": {"skill": "third-party"}}))
        attempt = subprocess.run([sys.executable, "-I", "-B", installed, "replan", plan["goal"]["id"],
                                  "avoid external bypass", patch], cwd=project, env=self.env,
                                 capture_output=True, text=True)
        self.assertEqual(attempt.returncode, 2)
        self.assertIn("Unknown built-in skill", attempt.stderr)
        (self.src / "VERSION").write_text("2.0.1")
        self.script("doctor", ok=False)
        self.script("update")
        self.assertEqual(json.loads(self.manifest.read_text())["version"], "2.0.1")
        self.script("doctor")
        self.assertTrue(list((self.home / "aegis-backups").glob("*/aegis/VERSION")))
        self.script("uninstall", answer="NO\n")
        self.assertTrue(self.manifest.exists())
        extra = self.skills / "agent-execution/keep.txt"
        extra.write_text("unrelated")
        self.script("uninstall", "-Yes")
        self.assertFalse(installed.exists())
        self.assertFalse(self.manifest.exists())
        self.assertTrue(extra.exists())
        for p, data in existing.items():
            self.assertEqual(p.read_bytes(), data)

    def test_conflict_and_drift(self):
        collision = self.skills / "security-review/SKILL.md"
        collision.parent.mkdir(parents=True)
        collision.write_text("mine")
        self.script("install", ok=False)
        self.assertFalse(self.manifest.exists())
        self.assertEqual(collision.read_text(), "mine")
        collision.unlink()
        override = self.home / "AGENTS.override.md"
        override.write_bytes(b"Global override")
        self.script("install")
        self.assertIn(b"BEGIN AEGIS", override.read_bytes())
        collision.write_text("local change")
        for action in ("doctor", "update", "uninstall"):
            self.script(action, *(["-Yes"] if action == "uninstall" else []), ok=False)
        self.assertEqual(collision.read_text(), "local change")
        self.assertTrue(self.manifest.exists())

    def test_incomplete_checkout(self):
        (self.src / "aegis.py").unlink()
        result = self.script("install", ok=False)
        self.assertIn("Missing essential controller file", result)
        self.assertFalse(self.manifest.exists())

    def test_powershell_parser(self):
        code = """
        Get-ChildItem scripts/*.ps1 | ForEach-Object {
            $errors=$null
            [void][System.Management.Automation.Language.Parser]::ParseFile($_.FullName,[ref]$null,[ref]$errors)
            if ($errors.Count) { throw $errors }
        }
        """
        subprocess.run(["powershell", "-NoProfile", "-Command", code], check=True, cwd=self.src, env=self.env)
