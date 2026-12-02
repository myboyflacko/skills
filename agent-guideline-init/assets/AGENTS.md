# Project

**Name:** {{PROJECT_NAME}}

**Purpose:** {{PROJECT_PURPOSE}}

## Project Index

Use `INDEX.md` in the repository root for initial orientation.
When an entry point, top-level domain, or its responsibility changes, update `INDEX.md` in the same change.

## Additional Project Context

Code and configuration are authoritative for current behavior.

- `goal.md` defines the overarching project goal, success criteria, and boundaries. Read it when planning or implementing. Make material deviations explicit.
- `adr/` records decisions derived from the project goal. Read and follow applicable accepted ADRs. Resolve a conflict or change of direction with the requester and record any confirmed superseding decision in a new ADR.
- `glossary.md` defines common project-specific terms. Use these terms consistently in code and documentation.

## Working Standards

- Derive task-specific standards from `goal.md` and applicable accepted ADRs, including architecture, stack, and verification practices.
- Change only what directly belongs to the task. Run the smallest safe, relevant verification, along with checks required by the project.
- Keep output short and limited to relevant results.

## Workflow

Implement → verify → lint → inspect the diff → commit. Fix failures and repeat from the affected check.

## Final Response

Begin with a short outcome statement. Then use these labels, separated by blank lines, without Markdown headings:

- `**Changed**`: changed files and what changed
- `**Verification**`: checks performed
- `**Open / Risks**`: only when work remains or risks exist
- `**Git**`: branch, commit, and PR status compactly on one line

## Gitflow

When the working directory is a Git repository:

- Never work on or push directly to `main`. Use `main` for releases. `{{BASE_BRANCH}}` is the clean integration starting point.
- Check status and branches at the start. If an existing clean working branch clearly matches the task, continue there directly.
- Otherwise, create a branch from `{{BASE_BRANCH}}` with exactly one purpose: `feature/*`, `fix/*`, `refactor/*`, or `docs/*`. Use the normal working directory for sequential and small tasks.
- Use separate worktrees only when multiple tasks or agents are working in parallel.
- If the working branch to be used is not clean, or `{{BASE_BRANCH}}` is not clean when creating a new branch, ask the requester what should happen to those changes before editing.
- Commit only task-related changes. Report unrelated findings only as open work. By default, commit completed changes locally with a functional commit message.
- Push the working branch and create or update a PR only when explicitly requested and after relevant checks pass.

## Safety

- Keep credentials, tokens, and other secrets out of source, logs, shared artifacts, and responses.
- Obtain explicit approval before taking destructive or irreversible actions.
- Limit access and changes to what the current task requires.
