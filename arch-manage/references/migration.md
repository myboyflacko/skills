# Explicit migration to Arch v7

Use only for a requested model migration. Read the source local schema and the
[target portable contract](../../arch-init/assets/SCHEMA.md). Skill maintenance
alone does not authorize changing repository models or external documents.

## Snapshot and map

Snapshot current working inputs, including uncommitted bytes, and inventory all
incoming graph/document links and fragments. Stage the replacement outside the
live model. Keep source snapshots, old-to-new identity/path mappings, preservation
inventories and diagnostics outside the resulting `.arch/`.

Account for every element, membership, interaction, operation, entry, step, case,
result, call continuation, requirement, code locator, ADR status/scope and term.
Preserve IDs where meaning survives; record every changed graph-qualified identity.
Do not infer missing membership, runtime order, decision authority or requirements.
Unmapped or incompatible meaning blocks adoption rather than being discarded.

## Rebuild nested ownership and knowledge

Replace fixed C4 levels with ordinary blocks while preserving documented roles,
boundaries and containment. Do not turn containment into execution order.
For v6 move each canonical self-owned architecture definition into its enclosing
block's graph. Root blocks live in the root graph. Its former self graph can
become its subgraph: remove the duplicate self definition, set reciprocal owner,
and preserve its actual children and internal behavior. For other source versions,
map from their own ownership rules directly rather than guessing a v6 intermediary.

A block may be atomic; create a subgraph only for supported internal structure.
Replace contains edges with definition membership, and canonical reference nodes
with direct target refs on connections. Preserve shared identities; references do
not create multiple owners. Repair all moved Markdown paths and fragments.

Move goal/ADR/term navigation into the root knowledge manifest. Keep original
Markdown texts and canonical external locations unless moving them is in scope.
Preserve accepted/proposed/superseded status, scope, supersession, requirements,
verification criteria, aliases and distinct term meanings. Translate old
motivates/applies-to/uses-term knowledge into manifest, ADR frontmatter and context
links without losing meaning. Unknown status/scope remains an explicit draft gap.
Any old rules/index text must have an inventoried surviving destination.

## Convert flow and connection meaning

Map architecture interactions into uses/reads/writes only when their documented
meaning supports it. Move their explanatory prose to source-node context sections.
Do not infer a synchronous operation call from a general interaction description.
Retain distinct meaningful interactions through documented operations and steps;
if the target cannot express them, preserve the source and report the incompatibility.

Convert old starts/decisions/outcomes into the corresponding roles. Convert actions
to executable blocks with documented operation/results. Convert call steps to
single-operation blocks whose calls connection addresses a canonical block and
public operation. Preserve exact callee-result continuations. Missing action
results are a migration diagnostic, not permission to invent a success contract.

For every callable entry, create a public operation with its reachable results.
Map old (graph, entry-edge ID) and (graph, outcome ID) to canonical block/operation
and result IDs. For v6 attach existing flows to the corresponding refined block;
start IDs match operation IDs and terminal IDs match public results. Preserve
multiple operations, shared steps and common results. Resolve collisions through
explicit mappings applied to every ref and selector.

Convert decision labels into stable cases with their explanation at the decision
node. Connections select case/result IDs through on. Replace entry-edge navigation
with operation/start correspondence. Local transitions stay local. Map old
cross-graph flow calls through public contracts; do not invent direct internal
jumps, inline code or delete calls to make the model validate.

Repository-relative code strings become file locators. Keep valid existing
symbol information, but do not claim it was resolved or verified. Unsupported
parallelism, recursion or events retain their original explanation and diagnostics.
Version declarations become 7 only after all semantic destinations are accounted for.

## Verify and adopt

Compare semantic inventories and texts, not counts. Check node/graph identities,
canonical definitions, reciprocal acyclic ownership, reachability, path/fragment
resolution, knowledge scope, public contracts, case/result coverage, per-entry
reachable outcomes and supported nonrecursive invocation. Keep draft gaps visible;
unsupported or unmapped source meaning blocks declaring a migration complete.

Recheck original hashes before replacement, including any external files whose
links change. Concurrent edits block adoption. Preserve originals and report the
changed inputs. Do not overwrite external rollback changes. Model migration leaves
application/test files unchanged and does not imply implementation conformity.
Ordinary rollback does not promise crash-safe storage. Report actual checks,
preservation mappings and remaining diagnostics.
