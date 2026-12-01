---
name: arch-manage
description: Read, author, review or explicitly migrate a repository-local .arch/ desired-state model, including nested graphs and operation contracts. Use arch-init for an absent model.
---

# Maintain an Arch model

Always use this skill for operating an existing Arch model: reading, populating,
editing, reviewing and validation, including the handoff from arch-init.
Read the target repository's instructions. Versions 5–7 start at `.arch/graph.json`;
older models retain their documented entry. Missing schema/entry is a diagnostic,
not permission to invent or migrate.

`.arch/SCHEMA.md` defines the local construction format, not the operating workflow.
For ordinary navigation and content questions, start with the graph and relevant
Markdown; a full schema read is not a mandatory prelude. Consult relevant schema
sections when constructing/changing graph structures, validating format, resolving
format uncertainty or handling an unfamiliar version. Respect local contracts over
portable defaults; reuse previously read rules only while that schema is unchanged.

## Read and analyze

Read the overarching goal, glossary as needed and applicable current ADRs. In
v7 the root knowledge manifest locates these documents. Traverse relevant nodes,
connections, operation contracts, subgraphs and Markdown sections. Resolve refs
relative to their containing file; node identity includes the defining graph.

In v7 a block stays defined in its parent graph when refined. Its subgraph's
owner points back to it. Membership determines containment; cross-references
only establish use. Derive incoming connections from source nodes. Distinguish
structural uses/reads/writes from control calls/transitions. Follow call interfaces
rather than jumping into foreign internal steps. Include decisions scoped to the
selected nodes and their contained descendants; global decisions need no duplicate
links. State bounded-analysis root/operation, connection types, depth and omitted
scopes. Stop when evidence answers the question or identifies a gap.

Code references are locators, including unverified optional symbols. Inspect/run
application or test code only within task authorization. Historical reports do
not prove present conformity; state unknown coverage and revisions.

## Author and reorganize

For v7 use the four roles block/start/decision/outcome. Keep node definitions
canonical and outgoing connections local to their source. Only blocks can own
subgraphs; passive blocks need no invented flow. Preserve public operation IDs
and results while refining internals. Named entries/results form explicit
contracts, with case/result meanings at nodes and ID selectors on connections.
Treat added results as caller-impacting interface changes. Reuse shared blocks
through public operations; keep transitions local. The portable contract is not
a replacement for an older repository's own schema.

For v1–v6 preserve their local ownership, edge, C4 and flow rules. In particular,
v6 self-owned architecture nodes, contains/entry edges and entry-edge call targets
remain valid under v6. Updating this skill changes no repository model version.

Keep goals, ADR status/scope, glossary meanings and requirements supported by
evidence. Preserve aliases, provenance and unresolved contradictions. Keep one
canonical requirement text; external originals remain canonical until relocation
is authorized. Structural correctness never establishes application correctness.

Before edits, reread affected inputs and inventory incoming refs and document
fragments. Stage shared replacements, compare original hashes before adoption,
repair affected links and preserve unrelated/concurrent changes. A review alone
authorizes no repairs. Model-only work leaves mapped application/tests untouched.

Separate structural errors, incomplete drafts and unsupported behavior under the
local schema. Diagnose absent case/result routing, unknown requirements and
contract mismatches without inventing behavior. In v7 incomplete drafts remain
editable; parallelism/events/recursive calls remain outside supported flow
semantics. Test reports stay outside the desired-state model.

## Explicit migration

Migrate only when requested. Read [Migration procedure](references/migration.md),
the source contract and the target portable contract it links. Authorization to
update skills does not authorize migrating repository models or external docs.
Use arch-init for an absent model.

## Report

State evidence, changes and actual checks. Separate requirements, proposals,
history, open questions and unverified implementation. Report traversed boundaries
and preservation diagnostics when relevant. For a requested navigation comparison,
freeze questions/starting inputs, respect the adoption gate and log each search
or read's purpose, path/range, displayed lines/bytes, useful result and repeats;
compare answer quality as well as effort.
