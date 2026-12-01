---
name: llm-wiki-setup
description: Create or verify a generic repository-local Markdown wiki scaffold under ./wiki. Use when the user asks to initialize, bootstrap, scaffold, or set up an LLM wiki or project wiki in the current directory or another repository path.
---

# LLM Wiki Setup

Create `<base-directory>/wiki/` with the bundled script. Keep the process working directory at the intended base directory and invoke the script from this skill by absolute path:

```bash
python3 /absolute/path/to/llm-wiki-setup/scripts/setup_wiki.py [base-directory]
```

Omit `base-directory` to use the current working directory. A supplied path always denotes the base directory; the script appends `wiki/`.

The script performs a complete conflict check before writing. It creates missing managed directories and files. `SCHEMA.md`, `.gitignore`, and managed `.gitkeep` files must remain byte-identical. `index.md`, `tags.md`, and `log.md` may contain structurally valid domain links, registered tags, and append-only log entries; compatible extensions count as unchanged. The script aborts without changes when a managed path is incompatible or has the wrong type. It preserves unrelated wiki pages and domains. It performs no Git initialization, staging, or commit.

After the command succeeds, report the resolved wiki path and the created versus unchanged counts. On failure, report every conflicting managed path emitted by the script.
