#!/usr/bin/env python3
"""Create or verify a personal brain without overwriting existing content."""

import argparse
import os
import re
import sys
from datetime import date
from pathlib import Path

REFERENCE_ROOT = Path(__file__).resolve().parent.parent / "references"
AREAS = {
    "identity": "Personal background, values, and preferences.",
    "communication": "Communication and collaboration preferences.",
    "projects": "Current undertakings, progress, and next steps.",
    "goals": "Goals and current priorities.",
    "decisions": "Valid decisions and their reasons.",
    "workflows": "Reusable personal procedures.",
    "people": "Relevant people and relationships.",
    "ideas": "Ideas and open considerations.",
    "knowledge": "Reusable knowledge.",
}
REFERENCE_FILES = {
    "SCHEMA.md": "SCHEMA.md",
    ".gitignore": "gitignore",
    "index.md": "index.md",
    "TAGS.md": "TAGS.md",
    "log.md": "log.md",
}
EMPTY_AREA = "No pages have been curated yet."
LINK_LINE = re.compile(r"- \[\[[^\]\n]+\]\](?:[ \t]+[^\n]+)?")
TAG_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
LOG_ENTRY = re.compile(
    r"^## \[(?P<date>\d{4}-\d{2}-\d{2})\] "
    r"(?P<action>create|ingest|update|move|remove|lint) \| "
    r"(?P<subject>[^\n]+)\n\n(?P<body>.*?)(?=\n\n## \[|\Z)",
    re.DOTALL | re.MULTILINE,
)


def area_index(area: str) -> bytes:
    return (
        f"# {area.title()}\n\n{AREAS[area]}\n\n"
        f"## Contents\n\n{EMPTY_AREA}\n"
    ).encode("utf-8")


def load_managed_files(root: Path) -> dict[Path, bytes]:
    files = {
        root / destination: (REFERENCE_ROOT / source).read_bytes()
        for destination, source in REFERENCE_FILES.items()
    }
    files.update(
        {root / area / f"{area.upper()}_INDEX.md": area_index(area) for area in AREAS}
    )
    files[root / "raw" / ".gitkeep"] = b""
    return files


def section_content(content: str, heading: str) -> str | None:
    matches = list(re.finditer(rf"^## {re.escape(heading)}[ \t]*$", content, re.MULTILINE))
    if len(matches) != 1:
        return None
    remainder = content[matches[0].end() :]
    next_heading = re.search(r"^## ", remainder, re.MULTILINE)
    return remainder[: next_heading.start() if next_heading else len(remainder)].strip()


def link_list(content: str) -> bool:
    lines = [line.strip() for line in content.splitlines() if line.strip()]
    return bool(lines) and all(LINK_LINE.fullmatch(line) for line in lines)


def link_targets(content: str) -> set[str]:
    return {
        target.split("|", 1)[0].split("#", 1)[0]
        for target in re.findall(r"\[\[([^\]\n]+)\]\]", content)
    }


def compatible_root_index(content: str, expected: str) -> bool:
    if content.split("## Areas", 1)[0] != expected.split("## Areas", 1)[0]:
        return False
    areas = section_content(content, "Areas")
    evidence = section_content(content, "Evidence")
    conventions = section_content(content, "Brain Conventions")
    if areas is None or conventions is None or not link_list(areas):
        return False
    if not link_list(conventions):
        return False
    return (
        {f"{area.upper()}_INDEX" for area in AREAS} <= link_targets(areas)
        and evidence == section_content(expected, "Evidence")
        and {"SCHEMA", "TAGS", "log"} <= link_targets(conventions)
    )


def compatible_area_index(content: str, expected: str) -> bool:
    prefix = expected.split(EMPTY_AREA, 1)[0]
    if not content.startswith(prefix):
        return False
    contents = content[len(prefix) :].strip()
    return contents == EMPTY_AREA or link_list(contents)


def compatible_tags(content: str, expected: str) -> bool:
    prefix = expected.rstrip()
    if content.rstrip() == prefix:
        return True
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
        if not TAG_NAME.fullmatch(tag) or not meaning or tag in seen:
            return False
        seen.add(tag)
    return bool(seen)


def compatible_log(content: str, expected: str) -> bool:
    prefix = expected.rstrip()
    if content.rstrip() == prefix:
        return True
    if not content.startswith(prefix + "\n\n"):
        return False
    entries = content[len(prefix) + 2 :].rstrip("\n")
    position = 0
    while position < len(entries):
        match = LOG_ENTRY.match(entries, position)
        if match is None or not match.group("subject").strip() or not match.group("body").strip():
            return False
        if re.search(r"^## ", match.group("body"), re.MULTILINE):
            return False
        try:
            date.fromisoformat(match.group("date"))
        except ValueError:
            return False
        position = match.end()
        if position == len(entries):
            return True
        if not entries.startswith("\n\n", position):
            return False
        position += 2
    return False


def compatible_file(path: Path, actual: bytes, expected: bytes) -> bool:
    if actual == expected:
        return True
    validators = {
        "index.md": compatible_root_index,
        "TAGS.md": compatible_tags,
        "log.md": compatible_log,
    }
    validator = validators.get(path.name)
    if path.name.endswith("_INDEX.md"):
        validator = compatible_area_index
    if validator is None:
        return False
    try:
        return validator(actual.decode("utf-8"), expected.decode("utf-8"))
    except UnicodeDecodeError:
        return False


def find_conflicts(root: Path, files: dict[Path, bytes]) -> list[str]:
    conflicts: list[str] = []
    blocked: set[Path] = set()
    directories = [*reversed(root.parents), root, *(root / area for area in AREAS), root / "raw"]
    for directory in directories:
        if any(parent in blocked for parent in directory.parents):
            continue
        if directory.is_symlink():
            conflicts.append(f"{directory}: directory is a symbolic link")
            blocked.add(directory)
        elif directory.exists() and not directory.is_dir():
            conflicts.append(f"{directory}: directory path is not a directory")
            blocked.add(directory)

    for path, expected in files.items():
        if any(parent in blocked for parent in path.parents):
            continue
        if path.is_symlink():
            conflicts.append(f"{path}: managed file is a symbolic link")
        elif path.exists():
            if not path.is_file():
                conflicts.append(f"{path}: managed file path is not a regular file")
                continue
            try:
                actual = path.read_bytes()
            except OSError as error:
                conflicts.append(f"{path}: cannot read managed file: {error}")
                continue
            if not compatible_file(path, actual, expected):
                conflicts.append(f"{path}: incompatible managed content")
    return conflicts


def create_missing_files(root: Path, files: dict[Path, bytes]) -> tuple[int, int]:
    root.mkdir(parents=True, exist_ok=True)
    for area in (*AREAS, "raw"):
        (root / area).mkdir(exist_ok=True)
    created = 0
    unchanged = 0
    for path, content in files.items():
        if path.exists():
            unchanged += 1
            continue
        with path.open("xb") as destination:
            destination.write(content)
        created += 1
    return created, unchanged


def main() -> int:
    parser = argparse.ArgumentParser(description="Create or verify a personal Markdown brain at BRAIN_DIRECTORY.")
    parser.add_argument("brain_directory", type=Path, help="brain directory itself; no default or appended subdirectory")
    args = parser.parse_args()
    root = Path(os.path.abspath(args.brain_directory.expanduser()))
    try:
        files = load_managed_files(root)
        conflicts = find_conflicts(root, files)
    except OSError as error:
        print(f"setup_brain.py: preflight error: {error}; no changes made", file=sys.stderr)
        return 2
    if conflicts:
        print("setup_brain.py: conflicting paths; no changes made:", file=sys.stderr)
        for conflict in conflicts:
            print(f"- {conflict}", file=sys.stderr)
        return 1
    try:
        created, unchanged = create_missing_files(root, files)
    except OSError as error:
        print(f"setup_brain.py: error while creating {root}: {error}; new files may remain", file=sys.stderr)
        return 2
    print(f"Brain ready at {root.resolve()} (created: {created}, unchanged: {unchanged})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
