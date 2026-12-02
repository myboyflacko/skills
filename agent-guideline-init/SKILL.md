---
name: agent-guideline-init
description: Interview the requester and create or extend a repository-root agent guideline scaffold with AGENTS.md, goal.md, glossary.md, numbered ADRs, and an initial INDEX.md when missing.
---

# Initialize agent guidelines

Inspect the target repository's instructions, README, index, root guideline files, ADRs, and Git status and branches before proposing changes. Use existing documentation as evidence and preserve existing content and conventions. Treat observed implementation as current behavior, and surface conflicts with the intended goal or accepted decisions.

## Interview before writing

1. Confirm the project name and one-line purpose. Ask what outcome the project should achieve, how success will be recognized, what is in or out of scope, and which questions remain open. Summarize the result for confirmation.
2. Use that goal to ask about architecture and stack. Discuss relevant options such as domain-driven design or event-driven architecture alongside simpler options, and ask about languages, runtime, dependencies, and engineering practices as needed. For each proposal, explain the reason, alternatives and consequences. Obtain explicit confirmation before recording it as a decision. Leave deferred decisions as open questions.
3. Ask which Gitflow to use. Offer classic Gitflow by default: `develop` is the integration branch and base for ordinary work, and `main` is the release branch. Use the existing repo policy as evidence. If `develop` is missing, ask whether to create it from `main` or to use another basis before relying on it; never create or change branches merely because the scaffold describes them.
4. Identify project-specific terms with confirmed meanings. Ask about ambiguous terms only when needed. If a proposed decision conflicts with an accepted ADR, ask whether to retain or supersede it. Summarize the planned files and decisions before writing.

## Write in the project root

- `AGENTS.md`: use the [template](assets/AGENTS.md), substituting actual project values and adapting Gitflow to the confirmed policy. For an existing file, make targeted edits and preserve compatible instructions. Surface conflicts before replacing rules. Keep applicable project-specific additions when adapting the template.
- `goal.md`: record the overarching goal, success criteria, scope and boundaries, and open questions. Flag unresolved content and link to authoritative existing documents where appropriate.
- `glossary.md`: record commonly used project terms and their confirmed meanings. Preserve existing definitions and useful aliases. If no terms are confirmed yet, state that explicitly.
- `adr/`: use one numbered Markdown file per confirmed decision, following existing numbering and filename conventions. For a new set, use `0001-short-title.md`, `0002-short-title.md`, and so on. Include status, context and link to `../goal.md`, decision, alternatives considered, and consequences. Use `Accepted` only for confirmed decisions. After a confirmed replacement, add a new ADR and link it both ways with the superseded ADR. Preserve the old decision text and update its status. If the directory is empty, keep a `.gitkeep` until the first ADR.
- `INDEX.md`: if missing, create a short orientation page linking the guideline files and known entry points or responsibilities. If present, keep it and update only navigation affected by the scaffold.

Read each affected file again before editing. Preserve unrelated changes and established project policies. Limit the changes to the agreed scaffold.

## Verify

Inspect the diff and verify file links, ADR numbering and statuses, preservation of existing content, and substitution of template placeholders. Confirm that accepted ADRs correspond to decisions the requester confirmed. Report unresolved questions and the actual checks performed. Follow the target repository's working rules for any commit.
