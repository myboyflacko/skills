#!/usr/bin/env python3

import argparse
import re
import sys
from datetime import date
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
REFERENCE_ROOT = SKILL_ROOT / "references"

STATIC_REFERENCE_FILES = {
    "SCHEMA.md": "SCHEMA.md",
    ".gitignore": "gitignore",
}

EXTENSIBLE_REFERENCE_FILES = {
    "index.md": "index.md",
    "tags.md": "tags.md",
    "log.md": "log.md",
}

TAG_NAME_PATTERN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")

LOG_ENTRY_PATTERN = re.compile(
    r"^## \[(?P<date>\d{4}-\d{2}-\d{2})\] "
    r"(?P<action>create|ingest|update|move|remove|archive|lint) \| "
    r"(?P<subject>[^\n]+)\n\n(?P<body>.*?)(?=\n\n## \[|\Z)",
    re.DOTALL,
)

RAW_DIRECTORIES = (
    "raw",
    "raw/articles",
    "raw/internal",
    "raw/papers",
    "raw/transcripts",
)

EVIDENCE_DIRECTORIES = RAW_DIRECTORIES[1:]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create or verify a generic project wiki under BASE_DIRECTORY/wiki/."
    )
    parser.add_argument(
        "base_directory",
        nargs="?",
        type=Path,
        default=Path.cwd(),
        help="repository or base directory (default: current working directory)",
    )
    return parser.parse_args()


def load_managed_files(wiki_root: Path) -> dict[Path, bytes]:
    managed: dict[Path, bytes] = {}

    for destination, reference in {
        **STATIC_REFERENCE_FILES,
        **EXTENSIBLE_REFERENCE_FILES,
    }.items():
        source = REFERENCE_ROOT / reference
        try:
            managed[wiki_root / destination] = source.read_bytes()
        except OSError as error:
            raise RuntimeError(
                f"cannot read bundled reference {source}: {error}"
            ) from error

    for directory in EVIDENCE_DIRECTORIES:
        managed[wiki_root / directory / ".gitkeep"] = b""

    return managed


def section_content(content: str, heading: str) -> str | None:
    matches = list(
        re.finditer(rf"^## {re.escape(heading)}[ \t]*$", content, re.MULTILINE)
    )
    if len(matches) != 1:
        return None
    start = matches[0].end()
    remainder = content[start:]
    next_heading = re.search(r"^## ", remainder, re.MULTILINE)
    end = start + next_heading.start() if next_heading else len(content)
    return content[start:end].strip()


def compatible_index(actual: bytes, expected: bytes) -> bool:
    if actual == expected:
        return True
    try:
        content = actual.decode("utf-8")
        expected_content = expected.decode("utf-8")
    except UnicodeDecodeError:
        return False

    if not content.startswith("# Project Wiki\n"):
        return False

    knowledge = section_content(content, "Knowledge Domains")
    evidence = section_content(content, "Evidence")
    conventions = section_content(content, "Wiki Conventions")
    if knowledge is None or evidence is None or conventions is None:
        return False

    empty_marker = "No knowledge domains have been curated yet."
    knowledge_lines = [line.strip() for line in knowledge.splitlines() if line.strip()]
    if empty_marker in knowledge_lines:
        if len(knowledge_lines) != 1:
            return False
    elif not knowledge_lines or any(
        re.fullmatch(r"- \[\[[^\]\n]+\]\](?:\s+.+)?", line) is None
        for line in knowledge_lines
    ):
        return False

    if evidence != section_content(expected_content, "Evidence"):
        return False
    return all(
        link in conventions for link in ("[[SCHEMA]]", "[[tags]]", "[[log]]")
    )


def compatible_tags(actual: bytes, expected: bytes) -> bool:
    if actual == expected:
        return True
    try:
        content = actual.decode("utf-8")
        prefix = expected.decode("utf-8").rstrip()
    except UnicodeDecodeError:
        return False

    if not content.startswith(prefix + "\n"):
        return False
    seen: set[str] = set()
    for line in content[len(prefix) :].splitlines():
        if not line.strip():
            continue
        columns = line.strip().split("|")
        if len(columns) != 4 or columns[0] or columns[-1]:
            return False
        tag, meaning = (column.strip() for column in columns[1:3])
        if not TAG_NAME_PATTERN.fullmatch(tag) or not meaning or tag in seen:
            return False
        seen.add(tag)
    return bool(seen)


def compatible_log(actual: bytes, expected: bytes) -> bool:
    if actual == expected:
        return True
    try:
        content = actual.decode("utf-8")
        prefix = expected.decode("utf-8").rstrip()
    except UnicodeDecodeError:
        return False

    required_prefix = prefix + "\n\n"
    if not content.startswith(required_prefix):
        return False
    entries = content[len(required_prefix) :].rstrip("\n")
    if not entries:
        return False

    position = 0
    found = False
    while position < len(entries):
        match = LOG_ENTRY_PATTERN.match(entries, position)
        if (
            match is None
            or not match.group("subject").strip()
            or not match.group("body").strip()
        ):
            return False
        if re.search(r"^## ", match.group("body"), re.MULTILINE):
            return False
        try:
            date.fromisoformat(match.group("date"))
        except ValueError:
            return False
        found = True
        position = match.end()
        if position == len(entries):
            break
        if not entries.startswith("\n\n", position):
            return False
        position += 2
    return found


def managed_file_is_compatible(path: Path, actual: bytes, expected: bytes) -> bool:
    if path.name == "index.md":
        return compatible_index(actual, expected)
    if path.name == "tags.md":
        return compatible_tags(actual, expected)
    if path.name == "log.md":
        return compatible_log(actual, expected)
    return actual == expected


def find_conflicts(wiki_root: Path, managed_files: dict[Path, bytes]) -> list[str]:
    conflicts: list[str] = []
    managed_directories = [wiki_root, *(wiki_root / path for path in RAW_DIRECTORIES)]

    for directory in managed_directories:
        if directory.is_symlink():
            conflicts.append(f"{directory}: managed directory is a symbolic link")
        elif directory.exists() and not directory.is_dir():
            conflicts.append(f"{directory}: managed directory path is not a directory")

    for path, expected in managed_files.items():
        if path.is_symlink():
            conflicts.append(f"{path}: managed file is a symbolic link")
            continue
        if not path.exists():
            continue
        if not path.is_file():
            conflicts.append(f"{path}: managed file path is not a regular file")
            continue
        try:
            actual = path.read_bytes()
        except OSError as error:
            conflicts.append(f"{path}: cannot read managed file: {error}")
            continue
        if not managed_file_is_compatible(path, actual, expected):
            conflicts.append(f"{path}: managed file differs from bundled reference")

    return conflicts


def create_missing_files(
    wiki_root: Path, managed_files: dict[Path, bytes]
) -> tuple[int, int]:
    wiki_root.mkdir(parents=True, exist_ok=True)
    for directory in EVIDENCE_DIRECTORIES:
        (wiki_root / directory).mkdir(parents=True, exist_ok=True)

    created = 0
    unchanged = 0
    for path, content in managed_files.items():
        if path.exists():
            unchanged += 1
            continue
        with path.open("xb") as output:
            output.write(content)
        created += 1

    return created, unchanged


def main() -> int:
    args = parse_args()
    base_directory = args.base_directory.expanduser().resolve()

    if not base_directory.is_dir():
        print(
            f"setup_wiki.py: error: base directory does not exist or is not a directory: "
            f"{base_directory}",
            file=sys.stderr,
        )
        return 2

    wiki_root = base_directory / "wiki"

    try:
        managed_files = load_managed_files(wiki_root)
    except RuntimeError as error:
        print(f"setup_wiki.py: error: {error}", file=sys.stderr)
        return 2

    conflicts = find_conflicts(wiki_root, managed_files)
    if conflicts:
        print(
            "setup_wiki.py: conflicting managed paths; no changes made:",
            file=sys.stderr,
        )
        for conflict in conflicts:
            print(f"- {conflict}", file=sys.stderr)
        return 1

    try:
        created, unchanged = create_missing_files(wiki_root, managed_files)
    except OSError as error:
        print(
            f"setup_wiki.py: error while creating {wiki_root}: {error}", file=sys.stderr
        )
        return 2

    print(f"Wiki ready at {wiki_root} (created: {created}, unchanged: {unchanged})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
