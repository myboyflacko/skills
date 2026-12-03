---
name: agent-guideline-init
description: Interview the requester and create or extend a repository-root agent guideline scaffold with AGENTS.md, goal.md, glossary.md, numbered ADRs, and an initial INDEX.md when missing.
---

# Initialize agent guidelines

Inspect the target repository's instructions, README, index, root guideline files, ADRs, and Git status and branches before proposing changes. Check for scoped agent instructions, existing scaffold files under different names or paths, and canonical checks in project docs, scripts, task runners, and CI. Use existing documentation as evidence and preserve existing content and conventions. Treat observed implementation as current behavior, and surface conflicts with the intended goal or accepted decisions.

## Interview before writing

Use the [question catalog](references/question-catalog.md) to select topics. Map the interview as a decision tree. Reuse the requester’s explicit answers and confirmed repository facts, ask only about relevant gaps, and skip rounds with no remaining questions. Confirm the project name and one-line purpose, then use the goal and primary workflow to identify which decisions depend on each other. Resolve factual questions from the repository where possible and ask the requester to make project decisions.

In each round, ask all relevant questions whose prerequisites are settled. Give each question a number, a short title, and a recommended answer where a decision is needed. Phrase decision questions so that “yes” accepts the recommendation. Wait for the answers, then revisit the tree to see which questions they unlock. If one question depends on an answer from the current round, ask it in a later round.

When the interface supports interactive questions, present decisions with clear options as selectable answers. Put the recommended option first and allow a custom answer where supported. Use numbered text questions for open-ended prompts and when interactive controls are unavailable. Keep each question's recommendation and relevant trade-offs visible in either format.

Obtain explicit confirmation for each ADR decision, including alternatives and consequences. Leave deferred decisions as open questions. If a proposal conflicts with an accepted ADR, ask whether to retain or supersede it.

For Git, use the existing repository policy and refs as evidence. Confirm the exact base ref when branching applies, for example `refs/heads/develop` for local work or `refs/remotes/origin/develop` for a remote-tracking ref. Record how to obtain a missing base ref if the policy provides a procedure. Adapt the entire Git section and the workflow to the confirmed policy, including trunk-based development, optional commits, or no Git. Branch creation and fetching are separate actions from documenting the workflow.

When all relevant decisions are confirmed or explicitly deferred, summarize the decisions, open questions, and planned files. Ask the requester to confirm the summary before writing when the exact plan still needs approval. An explicit approval covering the same decisions and file scope is sufficient.

## Write the agreed scaffold

Use the paths below as defaults. Reuse existing equivalents and adapt all template references and relative links to their actual locations.

- `AGENTS.md`: use the [template](assets/AGENTS.md), substituting actual project values and adapting Gitflow to the confirmed policy. For an existing file, make targeted edits and preserve compatible instructions. Surface conflicts before replacing rules. Keep applicable project-specific additions when adapting the template.
- `goal.md`: record the overarching goal, success criteria, scope and boundaries, and open questions. Flag unresolved content and link to authoritative existing documents where appropriate.
- `glossary.md`: record commonly used project terms and their confirmed meanings. Preserve existing definitions and useful aliases. If no terms are confirmed yet, state that explicitly.
- `adr/`: use one numbered Markdown file per confirmed decision, following existing numbering and filename conventions. For a new set, use `0001-short-title.md`, `0002-short-title.md`, and so on. Include status, context with a relative link to the project goal, decision, alternatives considered, and consequences. Use `Accepted` only for confirmed decisions. After a confirmed replacement, add a new ADR and link it both ways with the superseded ADR. Preserve the old decision text and update its status. If the directory is empty, keep a `.gitkeep` until the first ADR.
- `INDEX.md`: if missing, create a short orientation page linking the guideline files and known entry points or responsibilities. If present, preserve existing content and update the affected navigation. In either case, link to the canonical test, lint, and type-check instructions or record the verified commands and their working directories. Preserve existing check guidance and flag relevant commands that could not be established.

Read each affected file again before editing. Preserve unrelated changes and established project policies. Limit the changes to the agreed scaffold.

## Verify

Inspect the diff and verify file links, ADR numbering and statuses, preservation of existing content, substitution of template placeholders, and consistency between the workflow, completion format, and Git policy. Check that the generated instructions handle both a read-only task and a file-changing task. Confirm that accepted ADRs correspond to decisions the requester confirmed. Report unresolved questions and the actual checks performed. Follow the target repository's working rules for any commit.
