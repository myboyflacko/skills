"""Exercise the scaffold CLI in isolated temporary repositories."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/init_arch.py"
SCHEMA = SCRIPT.parents[1] / "assets/SCHEMA.md"


class ScaffoldTests(unittest.TestCase):
    def run_cli(self, repository, graph_id="test-system", name="Test System"):
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(repository), "--id", graph_id, "--name", name],
            capture_output=True,
            text=True,
        )

    def snapshot(self, repository):
        directory = Path(repository) / ".arch"
        return {
            str(path.relative_to(directory)): path.read_bytes()
            for path in directory.rglob("*")
            if path.is_file()
        }

    def test_scaffold_contract_and_deterministic_bytes(self):
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            self.assertEqual(self.run_cli(first).returncode, 0)
            self.assertEqual(self.run_cli(second).returncode, 0)
            files = self.snapshot(first)
            self.assertEqual(files, self.snapshot(second))
            self.assertEqual(set(files), {"SCHEMA.md", "goal.md", "glossary.md", "graph.json", "adr/.gitkeep"})
            self.assertEqual(files["SCHEMA.md"], SCHEMA.read_bytes())
            graph = json.loads(files["graph.json"])
            self.assertEqual(graph["version"], 7)
            self.assertEqual(graph["id"], "test-system")
            self.assertIsNone(graph["owner"])
            block, = graph["nodes"]
            self.assertEqual(block, {"id": "system", "type": "block", "name": "Test System", "context": "goal.md", "connections": []})
            for key in ("goal", "glossary"):
                self.assertIn(graph["knowledge"][key], files)
            self.assertEqual(graph["knowledge"]["adrs"], [])
            self.assertTrue(files["graph.json"].endswith(b"\n"))

    def test_reuses_empty_directory(self):
        with tempfile.TemporaryDirectory() as repository:
            (Path(repository) / ".arch").mkdir()
            self.assertEqual(self.run_cli(repository).returncode, 0)

    def test_existing_model_is_preserved_on_repeat(self):
        with tempfile.TemporaryDirectory() as repository:
            self.assertEqual(self.run_cli(repository).returncode, 0)
            before = self.snapshot(repository)
            self.assertNotEqual(self.run_cli(repository, "different").returncode, 0)
            self.assertEqual(before, self.snapshot(repository))

    def test_arbitrary_existing_content_is_preserved(self):
        with tempfile.TemporaryDirectory() as repository:
            directory = Path(repository) / ".arch"
            directory.mkdir()
            (directory / "notes.md").write_bytes(b"keep me")
            self.assertNotEqual(self.run_cli(repository).returncode, 0)
            self.assertEqual(self.snapshot(repository), {"notes.md": b"keep me"})

    def test_symlink_destination_is_rejected(self):
        with tempfile.TemporaryDirectory() as repository, tempfile.TemporaryDirectory() as external:
            (Path(repository) / ".arch").symlink_to(external, target_is_directory=True)
            self.assertNotEqual(self.run_cli(repository).returncode, 0)
            self.assertEqual(list(Path(external).iterdir()), [])

    def test_invalid_arguments_leave_repository_untouched(self):
        with tempfile.TemporaryDirectory() as repository:
            for graph_id, name in [("Invalid ID", "Test"), ("test", " "), ("test", "one\ntwo")]:
                with self.subTest(graph_id=graph_id, name=name):
                    self.assertNotEqual(self.run_cli(repository, graph_id, name).returncode, 0)
                    self.assertFalse((Path(repository) / ".arch").exists())

    def test_file_destination_is_rejected(self):
        with tempfile.TemporaryDirectory() as repository:
            destination = Path(repository) / ".arch"
            destination.write_bytes(b"keep me")
            self.assertNotEqual(self.run_cli(repository).returncode, 0)
            self.assertEqual(destination.read_bytes(), b"keep me")


if __name__ == "__main__":
    unittest.main()
