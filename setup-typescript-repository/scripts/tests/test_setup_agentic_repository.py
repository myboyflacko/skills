"""Safety checks; set RUN_NPM_INTEGRATION=1 to also exercise the real npm toolchain."""

import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SKILL_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = SKILL_ROOT / "scripts" / "setup_agentic_repository.py"
WIKI_SCRIPT = SKILL_ROOT.parent / "llm-wiki-setup" / "scripts" / "setup_wiki.py"
SPEC = importlib.util.spec_from_file_location("setup_typescript", SCRIPT)
setup = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(setup)


def arguments(root, **overrides):
    values = {
        "base_directory": root,
        "project_type": "app",
        "node_version": "24",
        "project_purpose": "Help maintainers automate routine work.",
        "goal": "Maintainers automate routine work reliably. Keep the project focused on local workflows.",
        "base_branch": "dev",
        "wiki_setup_script": WIKI_SCRIPT,
        "issue_tracker_name": None,
        "issue_tracker_access": None,
        "issue_tracker_project": None,
        "issue_tracker_team": None,
        "issue_tracker_workspace": None,
        "safety_rule": [],
        "creation_date": "2026-10-27",
    }
    values.update(overrides)
    return argparse.Namespace(**values)


class SetupSafetyTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.root = self.base / "Example_Project"
        self.root.mkdir()

    def test_preflight_preserves_agent_configuration_and_git_marker(self):
        for name in (".agents", ".claude", ".codex"):
            (self.root / name).mkdir()
            (self.root / name / "config").write_bytes(b"preserve\x00exactly\xff")
        (self.root / ".git").write_text("gitdir: /elsewhere/worktrees/example\n")
        setup.require_empty_repository(self.root)
        for name in (".agents", ".claude", ".codex"):
            self.assertEqual(
                (self.root / name / "config").read_bytes(), b"preserve\x00exactly\xff"
            )

    def test_preflight_rejects_every_project_file_including_hidden_files(self):
        for name in ("package.json", "README.md", ".gitignore", "src"):
            with self.subTest(name=name):
                entry = self.root / name
                entry.write_text("existing content")
                with self.assertRaises(setup.SetupError):
                    setup.require_empty_repository(self.root)
                self.assertEqual(entry.read_text(), "existing content")
                entry.unlink()

    def test_preflight_rejects_symlinked_git_and_agent_directories(self):
        for name in (".git", ".agents", ".claude", ".codex"):
            with self.subTest(name=name):
                entry = self.root / name
                entry.symlink_to(self.base / "missing", target_is_directory=True)
                with self.assertRaises(setup.SetupError):
                    setup.require_empty_repository(self.root)
                self.assertTrue(entry.is_symlink())
                entry.unlink()

    def test_preflight_rejects_agent_configuration_files(self):
        for name in (".agents", ".claude", ".codex"):
            with self.subTest(name=name):
                entry = self.root / name
                entry.write_text("existing configuration")
                with self.assertRaises(setup.SetupError):
                    setup.require_empty_repository(self.root)
                entry.unlink()

    def test_invalid_interview_values_are_rejected(self):
        for overrides in (
            {"goal": "Only one sentence."},
            {"project_purpose": "two\nlines"},
            {"issue_tracker_name": "Linear"},
            {"issue_tracker_project": "Example"},
            {"creation_date": "not-a-date"},
            {"safety_rule": [" "]},
        ):
            with self.subTest(overrides=overrides), self.assertRaises(setup.SetupError):
                setup.normalize_arguments(arguments(self.root, **overrides), self.root)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_package_name_is_derived_and_reserved_names_are_rejected(self):
        values = setup.normalize_arguments(arguments(self.root), self.root)
        self.assertEqual(values["project_name"], "Example_Project")
        self.assertEqual(values["package_name"], "example_project")
        for name in ("node_modules", "favicon.ico", "bad name"):
            with self.subTest(name=name), self.assertRaises(setup.SetupError):
                setup.normalize_arguments(arguments(self.root), self.base / name)

    def test_node_runtime_must_match_the_selection_and_minimum(self):
        for selected, active in (
            ("24", "v22.23.4"),
            ("22", "v22.12.0"),
            ("26", "v24.15.0"),
        ):
            with (
                self.subTest(selected=selected, active=active),
                mock.patch.object(setup.shutil, "which", return_value="tool"),
                mock.patch.object(setup, "run_command", return_value=active),
                self.assertRaises(setup.SetupError),
            ):
                setup.resolve_node_tools(self.root, selected)

    def test_missing_node_tools_leave_the_target_empty(self):
        with (
            mock.patch.object(setup.shutil, "which", return_value=None),
            self.assertRaises(setup.SetupError),
        ):
            setup.create_setup(arguments(self.root), self.root)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_dependency_and_verification_failures_roll_back_without_touching_configuration(
        self,
    ):
        configuration = self.root / ".codex"
        configuration.mkdir()
        preserved = configuration / "settings"
        preserved.write_bytes(b"private configuration\x00\xff")
        tools = self.base / "bin"
        tools.mkdir()
        node = tools / "node"
        node.write_text(f"#!{sys.executable}\nprint('v24.15.0')\n")
        node.chmod(0o755)
        npm = tools / "npm"
        environment = {
            **os.environ,
            "PATH": str(tools) + os.pathsep + os.environ.get("PATH", ""),
        }
        for failure in ("install", "typecheck"):
            with self.subTest(failure=failure):
                npm.write_text(
                    f"#!{sys.executable}\n"
                    "import sys\n"
                    "if sys.argv[1:] == ['--version']:\n"
                    "    print('11.17.0')\n"
                    f"elif {failure!r} in sys.argv[1:]:\n"
                    "    print('forced tool failure', file=sys.stderr)\n"
                    "    sys.exit(1)\n"
                )
                npm.chmod(0o755)
                with (
                    mock.patch.dict(os.environ, environment),
                    self.assertRaisesRegex(setup.SetupError, "forced tool failure"),
                ):
                    setup.create_setup(arguments(self.root), self.root)
                self.assertEqual({p.name for p in self.root.iterdir()}, {".codex"})
                self.assertEqual(
                    preserved.read_bytes(), b"private configuration\x00\xff"
                )

    def test_partial_publication_failure_restores_all_staged_files(self):
        stage = self.root / ".setup-stage"
        stage.mkdir()
        for name in ("first", "second"):
            (stage / name).write_text(name)
        rename = Path.rename

        def fail_second(path, target):
            if path == stage / "second":
                raise OSError("forced publication failure")
            return rename(path, target)

        with (
            mock.patch.object(Path, "rename", fail_second),
            self.assertRaisesRegex(setup.SetupError, "forced publication failure"),
        ):
            setup.publish(stage, self.root)
        self.assertEqual({p.name for p in self.root.iterdir()}, {stage.name})
        self.assertEqual({p.name for p in stage.iterdir()}, {"first", "second"})


@unittest.skipUnless(
    os.environ.get("RUN_NPM_INTEGRATION") == "1", "requires opt-in npm downloads"
)
class NpmIntegrationTests(unittest.TestCase):
    def test_all_project_types_install_build_and_run_real_tests(self):
        node_version = (
            subprocess.check_output(["node", "--version"], text=True)
            .strip()
            .split(".")[0][1:]
        )
        npm = shutil.which("npm")
        with tempfile.TemporaryDirectory(prefix="typescript-scaffolds-") as temporary:
            for project_type in setup.PROJECT_TYPES:
                with self.subTest(project_type=project_type):
                    root = Path(temporary) / f"example-{project_type}"
                    root.mkdir()
                    configuration = root / ".agents"
                    configuration.mkdir()
                    preserved = configuration / "settings"
                    preserved.write_bytes(b"preserved\x00\xff")
                    options = arguments(
                        root, node_version=node_version, project_type=project_type
                    )
                    if project_type == "library":
                        options.issue_tracker_name = "Linear"
                        options.issue_tracker_access = "connected tools"
                        options.issue_tracker_project = "Tools"
                        options.safety_rule = ["Keep customer data local."]
                    setup.create_setup(options, root)
                    self.assertEqual(preserved.read_bytes(), b"preserved\x00\xff")
                    self.assertFalse((root / "node_modules").exists())
                    self.assertFalse((root / "dist").exists())
                    self.assertFalse((root / ".git").exists())
                    self.assertEqual(
                        {p.name for p in (root / "tests").iterdir()}, {".gitkeep"}
                    )
                    self.assertEqual(
                        (root / ".nvmrc").read_text().strip(), node_version
                    )
                    self.assertIn(
                        options.goal,
                        (root / "wiki/project/project_goal.md").read_text(),
                    )
                    manifest = json.loads((root / "package.json").read_text())
                    lock = json.loads((root / "package-lock.json").read_text())
                    self.assertEqual(
                        manifest["devDependencies"],
                        lock["packages"][""]["devDependencies"],
                    )
                    agents = (root / "AGENTS.md").read_text()
                    if project_type == "library":
                        self.assertIn("## Issue Tracker", agents)
                        self.assertIn("## Safety", agents)
                        self.assertNotIn("- Team:", agents)
                        self.assertNotIn("- Workspace:", agents)
                    else:
                        self.assertNotIn("## Issue Tracker", agents)
                        self.assertNotIn("## Safety", agents)
                    with self.assertRaises(setup.SetupError):
                        setup.create_setup(options, root)

                    setup.run_command(
                        [npm, "ci", "--no-audit", "--no-fund"],
                        root,
                        "integration install",
                    )
                    empty_tests = subprocess.run(
                        [npm, "test"],
                        cwd=root,
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    self.assertNotEqual(
                        empty_tests.returncode,
                        0,
                        "empty test suites must fail by default",
                    )
                    source = "index" if project_type == "library" else "main"
                    test_body = 'import { expect, test } from "vitest";\n' + (
                        'import { greet } from "../src/index.js";\n'
                        'test("library can be consumed", () => { expect(greet("user")).toBe("Hello, user!"); });\n'
                        if project_type == "library"
                        else 'import { execFileSync } from "node:child_process";\n'
                        'test("compiled command starts", () => {\n'
                        '  const output = execFileSync(process.execPath, ["dist/main.js"], { encoding: "utf8" });\n'
                        f'  expect(output).toContain("Hello from example-{project_type}!");\n'
                        "});\n"
                    )
                    test_path = root / "tests" / "startup.test.ts"
                    test_path.write_text(test_body)
                    for command in (
                        [npm, "run", "build"],
                        [npm, "run", "typecheck"],
                        [npm, "test", "--", "tests/startup.test.ts"],
                    ):
                        setup.run_command(command, root, "integration verification")
                    self.assertTrue((root / f"dist/{source}.js").is_file())
                    if project_type != "library":
                        output = setup.run_command(
                            [npm, "run", "dev"], root, "source startup"
                        )
                        self.assertIn(f"Hello from example-{project_type}!", output)
                    if project_type == "library":
                        output = setup.run_command(
                            [
                                "node",
                                "--input-type=module",
                                "--eval",
                                f'import {{ greet }} from "{root.name}"; console.log(greet("consumer"));',
                            ],
                            root,
                            "package exports consumption",
                        )
                        self.assertIn("Hello, consumer!", output)


if __name__ == "__main__":
    unittest.main()
