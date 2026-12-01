---
name: plan-tasks
description: Define a repository-grounded feature and the self-contained implementation tasks that deliver it. Use to clarify requirements, feature acceptance and overall verification, task dependencies, blockers, change boundaries, and checks. Produces English Markdown specifications without publishing or implementing them.
---

# Plan Tasks

Define the complete feature requested by the user, then break it into tasks that together deliver that feature. Each task owns one coherent, independently verifiable result, including the tests needed for that result. Write the feature and every task specification in English, regardless of the language of the request.

## Ground the request

Inspect the target repository's applicable project instructions, relevant implementation, interfaces, and tests. Use the current repository unless the user names another target. If the target is unavailable, ask for its location or access; do not present speculative tasks as ready for implementation.

Resolve discoverable questions through inspection. Ask about material uncertainty in goals, behavior, scope, or constraints before finalizing affected tasks. Carry forward decisions already made. Leave minor implementation choices to the implementer.

## Define the feature, tasks, and relationships

- Give the feature its own title, context, scope, exclusions, external prerequisites and blockers, affected areas, interfaces and constraints, observable acceptance criteria, and overall verification. Make it understandable without the original conversation or task sections. Do not put temporary task IDs or a task list in the feature specification.
- Assign every feature outcome to a task. Assign the feature's overall verification to a named task by its descriptive title; when integration work is needed and no task owns it, define a dependent integration task. The feature is complete only when its criteria and overall checks are satisfied.
- Split by reviewable outcomes, not individual coding steps or a fixed task count. One small request may need one task.
- Give each task the shared goal and enough context, constraints, scope, exclusions, acceptance criteria, and checks to stand alone without the original conversation or other task descriptions.
- Assign stable IDs such as `T-001`; preserve them when revising tasks. List direct prerequisites by ID and describe the required predecessor result within each dependent task. Identify external prerequisites and known blockers separately. Do not mark an unresolved blocker as completed.
- Identify expected changed files and affected areas from repository evidence. Distinguish existing paths from proposed new paths. Include relevant tests, manifests, generated files, and shared configuration when they are expected to change.
- Use change boundaries to plan dependencies. Tasks that change the same file must be combined or sequenced, even when they touch different sections. Also check for incompatible interfaces, schema assumptions, generated outputs, or ownership of the same behavior across different files.
- Establish shared contracts before parallel tasks depend on them. Mark tasks as eligible to run in parallel after their prerequisites are satisfied only when their expected changes and contracts are compatible. Make necessary integration and cross-component verification an explicit task or part of a dependent task. Keep the dependency graph acyclic.
- If implementing a task would require changes outside its boundary that may conflict with another task, instruct the implementer to return that conflict for replanning.

## Deliver

Read [references/task-template.md](references/task-template.md) when preparing the result. Output the complete feature specification first, followed by the task sections in its Markdown structure, with no separate overview. Include the feature goal in each task.

Before delivery, check that every feature outcome and overall check has a task owner, every prerequisite resolves to a defined task or identified external prerequisite, blockers are visible, parallel claims are justified, and feature and task acceptance criteria cover relevant behavior and failure cases. Use verification commands only when supported by repository evidence; do not claim checks were run.

Default to text output. Write planning files only when requested and to the requested destination; ask for a destination if file output was requested without one. Do not implement tasks, dispatch workers, manage worktrees, run review loops, or create external issues.
