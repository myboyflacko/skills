---
name: agent-guideline-init
description: Interview the requester and create or extend a repository-root agent guideline scaffold with AGENTS.md, goal.md, glossary.md, numbered ADRs, and an initial INDEX.md when missing.
---

# Initialize agent guidelines

Inspect the target repository's instructions, README, index, root guideline files, ADRs, and Git status and branches before proposing changes. Use existing documentation as evidence and preserve existing content and conventions. Treat observed implementation as current behavior, and surface conflicts with the intended goal or accepted decisions.

## Interview before writing

Use the [question catalog](references/question-catalog.md) as the interview template. Start with the idea, confirm the project name and one-line purpose, then let the goal and primary workflow determine later questions. Use relevant questions in dependency order and ask follow-ups only where they affect the project.

Obtain explicit confirmation for each ADR decision, including alternatives and consequences. Leave deferred decisions as open questions. If a proposal conflicts with an accepted ADR, ask whether to retain or supersede it.

For Gitflow, use the existing repo policy as evidence. If the selected base branch is missing, clarify how it should be established before relying on it. Branch creation is a separate action from documenting the workflow. Summarize the planned files and decisions before writing.

## Write in the project root

- `AGENTS.md`: use the [template](assets/AGENTS.md), substituting actual project values and adapting Gitflow to the confirmed policy. For an existing file, make targeted edits and preserve compatible instructions. Surface conflicts before replacing rules. Keep applicable project-specific additions when adapting the template.
- `goal.md`: record the overarching goal, success criteria, scope and boundaries, and open questions. Flag unresolved content and link to authoritative existing documents where appropriate.
- `glossary.md`: record commonly used project terms and their confirmed meanings. Preserve existing definitions and useful aliases. If no terms are confirmed yet, state that explicitly.
- `adr/`: use one numbered Markdown file per confirmed decision, following existing numbering and filename conventions. For a new set, use `0001-short-title.md`, `0002-short-title.md`, and so on. Include status, context and link to `../goal.md`, decision, alternatives considered, and consequences. Use `Accepted` only for confirmed decisions. After a confirmed replacement, add a new ADR and link it both ways with the superseded ADR. Preserve the old decision text and update its status. If the directory is empty, keep a `.gitkeep` until the first ADR.
- `INDEX.md`: if missing, create a short orientation page linking the guideline files and known entry points or responsibilities. If present, keep it and update only navigation affected by the scaffold.

Read each affected file again before editing. Preserve unrelated changes and established project policies. Limit the changes to the agreed scaffold.

## Verify

Inspect the diff and verify file links, ADR numbering and statuses, preservation of existing content, and substitution of template placeholders. Confirm that accepted ADRs correspond to decisions the requester confirmed. Report unresolved questions and the actual checks performed. Follow the target repository's working rules for any commit.
