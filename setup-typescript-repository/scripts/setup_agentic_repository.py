#!/usr/bin/env python3

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import UTC, date, datetime
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
REFERENCE_ROOT = SKILL_ROOT / "references"
PLACEHOLDER_PATTERN = re.compile(r"{{[A-Z0-9_]+}}")
PROJECT_NAME_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
PROJECT_TYPES = ("app", "cli", "library")
NODE_VERSIONS = ("22", "24", "26")
NODE_MINIMUMS = {"22": (22, 13, 0), "24": (24, 0, 0), "26": (26, 0, 0)}
PRESERVED_DIRECTORY_NAMES = frozenset((".agents", ".claude", ".codex"))
ALLOWED_ROOT_NAMES = frozenset((".git", *PRESERVED_DIRECTORY_NAMES))


class SetupError(RuntimeError):
    pass


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a verified TypeScript project and agentic repository scaffold."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    check_parser = subparsers.add_parser(
        "check", help="verify that the target contains no project files"
    )
    check_parser.add_argument(
        "base_directory", nargs="?", type=Path, default=Path.cwd()
    )

    create_parser = subparsers.add_parser(
        "create", help="create and verify the complete TypeScript repository scaffold"
    )
    create_parser.add_argument(
        "base_directory", nargs="?", type=Path, default=Path.cwd()
    )
    create_parser.add_argument("--wiki-setup-script", required=True, type=Path)
    create_parser.add_argument("--project-type", required=True, choices=PROJECT_TYPES)
    create_parser.add_argument("--node-version", required=True, choices=NODE_VERSIONS)
    create_parser.add_argument("--project-purpose", required=True)
    create_parser.add_argument("--goal", required=True)
    create_parser.add_argument("--base-branch", default="dev")
    create_parser.add_argument("--issue-tracker-name")
    create_parser.add_argument("--issue-tracker-access")
    create_parser.add_argument("--issue-tracker-project")
    create_parser.add_argument("--issue-tracker-team")
    create_parser.add_argument("--issue-tracker-workspace")
    create_parser.add_argument("--safety-rule", action="append", default=[])
    create_parser.add_argument("--date", dest="creation_date")

    return parser.parse_args()


def resolve_base_directory(path: Path) -> Path:
    base_directory = path.expanduser().resolve()
    if not base_directory.is_dir():
        raise SetupError(
            f"base directory does not exist or is not a directory: {base_directory}"
        )
    return base_directory


def validate_git_marker(base_directory: Path) -> None:
    marker = base_directory / ".git"
    if not os.path.lexists(marker):
        return
    if marker.is_symlink():
        raise SetupError(f"unsafe .git symbolic link: {marker}")
    if not marker.is_dir() and not marker.is_file():
        raise SetupError(f".git must be a directory or worktree file: {marker}")


def validate_preserved_directories(base_directory: Path) -> None:
    for name in sorted(PRESERVED_DIRECTORY_NAMES):
        path = base_directory / name
        if not os.path.lexists(path):
            continue
        if path.is_symlink():
            raise SetupError(f"unsafe preserved directory symbolic link: {path}")
        if not path.is_dir():
            raise SetupError(
                f"preserved agent configuration path must be a directory: {path}"
            )


def require_empty_repository(
    base_directory: Path, *, ignored_path: Path | None = None
) -> None:
    validate_git_marker(base_directory)
    validate_preserved_directories(base_directory)
    conflicts = [
        entry
        for entry in base_directory.iterdir()
        if entry.name not in ALLOWED_ROOT_NAMES
        and (ignored_path is None or entry != ignored_path)
    ]
    if conflicts:
        rendered = "\n".join(f"- {path}" for path in sorted(conflicts))
        raise SetupError(
            "target repository must contain no project files; only .git, .codex, .claude, "
            "and .agents entries are allowed; "
            f"no changes made:\n{rendered}"
        )


def clean_single_line(
    value: str | None, label: str, *, required: bool = False
) -> str | None:
    if value is None:
        if required:
            raise SetupError(f"{label} is required")
        return None
    cleaned = value.strip()
    if not cleaned:
        raise SetupError(f"{label} must not be empty")
    if "\n" in cleaned or "\r" in cleaned:
        raise SetupError(f"{label} must be a single line")
    return cleaned


def clean_goal(value: str) -> str:
    goal = " ".join(value.split())
    if not goal:
        raise SetupError("goal must not be empty")
    sentences = re.split(r"(?<=[.!?])\s+", goal)
    if not all(sentence.endswith((".", "!", "?")) for sentence in sentences):
        raise SetupError("goal sentences must end with '.', '!', or '?'")
    if not 2 <= len(sentences) <= 4:
        raise SetupError("goal must be a short paragraph of 2 to 4 sentences")
    return goal


def normalize_arguments(
    args: argparse.Namespace, base_directory: Path
) -> dict[str, object]:
    project_name = base_directory.name
    if PROJECT_NAME_PATTERN.fullmatch(project_name) is None:
        raise SetupError(
            "target directory basename must contain only letters, digits, '.', '_', or '-', "
            "and must start with a letter or digit"
        )
    package_name = project_name.lower()
    if len(package_name) > 214 or package_name in {"node_modules", "favicon.ico"}:
        raise SetupError("target directory basename is not a valid npm package name")

    values: dict[str, object] = {
        "project_name": project_name,
        "package_name": package_name,
        "project_type": args.project_type,
        "node_version": args.node_version,
        "project_purpose": clean_single_line(
            args.project_purpose, "project purpose", required=True
        ),
        "goal": clean_goal(args.goal),
        "base_branch": clean_single_line(
            args.base_branch, "base branch", required=True
        ),
        "issue_tracker_name": clean_single_line(
            args.issue_tracker_name, "issue tracker name"
        ),
        "issue_tracker_access": clean_single_line(
            args.issue_tracker_access, "issue tracker access"
        ),
        "issue_tracker_project": clean_single_line(
            args.issue_tracker_project, "issue tracker project"
        ),
        "issue_tracker_team": clean_single_line(
            args.issue_tracker_team, "issue tracker team"
        ),
        "issue_tracker_workspace": clean_single_line(
            args.issue_tracker_workspace, "issue tracker workspace"
        ),
        "safety_rules": [
            clean_single_line(rule, "safety rule", required=True)
            for rule in args.safety_rule
        ],
    }

    tracker_details = (
        values["issue_tracker_access"],
        values["issue_tracker_project"],
        values["issue_tracker_team"],
        values["issue_tracker_workspace"],
    )
    if values["issue_tracker_name"] and not values["issue_tracker_access"]:
        raise SetupError("issue tracker access is required when a tracker is supplied")
    if not values["issue_tracker_name"] and any(tracker_details):
        raise SetupError("issue tracker details require an issue tracker name")

    creation_date = (
        args.creation_date or datetime.now(UTC).astimezone().date().isoformat()
    )
    try:
        date.fromisoformat(creation_date)
    except ValueError as error:
        raise SetupError("date must use YYYY-MM-DD format") from error
    values["creation_date"] = creation_date
    return values


def load_reference(name: str) -> str:
    path = REFERENCE_ROOT / name
    try:
        return path.read_text(encoding="utf-8")
    except OSError as error:
        raise SetupError(f"cannot read bundled reference {path}: {error}") from error


def render_template(name: str, replacements: dict[str, str]) -> str:
    rendered = load_reference(name)
    for key, value in replacements.items():
        marker = "{{" + key + "}}"
        if marker not in rendered:
            raise SetupError(f"reference {name} must contain {marker}")
        rendered = rendered.replace(marker, value)
    unresolved = sorted(set(PLACEHOLDER_PATTERN.findall(rendered)))
    if unresolved:
        raise SetupError(f"unresolved placeholders in {name}: {', '.join(unresolved)}")
    return rendered.rstrip() + "\n"


def render_issue_tracker(values: dict[str, object]) -> str:
    if not values["issue_tracker_name"]:
        return ""
    lines = [
        "## Issue Tracker",
        "",
        f"Use {values['issue_tracker_name']} through {values['issue_tracker_access']}.",
        "",
    ]
    assignments = (
        ("Project", values["issue_tracker_project"]),
        ("Team", values["issue_tracker_team"]),
        ("Workspace", values["issue_tracker_workspace"]),
    )
    lines.extend(
        f"- {label}: {assignment}" for label, assignment in assignments if assignment
    )
    return "\n".join(lines) + "\n\n"


def render_safety(values: dict[str, object]) -> str:
    rules = values["safety_rules"]
    if not rules:
        return ""
    return "\n## Safety\n\n" + "\n".join(f"- {rule}" for rule in rules) + "\n"


def render_agents(values: dict[str, object]) -> str:
    rendered = render_template(
        "AGENTS.md.template",
        {
            "PROJECT_NAME": str(values["project_name"]),
            "PROJECT_PURPOSE": str(values["project_purpose"]),
            "NODE_VERSION": str(values["node_version"]),
            "ISSUE_TRACKER_SECTION": render_issue_tracker(values),
            "BASE_BRANCH": str(values["base_branch"]),
            "SAFETY_SECTION": render_safety(values),
        },
    )
    while "\n\n\n" in rendered:
        rendered = rendered.replace("\n\n\n", "\n\n")
    return rendered


def run_command(command: list[str], cwd: Path, label: str) -> str:
    result = subprocess.run(
        command, cwd=cwd, check=False, capture_output=True, text=True
    )
    if result.returncode != 0:
        details = "\n".join(
            part.strip() for part in (result.stdout, result.stderr) if part.strip()
        )
        rendered_command = " ".join(command)
        raise SetupError(
            f"{label} failed with exit code {result.returncode}: {rendered_command}"
            + (f"\n{details}" if details else "")
        )
    return result.stdout


def run_wiki_setup(script: Path, stage_root: Path) -> tuple[int, int]:
    output = run_command(
        [sys.executable, str(script), str(stage_root)], stage_root, "llm-wiki-setup"
    )
    match = re.search(r"\(created: (\d+), unchanged: (\d+)\)", output)
    if not match:
        raise SetupError("llm-wiki-setup did not report created and unchanged counts")
    return int(match.group(1)), int(match.group(2))


def resolve_node_tools(base_directory: Path, node_version: str) -> tuple[str, str]:
    node_executable = shutil.which("node")
    npm_executable = shutil.which("npm")
    if node_executable is None or npm_executable is None:
        raise SetupError("Node.js and npm are required but were not found on PATH")
    version = run_command(
        [node_executable, "--version"], base_directory, "Node.js version check"
    ).strip()
    match = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)", version)
    actual = tuple(map(int, match.groups())) if match else ()
    minimum = NODE_MINIMUMS[node_version]
    if not actual or actual[0] != minimum[0] or actual < minimum:
        required = ".".join(map(str, minimum))
        raise SetupError(
            f"activate Node.js {node_version} (at least {required}) before generation; "
            f"found {version}"
        )
    return node_executable, npm_executable


def write_json(path: Path, value: dict[str, object]) -> None:
    path.write_text(
        json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def initialize_npm_project(
    npm_executable: str, stage_root: Path, values: dict[str, object]
) -> None:
    project_type = str(values["project_type"])
    node_version = str(values["node_version"])
    npm_version = run_command(
        [npm_executable, "--version"], stage_root, "npm version check"
    ).strip()
    manifest: dict[str, object] = {
        "name": values["package_name"],
        "version": "0.1.0",
        "description": values["project_purpose"],
        "private": project_type != "library",
        "type": "module",
        "packageManager": f"npm@{npm_version}",
        "engines": {"node": "^" + ".".join(map(str, NODE_MINIMUMS[node_version]))},
        "files": ["dist"],
        "scripts": {
            "build": "tsc --project tsconfig.build.json",
            "typecheck": "tsc --noEmit",
            "lint": "eslint . --max-warnings=0",
            "format": "prettier --write .",
            "format:check": "prettier --check .",
            "test": "vitest run",
            "test:watch": "vitest",
        },
    }
    if project_type == "library":
        manifest.update(
            {
                "main": "./dist/index.js",
                "types": "./dist/index.d.ts",
                "exports": {
                    ".": {"types": "./dist/index.d.ts", "import": "./dist/index.js"}
                },
            }
        )
    else:
        manifest["scripts"].update(
            {"dev": "tsx src/main.ts", "start": "node dist/main.js"}
        )
        if project_type == "cli":
            manifest["bin"] = {str(values["package_name"]): "dist/main.js"}
    write_json(stage_root / "package.json", manifest)
    (stage_root / ".nvmrc").write_text(node_version + "\n", encoding="utf-8")

    source_root = stage_root / "src"
    source_root.mkdir()
    if project_type == "library":
        source = "export function greet(name: string): string {\n  return `Hello, ${name}!`;\n}\n"
        filename = "index.ts"
    else:
        # JSON quoting keeps directory names out of JavaScript syntax.
        source = (
            "console.log("
            + json.dumps(f"Hello from {values['project_name']}!")
            + ");\n"
        )
        if project_type == "cli":
            source = "#!/usr/bin/env node\n" + source
        filename = "main.ts"
    (source_root / filename).write_text(source, encoding="utf-8")
    for reference in (
        "tsconfig.json",
        "tsconfig.build.json",
        "eslint.config.mjs",
        "vitest.config.ts",
        "prettierrc.json",
        "prettierignore",
    ):
        destination = {
            "prettierrc.json": ".prettierrc.json",
            "prettierignore": ".prettierignore",
        }.get(reference, reference)
        (stage_root / destination).write_text(
            load_reference(reference), encoding="utf-8"
        )

    # typescript-eslint 8 supports TypeScript <6.1; keep the compiler in that range.
    dependencies = [
        "typescript@~6.0.0",
        f"@types/node@{node_version}",
        "eslint@^10",
        "@eslint/js@^10",
        "typescript-eslint@^8",
        "prettier@^3",
        "vitest@^5",
    ]
    if project_type != "library":
        dependencies.append("tsx@^4")
    run_command(
        [
            npm_executable,
            "install",
            "--save-dev",
            "--save-exact",
            "--package-lock-only",
            "--workspaces=false",
            "--include=dev",
            "--no-audit",
            "--no-fund",
            *dependencies,
        ],
        stage_root,
        "npm development dependency resolution",
    )


def add_goal_to_wiki(wiki_root: Path, values: dict[str, object]) -> None:
    project_root = wiki_root / "project"
    project_root.mkdir()
    replacements = {
        "DATE": str(values["creation_date"]),
        "GOAL": str(values["goal"]),
    }
    (project_root / "project_goal.md").write_text(
        render_template("project-goal.md.template", replacements), encoding="utf-8"
    )
    (project_root / "PROJECT_INDEX.md").write_text(
        load_reference("PROJECT_INDEX.md").rstrip() + "\n", encoding="utf-8"
    )

    root_index = wiki_root / "index.md"
    index_content = root_index.read_text(encoding="utf-8")
    empty_domain = "## Knowledge Domains\n\nNo knowledge domains have been curated yet."
    populated_domain = (
        "## Knowledge Domains\n\n"
        "- [[PROJECT_INDEX]] — project direction and durable goal"
    )
    if index_content.count(empty_domain) != 1:
        raise SetupError(
            "wiki/index.md does not contain the expected empty domain marker"
        )
    root_index.write_text(
        index_content.replace(empty_domain, populated_domain), encoding="utf-8"
    )

    tags_path = wiki_root / "tags.md"
    tags_content = tags_path.read_text(encoding="utf-8").rstrip()
    tags_path.write_text(
        tags_content + "\n| project | Project direction, scope, and durable goals |\n",
        encoding="utf-8",
    )

    log_path = wiki_root / "log.md"
    log_content = log_path.read_text(encoding="utf-8").rstrip()
    log_entry = (
        f"\n\n## [{values['creation_date']}] create | project goal\n\n"
        "- Added [[project_goal]] from the confirmed setup interview.\n\n"
        "Last changed by: Codex\n"
    )
    log_path.write_text(log_content + log_entry, encoding="utf-8")


def source_path(stage_root: Path, project_type: str) -> str:
    source = "src/index.ts" if project_type == "library" else "src/main.ts"
    if not (stage_root / source).is_file():
        raise SetupError(f"missing TypeScript entry point: {source}")
    return source


def render_index(stage_root: Path, project_type: str) -> str:
    source = source_path(stage_root, project_type)
    source_description = (
        "TypeScript command entry point"
        if project_type == "cli"
        else "TypeScript source entry point"
    )
    rows = [
        ("package.json", "Project metadata, dependencies, and npm scripts"),
        ("package-lock.json", "Locked dependency graph for npm ci"),
        (
            "tsconfig.json",
            "Strict type checking for source, tests, and test configuration",
        ),
        ("tsconfig.build.json", "Source build and declaration output"),
        ("eslint.config.mjs", "ESLint configuration"),
        (".prettierrc.json", "Prettier configuration"),
        ("vitest.config.ts", "Vitest configuration"),
        (source, source_description),
        ("tests/", "Vitest test suite"),
        ("wiki/index.md", "Entry point for durable project knowledge"),
    ]
    content = load_reference("INDEX.md").rstrip() + "\n"
    return content + "".join(
        f"| `{path}` | {description} |\n" for path, description in rows
    )


def write_project_files(stage_root: Path, values: dict[str, object]) -> None:
    replacements = {
        "PROJECT_NAME": str(values["project_name"]),
        "PROJECT_PURPOSE": str(values["project_purpose"]),
        "NODE_VERSION": str(values["node_version"]),
        "PROJECT_TYPE_GUIDANCE": {
            "app": "Run source with `npm run dev`, or build and run with `npm start`.",
            "cli": "Run source with `npm run dev`, or build and run with `npm start`. "
            "The compiled command is registered in the package's `bin` field.",
            "library": "The ESM library entry point and type declarations are exported "
            "from `dist/`. Build before consuming or packing the library.",
        }[str(values["project_type"])],
    }
    (stage_root / "README.md").write_text(
        render_template("README.md.template", replacements), encoding="utf-8"
    )
    (stage_root / ".gitignore").write_text(
        load_reference("gitignore"), encoding="utf-8"
    )
    tests_root = stage_root / "tests"
    tests_root.mkdir()
    (tests_root / ".gitkeep").write_bytes(b"")
    (stage_root / "AGENTS.md").write_text(render_agents(values), encoding="utf-8")
    (stage_root / "INDEX.md").write_text(
        render_index(stage_root, str(values["project_type"])), encoding="utf-8"
    )


def verify_generated_project(
    npm_executable: str,
    wiki_setup_script: Path,
    stage_root: Path,
    project_type: str,
) -> None:
    for path in stage_root.rglob("*"):
        if path.is_symlink():
            raise SetupError(f"generated scaffold contains a symbolic link: {path}")

    run_command(
        [
            npm_executable,
            "ci",
            "--workspaces=false",
            "--include=dev",
            "--engine-strict",
            "--no-audit",
            "--no-fund",
        ],
        stage_root,
        "npm locked install verification",
    )
    run_command(
        [npm_executable, "run", "format"], stage_root, "initial project formatting"
    )
    for script in ("typecheck", "lint", "format:check", "build"):
        run_command(
            [npm_executable, "run", script], stage_root, f"npm {script} verification"
        )
    run_command(
        [npm_executable, "test", "--", "--passWithNoTests"],
        stage_root,
        "Vitest configuration verification",
    )
    packed = run_command(
        [
            npm_executable,
            "pack",
            "--dry-run",
            "--json",
            "--ignore-scripts",
            "--workspaces=false",
        ],
        stage_root,
        "package contents verification",
    )
    try:
        files = {entry["path"] for entry in json.loads(packed)[0]["files"]}
    except (ValueError, KeyError, IndexError, TypeError) as error:
        raise SetupError("npm pack returned invalid package contents") from error
    entrypoint = "dist/index" if project_type == "library" else "dist/main"
    required = {"package.json", f"{entrypoint}.js", f"{entrypoint}.d.ts"}
    if not required <= files:
        raise SetupError(
            f"package is missing built entry points: {sorted(required - files)}"
        )
    if project_type != "library":
        run_command(
            [npm_executable, "start"], stage_root, "application startup verification"
        )

    created, unchanged = run_wiki_setup(wiki_setup_script, stage_root)
    if created != 0:
        raise SetupError(
            "llm-wiki-setup unexpectedly created files during verification"
        )
    if unchanged == 0:
        raise SetupError("llm-wiki-setup did not verify any managed files")


def clean_verification_artifacts(stage_root: Path) -> None:
    for name in ("node_modules", "dist", "coverage", ".vitest"):
        path = stage_root / name
        if path.is_dir() and not path.is_symlink():
            shutil.rmtree(path)
        elif os.path.lexists(path):
            path.unlink()


def publish(stage_root: Path, base_directory: Path) -> None:
    require_empty_repository(base_directory, ignored_path=stage_root)
    created: list[Path] = []
    try:
        for staged_path in sorted(stage_root.iterdir(), key=lambda path: path.name):
            target = base_directory / staged_path.name
            if os.path.lexists(target):
                raise SetupError(f"target appeared during generation: {target}")
            staged_path.rename(target)
            created.append(target)
    except (OSError, SetupError) as error:
        rollback_errors: list[str] = []
        for target in reversed(created):
            try:
                target.rename(stage_root / target.name)
            except OSError as rollback_error:
                rollback_errors.append(f"{target}: {rollback_error}")
        if rollback_errors:
            raise SetupError(
                f"failed while publishing generated files: {error}; rollback failures: "
                + "; ".join(rollback_errors)
            ) from error
        if isinstance(error, SetupError):
            raise
        raise SetupError(f"failed while publishing generated files: {error}") from error


def create_setup(args: argparse.Namespace, base_directory: Path) -> None:
    require_empty_repository(base_directory)
    values = normalize_arguments(args, base_directory)
    wiki_setup_script = args.wiki_setup_script.expanduser().resolve()
    if not wiki_setup_script.is_file():
        raise SetupError(f"llm-wiki-setup script does not exist: {wiki_setup_script}")
    _, npm_executable = resolve_node_tools(base_directory, str(values["node_version"]))

    with tempfile.TemporaryDirectory(
        prefix=".setup-agentic-repository-", dir=base_directory
    ) as temporary_directory:
        stage_root = Path(temporary_directory)
        initialize_npm_project(npm_executable, stage_root, values)
        created_count, unchanged_count = run_wiki_setup(wiki_setup_script, stage_root)
        add_goal_to_wiki(stage_root / "wiki", values)
        write_project_files(stage_root, values)
        verify_generated_project(
            npm_executable,
            wiki_setup_script,
            stage_root,
            str(values["project_type"]),
        )
        clean_verification_artifacts(stage_root)
        publish(stage_root, base_directory)

    print(f"TypeScript repository scaffold created at {base_directory}")
    print(
        f"Wiki ready at {base_directory / 'wiki'} "
        f"(created: {created_count}, unchanged: {unchanged_count})"
    )


def main() -> int:
    args = parse_args()
    try:
        base_directory = resolve_base_directory(args.base_directory)
        if args.command == "check":
            require_empty_repository(base_directory)
            print(
                f"Repository without project files ready for TypeScript setup: {base_directory}"
            )
        else:
            create_setup(args, base_directory)
    except SetupError as error:
        print(f"setup_agentic_repository.py: error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
