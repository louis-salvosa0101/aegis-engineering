import re
from pathlib import Path
import tempfile
import tomllib
import unittest
from unittest.mock import patch
from engine.capabilities import metadata
from engine.model import ROOT
from scripts.manage import package, apply


class Contracts(unittest.TestCase):
    def test_package(self):
        files, names = package()
        self.assertEqual(len(names), 20)
        for path, data in files.items():
            if path.endswith(".toml"):
                agent = tomllib.loads(data.decode())
                self.assertEqual(set(agent), {"name", "description", "developer_instructions"})
                for topic in ("Inputs", "Verification", "Boundaries", "Handoff"):
                    self.assertIn(topic, agent["developer_instructions"])
            if path.endswith("SKILL.md"):
                text = data.decode()
                name, desc = metadata(text)
                self.assertEqual(name, path.split("/")[1])
                self.assertTrue(desc)
                for topic in ("Procedure", "Output", "Verification", "Failure handling"):
                    self.assertIn("## " + topic, text)

    def test_installer_stops_on_concurrent_change(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            file = root / "shared"
            file.write_bytes(b"concurrent edit")
            for replacement in (None, b"new"):
                with self.assertRaises(ValueError):
                    apply(root, {"guidance": file}, {"guidance": replacement}, {"guidance": b"old"})
                self.assertEqual(file.read_bytes(), b"concurrent edit")

    def test_rollback_allows_retry(self):
        from scripts import manage
        original = manage.write
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            paths = {"one": root / "aegis/engine/file", "two": root / "other"}
            def fail_second(path, data):
                if path == paths["two"]:
                    raise OSError("transient failure")
                original(path, data)
            with patch.object(manage, "write", fail_second), self.assertRaises(OSError):
                apply(root, paths, {"one": b"one", "two": b"two"}, dict.fromkeys(paths))
            self.assertFalse((root / "aegis").exists())
            apply(root, paths, {"one": b"one", "two": b"two"}, dict.fromkeys(paths))
            self.assertEqual(paths["one"].read_bytes(), b"one")

    def test_markdown_links(self):
        for file in ROOT.rglob("*.md"):
            for link in re.findall(r"\]\(([^):#]+)\)", file.read_text(encoding="utf-8")):
                self.assertTrue((file.parent / link).exists(), f"{file} -> {link}")
