---
name: second-brain-setup
description: Create or verify a personal Markdown second-brain scaffold in a user-designated directory. Use when the user asks to initialize, scaffold, or check the structure of their personal brain.
---

# Second Brain Setup

Ask for the target directory when it is not supplied or unambiguously established in the conversation. It identifies the brain itself, not a parent directory. There is no default path and no automatically appended subdirectory.

Invoke the bundled script by absolute path:

```bash
python3 /absolute/path/to/second-brain-setup/scripts/setup_brain.py <brain-directory>
```

Relative paths resolve from the current working directory; `~` is expanded. The script creates the target and missing parent directories when necessary. It rejects symbolic links on the target path and managed paths.

The script creates the root index, `SCHEMA.md`, `TAGS.md`, `log.md`, `.gitignore`, the nine initial curated areas with their indexes, and `raw/`. It adds no personal facts or topic tags. The bundled [schema](references/SCHEMA.md) defines the resulting brain's curation and source rules.

Before writing, the script checks all managed paths. Static files must remain byte-identical; indexes, the tag registry, and the append-only log may have compatible extensions. It preserves unrelated pages, areas, and existing raw sources. It reports all detected conflicts and writes nothing on a preflight conflict. A compatible repeat invocation leaves existing files unchanged.

After success, report the resolved brain path and created versus unchanged file counts. On failure, report the emitted conflicting paths or execution error. An I/O failure during creation may leave newly created files; report it without claiming rollback.

Setup needs no Git repository and performs no Git initialization, staging, commit, installation, hosting, or synchronization.
