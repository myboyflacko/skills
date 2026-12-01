# Arch model — version 7

A nested desired-state model entered through `.arch/graph.json`, without mandatory
C4 levels. JSON defines identities, contracts and connections; Markdown holds
purpose, requirements, decisions and terms. This is the complete portable contract
for new models; existing models retain their schema until explicitly migrated.
Always use the arch-manage skill to read, populate, edit and review the model;
this document defines its construction format, not the operating workflow.

## Contents

- [Scaffold and documents](#scaffold-and-documents)
- [Graphs and references](#graphs-and-references)
- [Nodes](#nodes)
- [Operations and refinement](#operations-and-refinement)
- [Connections](#connections)
- [Knowledge and ADR metadata](#knowledge-and-adr-metadata)
- [Validity and supported behavior](#validity-and-supported-behavior)

## Scaffold and documents

Every new model creates these entries; `adr/.gitkeep` preserves an empty directory
in Git and is removed when the first real ADR is added.

| Entry | Purpose and content |
| --- | --- |
| `SCHEMA.md` | This format contract: building blocks, meanings, connections and validity rules. |
| `goal.md` | One overarching goal: why the system exists, its boundary, objectives, supported success criteria and open questions. Also the root block's context; no top-level `desc.md`. |
| `glossary.md` | Project vocabulary: terms, definitions, aliases and distinctions that prevent ambiguous interpretation; explicitly record if none are known. |
| `adr/` | Architecture Decision Records: why a design was chosen, its context, alternatives, decision, rationale, requirements, verification criteria, consequences and open questions, as supported by evidence. An empty directory implies no decisions. |
| `graph.json` | Initial root graph: one ordinary system block with `context: "goal.md"`, no invented operations or subgraph, and the knowledge manifest below. |
| Child context Markdown | A block's responsibility, boundary, requirements and unresolved details, linked by `context`; create only when needed. |

Refinements commonly use `<block-id>/graph.json` with context documents beside it.
Directories aid navigation; graph membership establishes ownership. Keep one
canonical text per requirement/term/decision and link to it. External originals
remain canonical; scaffold documents can point to them. Expose conflicts and unknowns.
Verification reports belong outside `.arch/`; graph validity is not application correctness.

## Graphs and references

Use strict UTF-8 JSON, two-space indentation and a final newline. Reject duplicate
keys, unknown fields and unsupported versions without silently rewriting input.
Field lists below are exhaustive; `?` marks optional fields. Names are nonempty
text. `nodes`, `connections`, `code`, `operations`, `results` and `cases` are arrays;
absent optional arrays mean empty.

- **Graph:** `version: 7`, `id`, `owner`, `nodes`; root additionally requires
  `knowledge` and has `owner: null`. Subgraphs omit `knowledge`.
- **Reference:** `{ "graph": "relative/path/graph.json", "node": "id" }`;
  local targets use `"graph": "graph.json"`. Connection targets additionally
  require `operation` for `calls` and transitions to executable blocks, absent otherwise.
  Owner references contain only `graph` and `node`.
- **Identity:** graph IDs are globally unique and match `[a-z][a-z0-9-]*`.
  Node/operation/case/result IDs match `[a-z][a-z0-9_-]*(/[a-z][a-z0-9_-]*)*`.
  Node identity is defining graph + local ID; names are labels, not identities.
- **Ownership:** each node is defined once in its containing graph. Only a block
  can reference a subgraph, whose sole `owner` points back to that definition.
  Ownership is acyclic; all graphs are reachable from root via subgraphs or references.
  Subgraph membership establishes containment; cross-references establish use.
  Refining or renaming a block preserves its definition and ID; moving/renaming
  its defining file requires repairing references.
- **Paths:** graph references and subgraph paths resolve relative to their JSON,
  stay inside `.arch/` and end in `graph.json`. Markdown paths resolve relative
  to their containing file, may include heading fragments and target existing
  canonical Markdown anywhere inside the repository. Code paths are repository-relative
  regular files. Locators allow no symlink traversal, absolute paths, URLs or wildcards.

There are no graph kind/level, edges/from, reference nodes, parent/children,
contains connections, separate entry edges or copied incoming-connection lists.

## Nodes

| Field | Meaning |
| --- | --- |
| `id`, `type`, `name`, `connections` | Required: local identity, one role below, display label and outgoing connections. Node IDs are unique within a graph. |
| `context?` | Markdown document or heading containing descriptions and requirements. |
| `code?` | Locators `{ "file": "repository-relative/path", "symbol": "optional declaration name" }`; both values are strings. |
| `operations?`, `subgraph?` | Block only: public operation contracts and relative graph path describing internals. |
| `cases?` | Decision only: alternatives, each with `id`, `name`, `context?`; IDs unique within that decision. |

| Role | Meaning and use |
| --- | --- |
| `block` | A responsibility/resource or executable step, independent of architecture size. Passive resources need no operations; executable blocks publish operations even before refinement. |
| `start` | A named entry into an operation. |
| `decision` | Selects one of its declared cases; case meaning lives here, not on connections. Complex checks are ordinary blocks returning results. |
| `outcome` | Ends the current operation and, in a subgraph, returns its matching public result. |

Code locators establish neither implementation, ownership nor test coverage.
File existence may be checked; missing files are locator diagnostics. Symbols
remain unverified locators; compiler-backed resolution is outside this contract.

## Operations and refinement

An **operation** is a publicly callable capability of a block, with fields
`id`, `name`, `results`, `context?`. A **result** is a possible named return outcome,
with fields `id`, `name`, `context?`. Operation IDs are unique per block; result IDs
are unique per operation. Reused result IDs across a block's operations have one
canonical meaning in the public contract/context, not copied into internal steps.

A contract exists independently of internals. Selecting an executable block as
a step names its operation. Atomic blocks still declare possible results; no
implementation is inferred. For a refined block, operation IDs match `start` IDs
and result IDs match `outcome` IDs in its subgraph. Every start of an owned behavior
graph corresponds to an owner operation; each operation's reachable outcomes
match its declared results. Operations may share steps and outcomes. A structural
subgraph of a passive block needs no starts or operation-entry requirements.

Callers route each returned result exactly once; several results may share a
continuation. Refinement preserves public contracts; adding a result requires
caller review. A shared multi-operation block needing different continuations
at different call sites uses separate local one-operation call adapters.

A **call adapter** is an ordinary block with no subgraph, exactly one operation
and one `calls` connection implementing it. Its result IDs match the selected
callee operation and are routed by local result transitions. Sequential calls
require separate steps in a subgraph. Different callers can select different
operations of the same canonical shared block.

## Connections

Connections live on their source node and have exactly `type`, `target`, `on?`.
`target` is a reference as above; `on` selects a source decision-case ID or returned
operation-result ID, only on transitions from decisions or executable blocks.
Connections carry no free-text descriptions or executable conditions; explanations
live at the source case/result in context. IDs are selectors, not conditions.

| Type | Meaning and targeting |
| --- | --- |
| `uses` | General collaboration without temporal order. |
| `reads` | Reads data from a resource. |
| `writes` | Changes data in a resource. |
| `calls` | Waits for the selected public operation of a block to return. |
| `transition` | Advances flow within the same graph; selects `operation` when targeting an executable block, not when targeting a start/decision/outcome. |

Structural `uses`/`reads`/`writes` can cross graphs, have neither `on` nor
`operation`, and imply no sequencing. Cross-graph control uses block operations
through `calls`, never direct jumps into foreign internal steps. Derive incoming
navigation by scanning outgoing connections. Structural cycles are allowed and
do not imply recursive execution.

## Knowledge and ADR metadata

Only the root has `knowledge`, shaped as
`{ "goal": "goal.md", "adrs": [], "glossary": "glossary.md" }`.
Paths are relative Markdown references; `adrs` lists canonical ADR files, initially
empty. Canonical external originals inside the repository can be referenced.
Goal, glossary and ADRs are documents, not node roles. Node context links relevant
terms and decisions without copying their canonical text.

ADR YAML frontmatter requires `status` (`proposed`, `accepted`, `superseded`,
`unknown`) and `scope` (`project` or a nonempty list of graph/node references).
Optional `supersedes` lists canonical ADR paths relative to that ADR. Scope refs
also resolve relative to the ADR and must target blocks. Accepted project decisions
apply globally without duplicate node links; scoped decisions apply to their targets
and contained descendants. Proposed/superseded records remain proposed/historical.
Unknown status/scope is a draft diagnostic, never inferred project authority.
An external canonical ADR whose metadata cannot be changed within scope retains
its bytes and an explicit metadata gap.

## Validity and supported behavior

Supported flow covers sequential progression, decisions, local loops and waiting
operation calls. Parallel execution, joins, events and recursive calls are
unsupported; preserve such requirements as explicit open/unsupported context,
without flattening them into sequential flow. Diagnose static call/refinement cycles.

| Diagnostic | Meaning |
| --- | --- |
| Structural error | Malformed JSON, duplicate IDs, broken references, invalid fields/roles, contradictory ownership, illegal cross-graph transitions or nonexistent operations/cases/results. Never silently rewrite or present as valid. |
| Incomplete design | Missing case/result routes, unreachable declared entries, unmatched operation implementations, missing outcome paths or known unresolved requirements. Drafts remain editable but cannot be declared complete. |
| Unsupported behavior | Preserved requirements outside supported flow semantics; diagnosed separately and ineligible for supported-flow completeness. |

A complete supported flow requires: each start has one unconditional successor;
each decision has at least two cases and one transition per case; each executable
step routes every result of its selected operation once; each public operation has
at least one result; outcomes have no flow successor; every reachable flow step
has a possible path to an outcome. Structural resources/reusable blocks need not
lie on a local entry path. Local loops permit possible termination, not proof of
runtime termination. Completeness is relative to declared interfaces and known
requirements; never invent application errors to fill gaps. Diagnostics prescribe
no editor recovery/storage implementation and prove neither runtime correctness
nor exhaustive test coverage.
