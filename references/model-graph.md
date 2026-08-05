# Model evidence graph

> **Last verified**: 2026-08 against the upstream projects listed below.
> **Sources paraphrased**: Graphiti README and MCP documentation (Apache-2.0) for episodes, provenance, and temporal validity; Graphify README and `docs/how-it-works.md` (Apache-2.0 / legacy MIT notices) for deterministic AST extraction, source locations, confidence classes, and NetworkX node-link export; Microsoft GraphRAG documentation and output schemas (MIT) for text-unit provenance, claim extraction, incremental indexing, and local/global/DRIFT retrieval; Neo4j LLM Graph Builder README (Apache-2.0) and `llmgraph` README (MIT) for the comparison table.

> **Related**: ← `SKILL.md` (workflow entry point) • `validation.md` (Q4 deep dive, failure-mode catalog) • `dfd-mermaid.md` (the DFD this graph projects) • `security-requirements.md` (the requirement quality gate the `SATISFIES` / `VERIFIED_BY` path enforces) • `../assets/model-graph.schema.json` (artifact contract) • `../scripts/model-graph.py` (semantic checks, projection, and queries)

The model evidence graph is the threat model's **epistemic and traceability layer**. It records what the model knows, where each fact came from, which statements are still assumptions, how each threat was derived, and whether each threat reaches a response, requirement, test, and tracker item.

## Build one when it changes the work

**The graph is not a default.** It is real cost — hand-authored JSON with referential integrity, on the order of the report itself — and a threat model that would ship fine without it is not improved by a parallel bookkeeping artifact. Build it when at least one of these is true:

| Trigger | What the graph buys |
|---|---|
| The model will be **revised over time** — a baseline exists, or this is a per-change / agile pass | `SUPERSEDES` + validity windows keep the *why* of every past decision; `impact` says what to re-check before you edit a threat |
| **Several sources must be reconciled** — architecture docs, code, interviews, a vendor questionnaire | `CONTRADICTS` makes source conflict a checkable state instead of a paragraph someone has to notice |
| **Traceability is a deliverable** — FDA premarket, IEC 81001-5-1 / 62443-4-1, ISO 26262, or any audit that asks "show me the evidence for this requirement" | The evidence → threat → control → `SR-###` → test chain *is* the artifact the auditor wants, and it is machine-checkable |
| **Coverage is contested** — a large DFD where "did we look at every element?" can't be answered by reading | `analyze --stage q2` turns unreviewed elements into a list |
| The user asks for it | — |

Skip it for a one-shot, low-stakes model (internal tool, no regulator, no baseline to maintain, small enough to read in one sitting). Record the decision in one line — "no evidence graph: single-pass model, no traceability requirement" — so the next pass knows it was a choice, not an omission. When in doubt on a system that will be revisited, build it: retrofitting provenance after the fact means inventing it.

If a graph is built, it is **required working state, not a deliverable to assemble at the end**. A graph reverse-engineered from the finished Markdown records only what the report already says; it cannot tell you what the report is missing. Build it as answers arrive and run the gates in order.

## What it must be able to answer

The graph earns its place only if these queries change what ships:

1. Which DFD elements and flows have not been reviewed for threats?
2. Which threat rests on an assumption nobody has checked?
3. Which sources contradict one another?
4. What threats, controls, and tests must be revisited if an assumption turns out to be wrong?
5. Can a reviewer trace a threat backward to evidence and forward to verification?

If your graph can't answer these, it is a visualization of the Markdown and should be dropped.

## Artifact contract

- `out/<system>-threat-model.md` — the human review and decision document.
- `out/<system>-model-graph.json` — the evidence, assumption, and traceability graph.

The JSON contract is `assets/model-graph.schema.json`; a worked graph is `assets/model-graph-example.json`. Validate shape, then semantics:

```sh
check-jsonschema --schemafile assets/model-graph.schema.json out/<system>-model-graph.json
python3 scripts/model-graph.py validate out/<system>-model-graph.json
python3 scripts/model-graph.py self-test          # regression suite for the analyzer itself
```

`check-jsonschema` is optional; `model-graph.py` uses only the standard library and must still run.

| Artifact | Purpose | Default |
|---|---|---|
| Model evidence graph | Provenance, uncertainty, temporal change, coverage, contradiction, impact | When a trigger above applies |
| TM-BOM | OWASP TML interchange, tracker import, pipeline integration | Only when requested |
| Risk registry | Deployment-specific environmental scoring and residual decisions | Only after workflow A is locked, and requested |

### Text-only harnesses

When the harness cannot write files, emit the graph as a second fenced JSON block after the Markdown. Don't collapse it into a prose assumptions list — that loses edges, provenance, temporal state, and every machine-checkable property. Keep a minimum graph small rather than omitting it.

### Sensitivity

The graph is often **more** sensitive than the report: it joins architecture facts, unmitigated threats, source locations, and unresolved assumptions. Set `model.sensitivity` to at least `internal` and apply the same or stricter access controls as the design documents.

- Store redacted source summaries — never credentials, tokens, customer identifiers, PHI, or confidential document text.
- A locator names a path, commit, section, or text-unit ID. Never copy a secret-bearing line into the graph.
- A graph reference is not permission to redistribute the source.

## Core model

A typed temporal property graph with three top-level collections.

### Episodes

An `episode` is an append-only source record: a user statement, document, code observation, tool result, external source, model inference, decision, or review. Every node and edge cites at least one `EP#`.

Episodes are provenance, not proof. A `model_inference` episode accurately records *that the assistant inferred something*; it does not make the inference an observation. Useful locators: `architecture.md#identity-and-session-flow`, `src/auth/session.ts:issueSession`, `graphify-out/graph.json#AuthService-to-UserRepository`, `graphrag:text_unit:8c4...`, `ADR-042`, `SEC-IT-018`.

### Nodes

| Family | Types | Meaning |
|---|---|---|
| System model | `system`, `actor`, `asset`, `component`, `data_store`, `data_flow`, `trust_boundary`, `environment`, `data_class`, `persona` | Q1 model and DFD elements |
| Epistemic | `observation`, `assumption`, `question`, `external_reference` | What is seen, inferred, unknown, or catalog-backed |
| Analysis | `threat`, `hazard` | Q2 hypotheses and safety consequences |
| Response | `control`, `requirement`, `decision` | Q3 treatment and testable obligations |
| Closure | `test`, `tracker_item` | Q4 verification evidence and normal-workflow handoff |

Hold these distinctions rigorously:

- **Observation** — directly supported by a source or deterministic tool result.
- **Assumption** — falsifiable, treated as true for modeling, not yet established. Requires a `falsifier` and a confidence.
- **Question** — an unknown that blocks validation but need not block drafting.
- **Threat** — a hypothesized attack scenario, never a confirmed vulnerability.
- **Decision** — a human or governance choice, including acceptance and transfer.

### Edges

```text
data_flow -ORIGINATES_AT-> actor/component/data_store
data_flow -TERMINATES_AT-> actor/component/data_store
data_flow -CROSSES-> trust_boundary

observation -SUPPORTS-> assumption
observation -CONTRADICTS-> assumption/observation
threat -DERIVED_FROM-> observation/assumption/external_reference
threat -TARGETS-> actor/component/data_store/data_flow/asset/boundary
threat -TRIGGERS-> hazard

threat -MITIGATED_BY-> control
control -SATISFIES-> requirement
requirement -VERIFIED_BY-> test
threat -TRACKED_BY-> tracker_item
```

Exactly one response class per threat:

- `ELIMINATED_BY` → the control or decision that removes the risky path. Needs an owner and a `VERIFIED_BY` path.
- `TRANSFERRED_TO` → the actor or decision naming the receiving party. Put the concrete `transferred_control` in the edge or decision `properties`.
- `ACCEPTED_BY` → a status-`accepted` decision whose `properties` carry `rationale`, `decision_maker`, `decided_at`.

Multiple `MITIGATED_BY` edges are fine (layered controls). Mixing response classes on one threat is not: record the design-time response once and handle residual acceptance in workflow B.

## Evidence honesty — the failure mode specific to this artifact

Every gap the analyzer reports can be made to disappear by editing a status string. That is a real hazard when an assistant is both the author of the graph and the party being checked by it: the cheapest path to a clean `analyze` run is to relabel an inference as an observation, or flip `proposed` to `validated`. A graph that has been quieted that way is worse than no graph — it launders assistant reasoning into apparent provenance and hands a reviewer false assurance.

Three rules, enforced by `validate`:

1. **An `observation` may not cite only `model_inference` episodes.** If the assistant reasoned it out rather than reading it somewhere, it is an assumption with a falsifier. (`inference-as-observation`, ERROR)
2. **Nothing reaches `validated` / `verified` / `implemented` on inference alone.** An inference cannot confirm itself. (`inference-as-evidence`, ERROR)
3. **`verified` is earned, not asserted.** A requirement or control marked `verified` must have a `VERIFIED_BY` test that is itself `verified`. At design time the honest statuses are `proposed` and `implemented`. (`unearned-verified-status`, ERROR)

The corresponding discipline while building: when you infer something, write `model_inference` in the episode, `assumption` in the node, and a cheap falsifier in the `falsifier` field. That is the *correct* output, not a deficiency to be cleaned up — an unresolved assumption is the raw material of §4's closing block.

## Confidence, status, and time

`confidence` says how strongly the cited episodes support the statement (`low` / `medium` / `high` / `confirmed`). `status` says what the team currently does with it (`proposed`, `validated`, `refuted`, `superseded`, `implemented`, `verified`, …). A high-confidence inference is still `proposed` until a source, test, or reviewer validates it.

`episode.recorded_at` is when evidence entered the model; `valid_from` / `valid_to` are when the *fact* was considered true. `valid_from` is optional on nodes and edges and inherits from the earliest cited episode — don't hand-write a timestamp per row when the evidence already dates it.

When a fact changes, don't erase it:

1. Append an episode describing the new evidence or decision.
2. Set `valid_to` on the old node and its obsolete edges; move the old status to `superseded` / `refuted` / `retired`.
3. Create a versioned node — `ASM3.v2` with `properties.artifact_id: "ASM3"` — so the report's stable ID still resolves.
4. Add `ASM3.v2 -SUPERSEDES-> ASM3` and re-create only the edges that remain true.
5. Run `impact` before rewriting dependent threats or controls.

## Workflow gates

Run the stage checks in order; each one activates the checks that stage is responsible for. Exit codes distinguish *broken* from *open*:

| Code | Meaning | What to do |
|---|---|---|
| `0` | Clean, or advisory warnings | Continue |
| `1` | ERROR — the artifact is internally broken, or claims evidence it doesn't have | Fix before continuing |
| `3` | GAP — no errors, but open work | Fix it *or* carry it explicitly into §4. Never silence it |

```sh
python3 scripts/model-graph.py analyze out/<system>-model-graph.json --stage q1
python3 scripts/model-graph.py analyze out/<system>-model-graph.json --stage q2
python3 scripts/model-graph.py analyze out/<system>-model-graph.json --stage q3
python3 scripts/model-graph.py analyze out/<system>-model-graph.json --stage q4
python3 scripts/model-graph.py trace  out/<system>-model-graph.json T1
python3 scripts/model-graph.py impact out/<system>-model-graph.json ASM1
```

### Intake — evidence before conclusions

Create an episode whenever a new source cluster arrives: interview round, architecture document, code snapshot, configuration result, catalog lookup, review decision. Then add only the security-significant nodes and edges it supports. Classify as you go: directly stated or deterministically extracted → `observation`; necessary but unverified → `assumption` with a cheap falsifier; conflicting or missing → `question` plus `CONTRADICTS`; assistant reasoning → `model_inference` episode and `proposed` nodes.

### Q1 — system model, then projection

Build actors, components, stores, flows, boundaries, environments, assets, and assumptions **before** drawing the DFD. Record one `ORIGINATES_AT`, one `TERMINATES_AT`, and each `CROSSES` per flow; put protocol, authentication, sensitivity, owner, environment type, and trust zone in structured node properties.

Then project the diagram rather than authoring it twice:

```sh
python3 scripts/model-graph.py mermaid out/<system>-model-graph.json
```

This emits the DFD in the `dfd-mermaid.md` conventions — rectangle external entities, rounded processes, cylinder stores, one dashed subgraph per trust zone, three-field zone labels — from `LOCATED_IN` / `CONTAINS` / flow edges. Paste it into §1. A diagram generated from the graph cannot drift from it, which removes the most common conformance defect: a DFD that no longer matches the element catalog beside it. Hand-edit the projection only for layout, and push any content change back into the graph.

Resolve structural errors before enumeration. Proposed assumptions may remain — they become Q4 work rather than invisible premises.

### Q2 — make coverage queryable

Every threat gets at least one `DERIVED_FROM` (observation, assumption, or external reference) and one `TARGETS` (the affected element or flow). Preserve STRIDE, vector, persona, CAPEC/CWE, and stratum in `properties`.

For an element with no applicable threat, set `properties.threat_review: "no_applicable_threat"` **and** `properties.review_rationale`. Don't use that disposition to suppress an element globally when other STRIDE categories still need review; record a dedicated observation for cell-level rationale when the distinction matters. An uncovered element is unfinished work, not a cosmetic warning.

### Q3 — connect response to engineering work

Exactly one response class per threat. Keep layered controls as separate `control` nodes when they have distinct owners or verification methods. Link controls → `SR-###` requirements (write them to `security-requirements.md`), requirements → named tests, threats → tracker items. This gate catches ownerless controls, untracked threats, and mitigations with no path to a test.

### Q4 — trace, challenge, and close

Q4 adds unresolved assumptions, active contradictions, refuted bases, supersession errors, and planned-but-unrun tests.

**Open assumptions are reported, not required to be closed.** A design-time model legitimately carries assumptions nobody has checked. `analyze --stage q4` ranks each open assumption by *leverage* — how many current threats rest on it — which is exactly the ordering §4's **"What this draft can't settle (and who can)"** block asks for. Take the ranked list, name who can answer each one, and state which `T#` / `SR-###` flip if the guess is wrong.

Inspect the top threats individually with `trace`; run `impact` on every open or recently changed assumption. Don't mark a checklist item complete because a node exists — use the trace to inspect its evidence and its closure path.

## External graph adapters

External tools are **evidence and retrieval adapters**. The portable JSON graph stays authoritative: it carries the threat ontology, the human decisions, and the deterministic checks.

**Graphify — code and repository adapter.** Best when source, configuration, or SQL schemas are available; useful for Q1 model/reality conformance and the code-centric validation pass, because edges come from tree-sitter rather than an LLM. Use scoped `query` / `path` / `explain` calls instead of importing the whole repository graph. Record one `code_observation` episode per snapshot or query (version, content hash, stable locator). Promote only security-significant facts: authentication paths, authorization checks, parsers, storage access, secrets access, external clients, protocol handlers, boundary crossings. Map its confidence classes honestly — `EXTRACTED` → observation when the source location resolves; `INFERRED` → `proposed` observation or assumption; `AMBIGUOUS` → `question`, never an observation. Its graph is a current repository map, not a truth ledger; history lives in your episodes and validity windows.

**Microsoft GraphRAG — large-corpus discovery.** For source sets too large or narrative to read directly: architecture collections, ADR archives, requirements, procedures, incident reports, regulatory submissions. `documents.id` and `text_units.id` become episode locators. Entity and relationship summaries stay `proposed` until the cited text units are inspected. Covariates with status `SUSPECTED` become assumptions or questions; `TRUE` / `FALSE` are still LLM assessments — read the source before marking anything validated or refuted. Community reports are retrieval aids, never provenance on their own. GraphRAG's `period` is an index-merge marker, not a fact-validity interval. Indexing is expensive and prompt-sensitive; it is not warranted for an architecture packet that fits in context.

**Graphiti — optional temporal runtime.** The closest match to this ontology (episodes, validity, provenance, custom entity types, hybrid retrieval, incremental updates). Use it when a team needs cross-session graph memory or a shared graph service. Ingest episodes as structured data with prescribed types matching this schema; use a per-model group/namespace; treat learned entities and edges as `proposed` until reviewed; export reviewed changes back to the JSON before calling the model reproducible; disable telemetry and choose a local backend for sensitive designs. It needs Python, a graph backend (Neo4j / FalkorDB), and an LLM/embedding setup — which is why it is an adapter, not a dependency.

| Also considered | Useful for | Why it isn't the core graph |
|---|---|---|
| Neo4j LLM Graph Builder | Document-to-Neo4j extraction, custom schema, visualization, chat | Needs Neo4j/APOC plus an app deployment; builds a document graph without temporal assumption and decision semantics |
| `llmgraph` | Lightweight GraphML/GEXF/HTML generation and associative exploration | Elicits world knowledge from an LLM/Wikipedia seed; no controlled threat ontology, source-level provenance, or contradiction handling |
| Curated KG/LLM paper lists | Research and design references | Bibliographies, not artifacts |

## Quality rules

- No node or edge without an episode.
- No observation whose only support is the assistant's own reasoning.
- No `validated` / `verified` status without evidence that could establish it.
- No validated assumption without an active `SUPPORTS` edge.
- No threat without both `DERIVED_FROM` and `TARGETS`.
- No Q3 threat without exactly one response class and a tracker item.
- No mitigation without an owner and a path to a named test.
- No active contradiction hidden in prose.
- No destructive update where `SUPERSEDES` can preserve history.
- No bulk import of an extractor's graph as trusted model truth.
- No graph-only conclusion: material facts and decisions still appear in the human-readable threat model.

## Upstream references

- [Graphiti](https://github.com/getzep/graphiti) — temporal context graphs, episodes, provenance, validity windows, prescribed entity / edge types, MCP runtime.
- [Graphify](https://github.com/Graphify-Labs/graphify) and [How Graphify works](https://github.com/Graphify-Labs/graphify/blob/v8/docs/how-it-works.md) — deterministic AST extraction, source locations, confidence classes, incremental hashing, NetworkX node-link output.
- [Microsoft GraphRAG](https://github.com/microsoft/graphrag), [index outputs](https://microsoft.github.io/graphrag/index/outputs/), [query overview](https://microsoft.github.io/graphrag/query/overview/) — text-unit lineage, claims, incremental indexing, local / global / DRIFT retrieval.
- [Neo4j LLM Graph Builder](https://github.com/neo4j-labs/llm-graph-builder) — schema-guided document extraction and Neo4j visualization.
- [`llmgraph`](https://github.com/dylanhogg/llmgraph) — recursive LLM graph generation and GraphML / GEXF / HTML export.
