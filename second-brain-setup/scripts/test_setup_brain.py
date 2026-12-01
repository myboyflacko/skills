"""Behavioral checks for setup; all brain content stays in temporary directories."""

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("setup_brain.py")
SPEC = importlib.util.spec_from_file_location("setup_brain", SCRIPT)
setup_brain = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(setup_brain)


class SetupBrainTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.root = self.base / "personal brain"

    def run_setup(self, target=None):
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(target or self.root)],
            cwd=self.base,
            capture_output=True,
            text=True,
        )

    def initialize(self):
        result = self.run_setup()
        self.assertEqual(result.returncode, 0, result.stderr)

    def snapshot(self):
        return {
            str(path.relative_to(self.base)): (path.read_bytes(), path.stat().st_mtime_ns)
            for path in self.base.rglob("*")
            if path.is_file() and not path.is_symlink()
        }

    def test_creates_direct_target_and_repeats_without_changes(self):
        result = self.run_setup()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("created: 15, unchanged: 0", result.stdout)
        self.assertIn(str(self.root), result.stdout)
        self.assertFalse((self.root / "wiki").exists())
        self.assertFalse((self.root / "second-brain").exists())
        self.assertFalse((self.root / ".git").exists())
        self.assertEqual({path.name for path in self.root.iterdir() if path.is_dir()}, {*setup_brain.AREAS, "raw"})
        before = self.snapshot()
        result = self.run_setup()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("created: 0, unchanged: 15", result.stdout)
        self.assertEqual(before, self.snapshot())

    def test_relative_target_and_missing_parents(self):
        result = self.run_setup(Path("new") / "nested" / "brain")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.base / "new/nested/brain/index.md").is_file())
        self.assertIn(str(self.base / "new/nested/brain"), result.stdout)

    def test_requires_explicit_target(self):
        result = subprocess.run([sys.executable, str(SCRIPT)], cwd=self.base, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(list(self.base.iterdir()), [])

    def test_preserves_curated_extensions_raw_sources_and_unrelated_files(self):
        self.initialize()
        index = self.root / "index.md"
        index.write_text(index.read_text().replace("## Evidence", "- [[HOBBIES_INDEX]] — hobbies\n\n## Evidence"))
        hobbies = self.root / "hobbies"
        hobbies.mkdir()
        (hobbies / "HOBBIES_INDEX.md").write_text("# Hobbies\n")
        identity_index = self.root / "identity/IDENTITY_INDEX.md"
        identity_index.write_text(identity_index.read_text().replace(setup_brain.EMPTY_AREA, "- [[identity_profile]] — current profile"))
        (self.root / "identity/identity_profile.md").write_text(
            "---\ntitle: Profile\ncreated: 2026-10-02\nupdated: 2026-10-02\n"
            "tags: [personal]\nsources: [raw/new-age.md]\n---\n\nAge: 26.\n"
        )
        (self.root / "raw/old-age.md").write_text("Flacko is 25.\n")
        (self.root / "raw/new-age.md").write_text("Flacko is 26.\n")
        (self.root / "raw/document.pdf").write_bytes(b"original binary evidence\x00\xff")
        (self.root / "personal-notes.txt").write_text("Unrelated notes.\n")
        tags = self.root / "TAGS.md"
        with tags.open("a") as destination:
            destination.write("| personal | Personal context |\n| writing | Writing techniques |\n")
        log = self.root / "log.md"
        with log.open("a") as destination:
            destination.write(
                "\n## [2026-10-02] update | identity_profile\n\n"
                "Recorded raw/new-age.md; updated [[identity_profile]].\n\n"
                "## [2026-10-02] remove | ideas_old-project\n\n"
                "Removed the obsolete page and repaired its index.\n"
            )
        before = self.snapshot()
        result = self.run_setup()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(before, self.snapshot())

    def test_repairs_missing_structure_without_rewriting_content(self):
        self.initialize()
        (self.root / "ideas/IDEAS_INDEX.md").unlink()
        (self.root / "ideas").rmdir()
        before = self.snapshot()
        result = self.run_setup()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("created: 1, unchanged: 14", result.stdout)
        after = self.snapshot()
        self.assertTrue(before.items() <= after.items())
        self.assertTrue((self.root / "ideas/IDEAS_INDEX.md").is_file())

    def test_reports_all_conflicts_and_writes_nothing(self):
        self.root.mkdir()
        (self.root / "SCHEMA.md").write_text("An unrelated schema.\n")
        (self.root / "TAGS.md").write_text("An unrelated registry.\n")
        (self.root / "projects").write_text("A file where a directory belongs.\n")
        before = self.snapshot()
        result = self.run_setup()
        self.assertEqual(result.returncode, 1)
        for path in ("SCHEMA.md", "TAGS.md", "projects"):
            self.assertIn(str(self.root / path), result.stderr)
        self.assertIn("no changes made", result.stderr)
        self.assertEqual(before, self.snapshot())
        self.assertFalse((self.root / "raw").exists())

    def test_rejects_file_target_and_file_parent(self):
        target = self.base / "file"
        target.write_text("Preserve this.\n")
        for path in (target, target / "brain"):
            with self.subTest(path=path):
                result = self.run_setup(path)
                self.assertEqual(result.returncode, 1)
                self.assertIn("not a directory", result.stderr)
                self.assertEqual(target.read_text(), "Preserve this.\n")

    def test_rejects_symlink_target_and_ancestor(self):
        outside = self.base / "outside"
        outside.mkdir()
        self.root.symlink_to(outside, target_is_directory=True)
        for path in (self.root, self.root / "child"):
            with self.subTest(path=path):
                result = self.run_setup(path)
                self.assertEqual(result.returncode, 1)
                self.assertIn("symbolic link", result.stderr)
                self.assertEqual(list(outside.iterdir()), [])

    def test_rejects_managed_file_and_directory_symlinks(self):
        self.root.mkdir()
        outside = self.base / "outside"
        outside.mkdir()
        (self.root / "raw").symlink_to(outside, target_is_directory=True)
        schema = self.base / "external-schema.md"
        schema.write_bytes((setup_brain.REFERENCE_ROOT / "SCHEMA.md").read_bytes())
        (self.root / "SCHEMA.md").symlink_to(schema)
        before = self.snapshot()
        result = self.run_setup()
        self.assertEqual(result.returncode, 1)
        self.assertIn(str(self.root / "raw"), result.stderr)
        self.assertIn(str(self.root / "SCHEMA.md"), result.stderr)
        self.assertEqual(before, self.snapshot())
        self.assertEqual(list(outside.iterdir()), [])

    def test_rejects_malformed_extensions_without_filling_missing_files(self):
        self.initialize()
        files = setup_brain.load_managed_files(self.root)
        bad_extensions = {
            "TAGS.md": [
                b"| Writing | Invalid uppercase |\n",
                b"| writing | First |\n| writing | Duplicate |\n",
                b"| writing | |\n",
            ],
            "log.md": [
                b"\n## [2026-02-30] update | invalid-date\n\nBody.\n",
                b"\n## [2026-10-02] unsupported | action\n\nBody.\n",
            ],
        }
        (self.root / "people/PEOPLE_INDEX.md").unlink()
        for name, suffixes in bad_extensions.items():
            path = self.root / name
            for suffix in suffixes:
                with self.subTest(name=name, suffix=suffix):
                    path.write_bytes(files[path] + suffix)
                    before = self.snapshot()
                    result = self.run_setup()
                    self.assertEqual(result.returncode, 1)
                    self.assertIn(str(path), result.stderr)
                    self.assertEqual(before, self.snapshot())
                    self.assertFalse((self.root / "people/PEOPLE_INDEX.md").exists())
            path.write_bytes(files[path])

    def test_rejects_missing_root_routes_and_malformed_area_navigation(self):
        self.initialize()
        for relative in ("index.md", "identity/IDENTITY_INDEX.md"):
            with self.subTest(relative=relative):
                path = self.root / relative
                original = path.read_bytes()
                if relative == "index.md":
                    path.write_text(path.read_text().replace("[[IDENTITY_INDEX]]", "[[UNKNOWN_INDEX]]"))
                else:
                    path.write_text(path.read_text().replace(setup_brain.EMPTY_AREA, "Unindexed personal content."))
                before = self.snapshot()
                result = self.run_setup()
                self.assertEqual(result.returncode, 1)
                self.assertEqual(before, self.snapshot())
                path.write_bytes(original)


if __name__ == "__main__":
    unittest.main()
