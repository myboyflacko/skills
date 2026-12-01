#!/usr/bin/env python3
"""Create a deterministic Arch v7 scaffold without replacing existing content."""

import argparse
import json
from pathlib import Path
import re
import sys


def initialize(repository: Path, graph_id: str, name: str) -> Path:
    if not re.fullmatch(r"[a-z][a-z0-9-]*", graph_id):
        raise ValueError("Graph ID must match [a-z][a-z0-9-]*")
    if not name.strip() or any(character in name for character in "\r\n"):
        raise ValueError("Name must be nonempty single-line text")
    repository = repository.resolve(strict=True)
    if not repository.is_dir():
        raise ValueError("Repository must be an existing directory")
    destination = repository / ".arch"
    if destination.is_symlink():
        raise ValueError("Refusing a symlink at .arch")
    if destination.exists() and (
        not destination.is_dir() or any(destination.iterdir())
    ):
        raise ValueError(".arch must be absent or empty; use arch-manage for existing models")

    schema = (Path(__file__).resolve().parents[1] / "assets/SCHEMA.md").read_bytes()
    graph = {
        "version": 7,
        "id": graph_id,
        "owner": None,
        "nodes": [
            {
                "id": "system",
                "type": "block",
                "name": name,
                "context": "goal.md",
                "connections": [],
            }
        ],
        "knowledge": {"goal": "goal.md", "adrs": [], "glossary": "glossary.md"},
    }
    payloads = {
        "SCHEMA.md": schema,
        "goal.md": (
            "# Goal\n\n"
            "## Purpose\n\nUnknown; describe the overarching purpose.\n\n"
            "## Boundary\n\nUnknown; describe what belongs to the system.\n\n"
            "## Success criteria\n\nUnknown; record supported, verifiable criteria.\n\n"
            "## Open questions\n\nPurpose, boundary and success criteria need clarification.\n"
        ).encode("utf-8"),
        "glossary.md": "# Glossary\n\nNo project terms are known yet.\n".encode("utf-8"),
        "graph.json": (json.dumps(graph, ensure_ascii=False, indent=2) + "\n").encode("utf-8"),
        "adr/.gitkeep": b"",
    }
    destination.mkdir(exist_ok=True)
    (destination / "adr").mkdir()
    for relative, payload in payloads.items():
        with (destination / relative).open("xb") as output:
            output.write(payload)
    return destination


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", type=Path, help="Existing target repository directory")
    parser.add_argument("--id", required=True, help="Stable root graph ID, e.g. forma")
    parser.add_argument("--name", required=True, help="Display name of the root system block")
    arguments = parser.parse_args()
    try:
        destination = initialize(arguments.repository, arguments.id, arguments.name)
    except (OSError, ValueError) as error:
        print(f"arch-init: {error}", file=sys.stderr)
        return 1
    print(f"Created {destination}; use arch-manage to fill and maintain the model.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
