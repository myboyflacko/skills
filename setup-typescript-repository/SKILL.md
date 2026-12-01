---
name: setup-typescript-repository
description: Bootstrap an empty or agent-configuration-only TypeScript repository for agentic coding with npm, ESLint, Prettier, Vitest, AGENTS.md, INDEX.md, and a repository-local LLM wiki. Use to initialize a TypeScript project with a complete package.json and agent standards. Always generate the complete scaffold and never update a repository that already contains project files.
---

# Set Up a TypeScript Repository

Create a deterministic TypeScript repository scaffold from a question-by-question requester interview. Keep the interview and all generated content in English. Refer to the person answering as `user` or `requester`; do not use a personal name.

## Resolve and Preflight

1. Use the current working directory unless the requester explicitly supplies another target.
2. Load `llm-wiki-setup` completely and resolve its `scripts/setup_wiki.py` to an absolute path. Stop with a clear dependency error if unavailable.
3. Run this skill's preflight before asking questions:

```bash
python3 /absolute/path/to/setup-typescript-repository/scripts/setup_agentic_repository.py check TARGET
```

The target may contain only an optional normal `.git` directory or Git worktree file and the existing agent configuration directories `.codex/`, `.claude/`, and `.agents/`. Preserve those directories and all of their contents without inspection or modification. Each allowed agent configuration entry must be a real directory, not a file or symbolic link. Any other entry, including another hidden file or directory, makes the target non-empty. A `.git` symbolic link is unsafe. On any conflict, abort the entire setup before interviewing or writing; never update, merge, replace, or complete an existing scaffold.

## Use the Interactive Interview

The interview requires Plan Mode and the real `request_user_input` interface. If it is unavailable, stop and tell the requester to switch to Plan Mode. Do not replace it with plain-text multiple-choice questions.

Call `request_user_input` with exactly one question each time. Provide two or three mutually exclusive, meaningful choices, put the recommended choice first, and derive later choices from accepted earlier answers. Wait for each answer before asking the next question.

Ask in this order:

1. Project type: packaged application/service, simple CLI/automation, or library.
2. Node.js major version: 24 recommended, then 22 and 26. The selected runtime must be active on PATH before generation; Node 22 requires at least 22.13.0.
3. Target audience for the project goal. Adapt choices to the selected project type.
4. Primary outcome for that audience. Adapt choices to the audience and type.
5. Quality priority, such as reliability, speed of iteration, or ease of use, using project-relevant wording.
6. Scope boundary: the most important thing this project should deliberately not become or own.
7. Synthesize two or three distinct goal candidates from those four answers. Each candidate must be one short English paragraph of two to four sentences. Ask the requester to select one; the selected paragraph is the final goal.
8. Whether an issue tracker is used. If yes, ask separate one-question rounds for its name, access method, project assignment, team assignment, and workspace assignment. Offer `Not applicable` where an assignment may not exist and omit that value from generation.
9. Git base branch. Recommend `dev` unless an unborn repository already has a symbolic branch, in which case recommend that branch. For a repository with commits, choices must be existing branches.
10. Whether additional project-specific safety or prohibition rules are needed. If yes, collect them as separate rules without inventing any.
11. Show a concise final summary and ask for confirmation with a selector. Include the directory-derived project name, a one-line Purpose synthesized from the confirmed goal, project type, Node.js version, complete goal, tracker values or omission, base branch, safety rules or omission, preserved agent configuration directories, generated paths, verification, and applicable local Git actions.

Do not ask for a project name: use the target directory basename, lowercased for the npm package name. Store only the confirmed goal, not the intermediate interview answers or any second direction artifact.

## Prepare Git After Confirmation

Inspect Git without changing it before the final confirmation, then apply these rules only after approval:

- Without `.git`, generate the scaffold and skip all Git mutations. The selected base branch records the future default.
- For an unborn Git repository, leave Git state and its current symbolic branch unchanged. Generate the scaffold but do not stage or commit it. Use that symbolic branch as the generated base branch.
- For a Git repository with commits, require the selected existing base branch and no working-tree changes outside `.codex/`, `.claude/`, or `.agents/`. Create or switch to `feature/setup-agentic-repository` from that base, then generate and commit locally.
- Existing changes inside the allowed agent configuration directories may remain in place, but never stage or commit them as part of the scaffold. If switching to the selected base would endanger those changes, abort and ask the requester how to proceed.
- Abort on any other dirty path, a missing selected base branch, or ambiguous branch state. Preserve unrelated work.
- Never push and never create a pull request.

## Generate Atomically

Run the generator only after confirmation and Git preparation. Repeat `--safety-rule` for multiple rules and omit all declined tracker fields:

```bash
python3 /absolute/path/to/setup-typescript-repository/scripts/setup_agentic_repository.py create TARGET \
  --wiki-setup-script /absolute/path/to/llm-wiki-setup/scripts/setup_wiki.py \
  --project-type app \
  --node-version 24 \
  --project-purpose "ONE_LINE_PURPOSE" \
  --goal "TWO_TO_FOUR_SENTENCE_GOAL" \
  --base-branch "BASE_BRANCH" \
  [--issue-tracker-name "TRACKER" --issue-tracker-access "ACCESS" \
   --issue-tracker-project "PROJECT" --issue-tracker-team "TEAM" \
   --issue-tracker-workspace "WORKSPACE"] \
  [--safety-rule "RULE"]
```

Use `app`, `cli`, or `library` according to the selected type. The generator:

- creates an ESM TypeScript project with `src/main.ts` for an application or CLI, or `src/index.ts` for a library;
- writes `package.json`, resolves compatible development dependencies with local npm, and creates `package-lock.json`;
- sets the selected Node.js version in `.nvmrc` and `engines`, with matching Node type definitions;
- configures strict TypeScript checks, a separate build configuration, ESLint, Prettier, and Vitest;
- provides npm scripts for linting, formatting, type checking, tests, and builds, plus application/CLI start commands or library exports with declarations;
- creates a fixed `.gitignore`, a useful README, and `tests/.gitkeep` without an initial test;
- creates populated `AGENTS.md` and root `INDEX.md` files;
- initializes the wiki, registers the `project` tag, and records the confirmed goal directly in `wiki/project/project_goal.md`;
- verifies a clean locked install with `npm ci`, linting, formatting, type checking, Vitest configuration, builds, package contents, application/CLI startup, and the extended wiki; and
- removes `node_modules`, build output, and other verification artifacts before publishing all files from its temporary staging area.

Python 3.11+ runs the generator and wiki helper; it is not part of the generated TypeScript project. The target needs the selected Node.js runtime and npm.

Existing `.codex/`, `.claude/`, and `.agents/` directories are outside the generated scaffold. The generator preserves them byte-for-byte and excludes them from publication and rollback.

Missing tools, dependency resolution failures, invalid inputs, failed checks, or publication conflicts leave the target without generated project files. Report the resolved wiki path and created/unchanged counts printed by the generator.

## Inspect and Commit

1. Inspect all generated files and the complete diff.
2. Run `git diff --check` when Git is present.
3. In a Git repository with commits, stage only the generated scaffold and commit locally with `feat: set up agentic TypeScript repository`.
4. Do not stage or commit unrelated or previously untracked content. Do not push or create a pull request.

Finish with a short outcome followed by the labels required by the generated `AGENTS.md`. State the branch and local commit, or explicitly state why Git actions were skipped.
