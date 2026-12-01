---
name: arch-init
description: Create a deterministic .arch/ scaffold for a new desired-state model. Use arch-manage to read, populate, edit, review or migrate models.
---

# Initialize an Arch model

Read the target repository's agent instructions and inspect `.arch/`. Initialize
only when `.arch/` is absent or empty. Use arch-manage for nonempty models;
a skill update does not authorize migrating them.

## Create the scaffold

Run the bundled [initializer](scripts/init_arch.py) with Python 3 (standard
library only). Resolve the script path relative to this skill directory:

```sh
python3 scripts/init_arch.py /path/to/repository --id project-id --name "Project name"
```

Choose a stable graph ID matching `[a-z][a-z0-9-]*` and a single-line system name
from the request/repository overview. The repository directory must exist.
The script copies [SCHEMA.md](assets/SCHEMA.md) byte-for-byte and creates:

```text
.arch/
├── SCHEMA.md
├── goal.md
├── glossary.md
├── graph.json
└── adr/
    └── .gitkeep
```

The v7 root has `owner: null`, one passive block (`id: "system"`, context
`goal.md`, no connections) and a knowledge manifest referencing goal/glossary
with an empty ADR list. Goal/glossary explicitly mark unknown content. There is
no top-level `desc.md`. Identical arguments/assets produce identical file bytes;
existing content and symlink destinations are rejected. There is no overwrite mode.
If creation fails, inspect any partial scaffold before retrying; do not delete
content automatically. A scaffold alone is not a completed project model.

## Populate through arch-manage

After creation, always use arch-manage to populate and maintain the model. Infer
supported purpose, boundary and requirements from the request/repository overview;
keep unknowns explicit. Existing external originals remain canonical: link from
scaffold documents rather than duplicate requirements, decisions or terms.

Use arch-manage for all reading, refinements, operations, connections, goals,
ADRs, vocabulary, validation and subsequent edits. SCHEMA.md defines the model's
construction format, not the operating workflow. Keep writes inside `.arch/`
unless external documents are explicitly in scope. Preserve `.gitkeep` while
`adr/` is empty; remove it when adding the first real decision record.

For a worked refinement, consult the [connected example](references/connected-example.md)
only as needed; it adds no schema rules and is not copied into new models.
Report what was created, actual checks and unresolved content. Structural validity
and code locators do not confirm implementation.
