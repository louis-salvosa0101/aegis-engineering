"""Host integration tests use disposable configuration and project directories."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from engine.model import ROOT
from scripts.manage import package


class Hosts(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="aegis hosts ")
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.project = self.base / "demo"
        self.project.mkdir()
        self.claude = self.base / ".claude"
        self.claude.mkdir()
        self.opencode = self.base / ".config" / "opencode"
        self.opencode.mkdir(parents=True)
        self.env = dict(os.environ, CLAUDE_CONFIG_DIR=str(self.claude),
                        OPENCODE_CONFIG_DIR=str(self.opencode),
                        CODEX_HOME=str(self.base / "absent-codex"))

    def invoke(self, *args, ok=True, env=None):
        proc = subprocess.run([sys.executable, "-I", "-B", *args], cwd=self.project,
                              env=env or self.env, text=True, capture_output=True, timeout=30)
        self.assertEqual(proc.returncode == 0, ok, proc.stderr + proc.stdout)
        return proc.stdout if ok else proc.stderr

    def manage(self, action, target, **kwargs):
        extra = ["--project", self.project] if target == "portable" else []
        return self.invoke(ROOT / "scripts/manage.py", action, "--target", target, *extra, **kwargs)

    def workflow(self, folder, host):
        def run(*args):
            return json.loads(self.invoke(folder / "aegis/aegis.py", *args))
        plan = run("plan", "Check project guidance exists", "--existing", "--criterion", "Guidance present")
        goal = plan["goal"]["id"]
        brief = run("brief", goal, "verify")
        self.assertIn("Handoff", brief["role"])
        self.assertIn("## Procedure", brief["procedure"])
        self.assertEqual(brief["status"], "ready")
        handoff = run("start", goal, "verify")
        self.assertEqual(handoff["host"], host)
        self.assertEqual(handoff["agent"], "aegis-verification-agent")
        self.assertTrue(Path(handoff["skill_file"]).is_file())
        self.assertEqual(Path(handoff["role_file"]).stem, handoff["agent"])
        result = run("check", goal, "verify", "--", sys.executable, "-c",
                     "from pathlib import Path; assert Path('AGENTS.md').is_file()")
        self.assertEqual(result["outcome"], "achieved")

    def test_portable_without_clients(self):
        original = b"# Team instructions\r\n"
        shared = self.project / "AGENTS.md"
        shared.write_bytes(original)
        env = dict(self.env, PATH="")
        for action in ("install", "install", "update", "doctor"):
            self.manage(action, "portable", env=env)
        self.assertEqual(shared.read_bytes().count(b"BEGIN AEGIS"), 1)
        self.assertIn(".aegis/portable/aegis/aegis.py", shared.read_text())
        self.project = self.project.rename(self.base / "relocated project")
        shared = self.project / "AGENTS.md"
        self.manage("doctor", "portable", env=env)
        self.workflow(self.project / ".aegis/portable", "portable")
        self.manage("uninstall", "portable", ok=False)
        self.invoke(ROOT / "scripts/manage.py", "uninstall", "--target", "portable",
                    "--project", self.project, "--confirmed", env=env)
        self.assertEqual(shared.read_bytes(), original)
        self.assertFalse((self.base / "absent-codex").exists())
        self.assertTrue(list((self.project / ".aegis").glob("g*.json")))

    def test_claude_format(self):
        files, names = package("claude")
        self.assertEqual(len(names), 20)
        for name in names:
            body = files[f"agents/{name}.md"].decode()
            self.assertTrue(body.startswith(f"---\nname: {name}\ndescription: "))
            self.assertIn("\n---\n\nRole and activation", body)
            self.assertNotIn("Codex permissions", body)
        self.assertEqual(sum(k.startswith("skills/") for k in files), 13)

    @unittest.skipUnless(shutil.which("claude"), "Claude Code CLI required")
    def test_claude_install(self):
        guidance = self.claude / "CLAUDE.md"
        guidance.write_bytes(b"Existing preferences\n")
        (self.project / "AGENTS.md").write_text("Run tests")
        (self.project / "CLAUDE.md").write_text("Run lint")
        for action in ("install", "doctor", "update"):
            self.manage(action, "claude")
        self.assertIn("aegis/aegis.py", guidance.read_text())
        scan = json.loads(self.invoke(self.claude / "aegis/aegis.py", "scan", "Check instructions"))
        self.assertEqual(scan["instructions"]["CLAUDE.md"], ["lint"])
        self.workflow(self.claude, "claude")
        self.invoke(ROOT / "scripts/manage.py", "uninstall", "--target", "claude", "--confirmed")
        self.assertEqual(guidance.read_bytes(), b"Existing preferences\n")
        self.assertFalse((self.claude / "agents/aegis-architect.md").exists())

    def test_opencode_format(self):
        files, names = package("opencode")
        self.assertEqual(len(names), 20)
        for name in names:
            body = files[f"agents/{name}.md"].decode()
            self.assertTrue(body.startswith(f"---\nname: {name}\ndescription: "))
            self.assertIn("\nmode: subagent\n---\n\nRole and activation", body)
        self.assertEqual(sum(k.startswith("skills/") for k in files), 13)

    @unittest.skipUnless(shutil.which("opencode"), "OpenCode CLI required")
    def test_opencode_install(self):
        guidance = self.opencode / "AGENTS.md"
        guidance.write_bytes(b"Existing preferences\n")
        (self.project / "AGENTS.md").write_text("Run tests")
        for action in ("install", "doctor", "update"):
            self.manage(action, "opencode")
        self.assertIn("aegis/aegis.py", guidance.read_text())
        self.assertIn("mode: subagent", (self.opencode / "agents/aegis-architect.md").read_text())
        self.workflow(self.opencode, "opencode")
        self.invoke(ROOT / "scripts/manage.py", "uninstall", "--target", "opencode", "--confirmed")
        self.assertEqual(guidance.read_bytes(), b"Existing preferences\n")
        self.assertFalse((self.opencode / "agents/aegis-architect.md").exists())

    @unittest.skipUnless(shutil.which("opencode"), "OpenCode CLI required")
    def test_opencode_duplicate_name(self):
        other = self.opencode / "agents/team/other.md"
        other.parent.mkdir(parents=True)
        other.write_text("---\nname: aegis-architect\ndescription: Mine\nmode: subagent\n---\n")
        self.assertIn("Duplicate agent name", self.manage("install", "opencode", ok=False))
        self.assertFalse((self.opencode / "AGENTS.md").exists())

    @unittest.skipUnless(shutil.which("claude"), "Claude Code CLI required")
    def test_claude_duplicate_name(self):
        other = self.claude / "agents/team/other.md"
        other.parent.mkdir(parents=True)
        other.write_text("---\nname: aegis-architect\ndescription: Mine\n---\n")
        self.assertIn("Duplicate agent name", self.manage("install", "claude", ok=False))
        self.assertFalse((self.claude / "CLAUDE.md").exists())
