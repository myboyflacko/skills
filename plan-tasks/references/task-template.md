# Feature and task output

Use English Markdown for the feature and every task. Present one complete feature section, followed by consecutive task sections; do not add an overview table. Preserve stable task IDs and code identifiers. Replace these instructions with concrete repository-grounded content. State "None" when a required field has no applicable content.

## Feature section

Keep this section self-contained and free of temporary task IDs so its Markdown can also serve as the body of a GitHub parent issue. Use the feature title as that issue's title.

```markdown
## Feature: <Observable outcome>

### Goal and context

Describe the problem, intended users, current behavior, and complete result.

### Scope

- Define all behavior and deliverables the feature includes.

### Out of scope

- Define relevant boundaries of the feature.

### Dependencies and blockers

- State external prerequisites and known blockers, or None. Do not repeat the
  dependency graph between tasks here.

### Affected areas

- Identify the expected repository areas and shared contracts. Distinguish
  confirmed existing paths from proposed new paths when naming files.

### Interfaces and constraints

- State externally observable interfaces, compatibility, and key constraints.

### Acceptance criteria

- [ ] Describe observable end-to-end results and relevant failure behavior.

### Overall checks and review evidence

- Describe integration or end-to-end checks and evidence needed to accept the
  feature. Name the task responsible for each check by its descriptive title,
  not by a temporary task ID. Give commands only when repository evidence
  supports them; do not claim checks were run.
```

## Task section

```markdown
## T-001: <Concrete result>

### Goal and context

State the larger goal, this task's observable result, relevant current behavior,
and decisions needed to understand and review the task on its own.

### Scope

- Define the behavior and deliverables this task owns, including necessary tests.

### Out of scope

- Distinguish this task from adjacent work.

### Dependencies and blockers

- List direct prerequisite task IDs, or state that there are none. Describe their required outputs
  and the starting state needed to work on this task.
- List known external prerequisites or blockers, or state that there are none. Do not imply that
  an unresolved blocker has been satisfied.

### Expected changes and boundaries

- Name expected changed files and areas; distinguish existing files from
  proposed new paths. Include supporting files when relevant.
- Name any shared files or contracts that require sequencing with other tasks.
- If necessary changes exceed this boundary and could conflict with another
  task, return the conflict for replanning before expanding scope.

### Interfaces and constraints

- Describe required shared contracts and repository constraints. Specify
  inputs, outputs, and failure behavior when another task relies on them.

### Acceptance criteria

- [ ] State observable results, including relevant failure behavior.

### Checks and review evidence

- Specify relevant tests or manual checks using repository conventions.
- Give commands only when verified from the repository. Describe evidence
  needed to review the result and who owns cross-component verification.
```

Keep each task independently understandable. Do not invent runtime status, claim checks were run, or use vague criteria such as “works correctly.”

## Delivery

For text output, provide the feature section followed by each completed task section in dependency order where possible. For a user-specified file destination, preserve the same structure. If only a directory is given, write `feature.md` and one `T-NNN.md` file per task; every file must stand alone. Do not create a separate overview file.
