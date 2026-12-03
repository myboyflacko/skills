# Project

**Name:** {{PROJECT_NAME}}

**Purpose:** {{PROJECT_PURPOSE}}

## Project Index

Use `INDEX.md` in the repository root for initial orientation and the project’s documented test, lint, and type-check commands.
When an entry point, top-level domain, or its responsibility changes, update `INDEX.md` in the same change.

## Additional Project Context

Code and configuration are authoritative for current behavior.

Apply these rules whenever the task concerns the listed topics, including equivalent wording.

- **Goal · scope · success criteria** — Read `goal.md` before planning or implementing. Flag material deviations. Update `goal.md` in the same change when the requester confirms a change to the goal, its boundaries, or its success criteria.
- **Architecture · stack · design decision** — Follow applicable accepted ADRs in `adr/`. Investigate apparent conflicts using current code, configuration, and decision history. Ask the requester only when an unresolved conflict materially affects the task. Record each confirmed decision in a new numbered ADR linked to `goal.md`. When replacing a decision, mark the old ADR as superseded and link both records.
- **Domain term · definition · rename** — Use `glossary.md` for project terminology. Add confirmed new terms or update changed definitions in the same change. Preserve aliases that remain in use.

## Working Standards

- Derive task-specific standards from `goal.md` and applicable accepted ADRs, including architecture, stack, and verification practices.
- Follow the project’s existing test layout.
- Change only what directly belongs to the task. Run the smallest safe, relevant verification, along with checks required by the project.
- Keep output short and limited to relevant results.

## Workflow

For tasks that change files, implement the change, run applicable checks, inspect the diff, and follow the commit policy below. Fix task-related failures and rerun affected checks.

For read-only tasks, inspect the current checkout and report findings in the requested format. Keep files, branch, index, and history untouched.

## Final Response

For tasks that change files, begin with a short outcome statement. Then use these labels, separated by blank lines, without Markdown headings:

- `**Changed**`: changed files and what changed
- `**Verification**`: checks performed and any relevant checks skipped
- `**Open / Risks**`: only when work remains or risks exist
- `**Git**`: branch, commit, and PR status compactly on one line

## Gitflow

For tasks that change files in a Git repository, follow the project’s agreed branch and commit policy:

- Keep task edits and direct pushes off `main`. Use `main` for releases. Use the exact Git ref `{{BASE_REF}}` as the base for new work.
- Check status and branches at the start. If an existing working branch clearly matches the task, continue there directly.
- Otherwise, create a branch from `{{BASE_REF}}` with exactly one purpose: `feature/*`, `fix/*`, `refactor/*`, or `docs/*`. Use the normal working directory for sequential and small tasks.
- If the base ref is missing, follow the project’s documented procedure for obtaining it. If that does not resolve it, pause branch creation and ask which ref to use or how to establish it.
- Before switching branches, check staged, unstaged, and untracked changes. Stay on a suitable task branch when edits can be made safely there. If switching would carry over, overwrite, or mix unrelated work, use a separate worktree when feasible. Ask only if safe isolation is unavailable. Preserve existing changes and staging.
- Commit only task-related changes. Inspect the staged diff and defer the commit if task changes cannot be isolated safely from existing staged work. Report unrelated findings only as open work. By default, commit completed changes locally with a functional commit message, unless the requester directs otherwise.
- Push the working branch and create or update a PR only when explicitly requested and after relevant checks pass.

## Safety

- Keep credentials, tokens, and other secrets out of source, logs, shared artifacts, and responses.
- Obtain explicit approval before taking destructive or irreversible actions.
- Limit access and changes to what the current task requires.
