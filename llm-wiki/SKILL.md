---
name: llm-wiki
description: Read and update the repository-local Markdown wiki in ./wiki as durable project context. Use proactively when prior project decisions, systems, procedures, or other curated repository knowledge could affect the task, when the user asks about the wiki, or when the user explicitly asks to curate or update durable project knowledge. Do not use it for general public knowledge.
---

# LLM Wiki

Use `wiki/` relative to the current working directory. If `wiki/index.md` is absent, report that the project wiki is not initialized. Create it with `$llm-wiki-setup` only when the user asks.

## Read

1. Read `wiki/index.md` first and follow its indexes to the relevant domain.
2. Search only within the routed domain when an index does not identify the exact page.
3. Read only relevant curated pages. Treat `raw/` as evidence, not curated context.
4. Treat the user's current instruction as authoritative when it conflicts with the wiki and mention the conflict.

## Update

Write only when the user explicitly requests a durable wiki change.

1. Read `wiki/SCHEMA.md` immediately before editing and apply all current rules.
2. Inspect Git status and preserve unrelated changes.
3. Route through the indexes and update an existing topic instead of duplicating it.
4. Identify actual sources. Create a collision-free object in `wiki/raw/` only for an imported file, source text designated for ingestion, or material the user wants preserved in its original form. Preserve its wording, bytes, and known provenance. Use a complete external URL directly when a local archival copy is unnecessary. A direct project statement or ordinary note requires no raw object. Never change existing raw evidence.
5. Keep each curated page's `sources` list limited to actual supporting raw paths, external URLs, or wikilinks; use `sources: []` when no such source exists. Replace superseded statements and remove wholly obsolete curated pages while retaining existing raw evidence.
6. Register every new tag in `wiki/tags.md` before using it, then repair every affected index and link.
7. Append one concise `wiki/log.md` entry covering the complete change. Include `Last changed by: <agent>` with the concrete name of the executing agent.
8. Review the diff and validate metadata, tag registration, links, navigation, sources, and unchanged pre-existing raw evidence.

Leave the wiki unchanged when no durable content change is needed.
