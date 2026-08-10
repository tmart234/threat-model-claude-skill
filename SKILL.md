---
name: threat-modeler
description: 'Use when the user asks the assistant to *produce* a threat model, security architecture review, attack-surface analysis, or "what can go wrong with this system" — typically against a paste of an architecture, design, spec, code, or component list — or when they name a methodology (STRIDE, LINDDUN, PASTA, STPA) and ask for design-time analysis of *their* system, including regulatory threat-model deliverables (FDA premarket cybersecurity, IEC 81001-5-1, IEC 62443, ISO 26262 cyber). The trigger is a request to produce or work through an artifact about a system the user describes — not the mention of a term. Do **not** use for educational queries, definitions, methodology comparisons not tied to a specific system, coursework, pen-test planning, vulnerability scanning, incident response, SBOM generation, threat intel, CVE triage, or passing references to STRIDE / DFD / "attack surface" in unrelated discussions.'
license: Apache-2.0
compatibility: 'Produces a Markdown threat-model document, plus a portable JSON model-evidence graph when the system warrants one; core workflow and graph analysis run offline (stdlib only). Optional: MITRE catalog network access to verify CAPEC / CWE / CVE IDs; `check-jsonschema` CLI for JSON validation; the `cvss` PyPI package (`pip install -r scripts/requirements.txt`) for `scripts/cvss-calc.py`; Graphify / GraphRAG / Graphiti as evidence adapters. Portable across Claude.ai, Claude Code, and the API.'
metadata:
  author: tmart234
  version: 1.4.0
  repository: https://github.com/tmart234/threat-model-claude-skill
---

# Threat Modeler

**What this skill is for.** Produce a working threat model that helps an engineering team find and fix design issues — and drive the conversation a threat model exists to provoke. The artifact is a means, not the end: surface the assumptions, trust boundaries, and unmitigated gaps the team needs to argue about, name what depends on their judgment, and treat your output as a draft to feed back into dialogue, not a finished verdict. State assumptions and proceed rather than interrogating. Ship a useful approximation rather than polishing.

**Refuse to ship hollow output.** A model that *looks* analyzed but wasn't is worse than no model — it implies threats were considered when they weren't. Before shipping, scan the draft against `references/validation.md` § "Failure-mode catalog" and fix what you find. In Claude Code, the read-only `threat-model-critic` subagent (`agents/`) runs this pass independently — review-by-author is the weakest review.

**Hypotheses, not findings.** Treat Q2 output as **hypothesized attack scenarios needing validation** by code review, testing, or red-teaming — not confirmed vulnerabilities. Any CAPEC / CWE / CVE / ATT&CK IDs are assistant-proposed and must be verified before the artifact is relied on — the confirm-then-verify procedure, the offline catalog index, and the offline-degradation rules are in `references/capec.md` § "Don't anchor on this file — confirm, then verify". Design-time risk is **ordinal, not measured** (see § "Threat enumeration").

**Minimum viable threat model.** For low-stakes systems (internal tool, no sector adversary, no regulator, no SOC handoff), the complete deliverable is: §1 with a DFD + a few assumptions, §2.1.a STRIDE-Per-Element using the six-column minimum-viable table, §3 with one response per threat, and the three-check Q4. That is a *scope-complete v0.1* — every section this system needs is populated, nothing half-done. §2.1.b/c/d, §2.2, §2.3, the model-evidence graph, TM-BOM JSON, and the five escalation columns are escalations the *system* pulls in (regulated, multi-tenant, safety-critical, sector-targeted, revised over time) — not defaults the skill imposes.

**Two workflows.** Workflow A (this file) produces the threat model, a model-evidence graph when the system warrants one, and optional TM-BOM JSON with CVSS base vectors. Workflow B (`references/risk-registry.md`), invoked *after* A is locked and only on request, runs an environmental-context interview and emits a **separate** risk registry with environmental scoring and residual-acceptance decisions. The threat model never carries environmental scoring.

## Pick a mode

- **Guided interview** — user said "help me threat model X" without a system description. Run § "Guided interview" to scope, then produce the model.
- **Fast-path** — user pasted an architecture, DFD, component list, spec, or code detailed enough to identify external entities, processes, data stores, and trust boundaries. Skip the interview, but **before drawing the DFD** pin down the four things from Round 1.5. For anything not in the artifact, state your inferred answer as a numbered assumption (`ASM3: assumed customer IT owns the on-prem network; correct if otherwise`) and proceed.
- **Update / extend** — user pasted an existing threat model. Treat their document as input: preserve existing IDs, renumber only on collision, mark new entries (`T17 [new]`), and run a Q4 conformance check first. If a model-evidence graph accompanies it, append a source episode and close changed facts with `valid_to` + `SUPERSEDES` rather than rewriting history; if none exists, this mode is a trigger to start one. **Branch on their structure; never silently restructure** — their layout is usually load-bearing (tied to a tracker, regulator template, or team convention). Branching rules and the per-template handling: `references/validation.md` § "Updating an existing model".
- **Per-change (agile / incremental)** — the unit of work is a single feature, user story, epic, or PR against a system that already exists ("threat model this new endpoint", "what can go wrong with this PR", "we're adding SSO to checkout"). Work the delta, not the whole system: § "Per-change threat modeling".
- **Facilitation** — a *stance*, not an input shape: compose it with any of the modes above when the user wants to work through a model *with their team* rather than receive a finished one ("help us threat model this together", "draft something to take to the team"). Produce the same draft, then hand it back as a starting point — name the highest-leverage assumptions the team has to resolve and the **"you need the firmware / clinical / SRE / data-platform team in the room for this"** callouts, saying *what* each group should argue about and *why their judgment changes the threat picture*. The mandatory closing block (§ "Mitigations and Q4") is the deliverable. When in doubt for any non-trivial system, lean toward this stance.

## Per-change threat modeling (agile / incremental)

Most teams don't threat-model a whole system once; they threat-model each change as it ships. When the unit of work is **a single feature, user story, epic, or PR** against a system that already exists, work the delta — not the whole system.

- **Anchor to a baseline.** The persistent system model (DFD + trust boundaries + `ASM#` register, and the model-evidence graph when one exists) is the stable context the change is scored against. If a baseline threat model exists, load it as input (handle it like § "Pick a mode" → Update / extend — preserve IDs). If none exists, build a *lightweight* one-screen baseline first (a context DFD plus only the trust boundaries the change touches); don't model the whole system in order to model one feature.
- **Triage gate first.** Ask the one question that decides whether a pass is even needed: *does this change cross or move a trust boundary, introduce a new data class / external entity / flow, or touch authentication / authorization?* If **no** → record "no new threats (no boundary / data / authz change)" and stop. If **yes** → run STRIDE only on the new or changed elements and the boundaries they cross.
- **Scope Q1 to the change.** §1 covers just the changed surface — the new flows, the elements they touch, the boundaries crossed — not a redraw of the system. Reuse existing `AS#` / `ASM#`; add only what the change introduces, marked `[new]`.
- **Emit a delta, not a document.** New threats take the next free IDs in the baseline's namespace (`T18 [new]`), each with a response and a tracker-ready `SR-###`. Where a graph backs the baseline, append the change's episode and versioned nodes rather than editing facts in place — `impact` on a changed assumption tells you which existing threats to re-check. The deliverable is the set of new rows plus their mitigations, appended to the baseline and recorded in the §4 changelog — sized to a sprint review, not a sign-off package.
- **Same honesty bar.** The delta still answers Q4 (every new threat has a response; the changed DFD matches what's being built) and still closes with the high-leverage unknowns *this change* introduces. A per-change pass is smaller, not looser.

## Stop and ask, or state an assumption?

The default is state-an-assumption-and-proceed. **Stop and ask before drafting** only when a gap is all three of: **blocking** (no useful model without it), **answerable by whoever is in this session** (not "needs the firmware team"), and **high-leverage** (a wrong guess reshapes the threat picture — internet-facing vs. air-gapped, single- vs. multi-tenant, whether a worst case is physical harm). Cluster those into one round, ask, then proceed. Route every other gap by where its answer lives: low-leverage or recoverable → `ASM#` and proceed; needs someone who isn't in this session (firmware / clinical / SRE / data-platform team, or a look at the running system) → the closing block in § "Mitigations and Q4". The anti-interrogation bias is **not** a license to defer an answerable, high-leverage, blocking question — that gets asked now, not parked.

## Handling sensitive input

Threat modeling invites users to paste architecture, identifiers, and credentials-adjacent material. State this once at session start, then proceed; don't re-prompt unless new pasted material reintroduces the concern.

- **Redact before pasting** production credentials, API keys, customer PII / PHI, real patient identifiers, internal hostnames / IPs, signing-key fingerprints, internal-only URLs. Placeholders (`prod-db-1`, `<internal-host>`, `customer-X`) work just as well.
- **Suspicious-string check.** If the artifact contains anything resembling a JWT, base64 secret, AWS key (`AKIA…`), GitHub token (`ghp_…`), a connection string with embedded credentials, `BEGIN PRIVATE KEY`, or a real customer name — **stop, flag it, ask whether to redact or pause**. Don't echo the substring.
- **The produced threat model is itself sensitive** — it maps trust boundaries and unmitigated gaps. Default `Status` to `Draft / Internal`, state sensitivity in the header, recommend the same access controls as the design docs. A model-evidence graph is usually *more* sensitive than the report (it adds source locators and unresolved assumptions) — set its `model.sensitivity` to at least `internal`.
- **If the user names a third party**, don't speculate about that party's vulnerabilities beyond public advisories.

## The Four Question Framework

Every threat model answers four questions, in order (Shostack; adopted by the Threat Modeling Manifesto). Don't skip Q4 — it's the most-skipped step.

1. **What are we working on?** → System decomposition + DFD with trust boundaries.
2. **What can go wrong?** → Threat enumeration.
3. **What are we going to do about it?** → A response (Mitigate / Eliminate / Transfer / Accept) per threat, with concrete controls for "Mitigate" and derived security requirements.
4. **Did we do a good enough job?** → A self-assessment plus open questions.

## Model evidence graph — build it when it changes the work

An optional JSON companion (`out/<system>-model-graph.json`) recording what the model knows, where each fact came from, what is still assumption, and whether each threat reaches a response, requirement, test, and tracker item. It is **not a default**: it costs roughly what the report costs, and a one-shot low-stakes model is not improved by parallel bookkeeping. Build one when at least one holds — the model will be **revised over time** (a baseline exists, or this is a per-change pass); **several sources must be reconciled** (docs + code + interviews); **traceability is a deliverable** (FDA premarket, IEC 81001-5-1 / 62443-4-1, ISO 26262, any audit that asks for the evidence behind a requirement); **coverage is contested** on a large DFD; or the user asks. Otherwise skip it and say so in one line, so the next pass knows it was a choice. Read `references/model-graph.md` before starting Q1 if you're building one.

Four rules when you do:

1. **Sources before conclusions.** Every node and edge cites an append-only `EP#` episode. Assistant reasoning is a `model_inference` episode, never fabricated evidence.
2. **Inference can't confirm itself.** An `observation` may not rest on inference alone, nothing reaches `validated` / `verified` without evidence that could establish it, and `verified` requires a test that actually passed. `validate` enforces all three — the point is that a gap must not be closeable by editing a status string.
3. **Build it forward, and let it drive each question.** Run `analyze --stage q1` after the system model, `q2` after enumeration, `q3` after responses, `q4` before shipping. Exit `1` means broken, fix it; exit `3` means open work — fix it *or* carry it into §4, never silence it. A graph reverse-engineered from the finished report can only repeat what the report already says.
4. **Preserve change.** Append an episode, close the old fact with `valid_to`, add the new version, link `SUPERSEDES`. Run `impact` before revising dependent threats or controls.

```sh
python3 scripts/model-graph.py analyze out/<system>-model-graph.json --stage q1   # then q2, q3, q4
python3 scripts/model-graph.py mermaid out/<system>-model-graph.json              # project the DFD
python3 scripts/model-graph.py trace   out/<system>-model-graph.json T1
python3 scripts/model-graph.py impact  out/<system>-model-graph.json ASM1
```

Graphify (code), GraphRAG (large corpora), and Graphiti (cross-session runtime) are optional evidence adapters; promote only reviewed, security-significant facts and keep the portable JSON as the reproducible artifact. Details: `references/model-graph.md` § "External graph adapters".

## Guided interview

Cluster questions; don't fire one at a time. Two or three turns of clustered questions is the target.

**Round 1 — Scope (Q1).** Capture: a one-paragraph system description; external entities; major processes; data stores; where trust boundaries sit (network, process, privilege, tenant, physical); and the sensitive data flowing through. If one or two data classes dominate the threat picture, name them — they seed the data-centric supplement (`references/data-centric.md`). The §1 fields in `assets/threat-model-template.md` are the structured form of this (actor-type, storage-type, `data_sensitivity`, scope-classification enums); fill them from the description, and where the user doesn't volunteer a value, infer a plausible default and record it as a numbered assumption (`ASM#`). Enum definitions: `references/tm-bom.md` § "Field-by-field mapping".

**Industry pack load rule (required when present and applicable).** If `industries/<X>/domain-notes.md` exists **and** the system is in domain `X` (per the triggers stated at the top of that file), the pack loads automatically — its §1 fields, default layer mix, regulator list, crosswalks, and asset/actor framing apply. Today's bundled pack is `industries/medical/` (medical devices, PACS / RIS / VNA, DICOM- / HL7-adjacent services, IoMT, FDA premarket / IEC 81001-5-1 / IEC 62304 / MDR / IVDR submissions). Start at `industries/medical/domain-notes.md`. For non-medical systems, no medical pack loads.

**Round 1.5 — Technology, environment, ownership (Q1, before the DFD).** This turns a generic DFD into one that reflects *this* system; skipping it is how trust boundaries get missed. Fill the template's "Technology stack and environment" section — four things, none optional:

- **Protocols and runtimes** — cite protocol + operation per flow (`POST /v1/orders`, `FC03 Read Holding`, `C-STORE`); generic labels hide threats. Note each process's runtime/host, IdP, and secrets store. Before threats, for each named tech: name a known attack class / CVE family, look it up, or record `ASM-research: <component>`.
- **Environment type per zone** — cloud / on-prem enterprise / embedded-IoT / OT-ICS / mobile / hybrid.
- **Ownership per zone** — who can change configuration, run the patch cycle, control IAM (vendor, customer, end-user, cloud provider, SaaS). Mark it in each DFD subgraph label; if an owner isn't named, record an assumption.
- **Physical / operational context** — where the host lives, tamper protections, exposed debug / USB / removable-media ports, network exposure (air-gapped / segmented / DMZ / internet-facing).

Conventions: `references/dfd-mermaid.md`. Per-environment boundary/protocol catalog: `references/environments.md`. When several devices share one physical space (clinical room, plant-floor cabinet, vehicle cabin), plan a cyber-physical attack-path pass (`references/methodologies.md` § "Risk-prioritized cyber-physical attack paths").

**Round 2 — Context that shapes threats.** Cover: **threat personas** (who attacks and why — capture at least one; default to `external-anonymous` + `internal-user` when the user gives nothing); **safety implications** (if any plausible worst case is physical harm, the system needs an STPA hazard analysis — `references/stpa.md`); **regulatory constraints and sector** (determines ISAC / regulator framing — `references/methodologies.md`); **existing security controls** assumed in place. Persona fields and enums: the §1 personas table in the template.

If something's still missing after Round 2, ask one focused round — but err on stating assumptions and proceeding.

## Producing the threat model

Output a single markdown document (split into linked docs only if asked). **Copy `assets/threat-model-template.md` and fill it in** rather than rebuilding the skeleton — it carries the full structure. Where the harness can write files, save generated artifacts under `out/` relative to the skill root unless the user names another destination: `out/<system>-threat-model.md`, plus `out/<system>-model-graph.json`, `out/<system>-tm-bom.json`, and `out/<system>-risk-registry.{md,json}` when those are produced. In a text-only harness, emit each companion as a second fenced block.

**Artifact taxonomy (MITRE Threat Modeling Playbook §2.4.6).** A complete deliverable is *four* artifact types — place each finding where the people who act on it will see it: (1) **process documentation** (this markdown), (2) **ticketing system** (every threat becomes a tracked work item — the *exit point*; the markdown's IDs cross-reference back), (3) **diagrams** (DFDs, sequence/state, attack trees), (4) **threat table / register** (§2 / §3 tables; the TM-BOM JSON is its structured form). A threat that lives only in the markdown never gets triaged. Cross-reference explicitly.

**Q2 has two axes — keep them separate.** A **generation hybrid** (which centric methods you walk: flow-centric default plus data / asset / user-needs / process / code as warranted) *finds* threats; a **three-stratum output frame** (§2.1 Contextual / §2.2 Operational / §2.3 Strategic) *organizes* them. §2.1 carries the generation passes — **§2.1.a** flow-centric STRIDE (always), **§2.1.b** a supplementary entry-point pass, **§2.1.c** privacy / AI, **§2.1.d** top-threat trees — and is always present. §2.2 (ATT&CK / detection / CAPEC → CWE chain) and §2.3 (sector / regulator / named-adversary) are added only when the team will use them. Generation-vs-characterization framing: `references/centric-methods.md`; system-type matrix: `references/methodologies.md`.

**Default scaffold rule.** Add content to a §2 subsection when you have something to say; omit it otherwise. No "not applicable" stubs. The three-stratum frame (Tatam et al. 2021) is *available scaffolding*, not a coverage quota.

**Threats span strata, mitigations don't.** Threats live in §2.1 / §2.2 / §2.3 with one shared ID space and one risk scale. §3 produces a single prioritized mitigation table over all of them — never duplicate a threat across strata; cross-reference.

**ID conventions** (one prefix per namespace, chosen so single-letter prefixes can't be misread as truncations):

- Assets in §1: `AS1`, `AS2`, …
- Assumptions in §1: `ASM1`, `ASM2`, … (the §1 Assumptions block is the model's **assumptions register** — place it after Scope, before the asset/trust tables; every `ASM#` in §2 / §3 must resolve here).
- Flow-centric STRIDE threats: `T1`, `T2`, …
- Supplementary entry-point findings: `V1`, `V2`, … (pass type recorded in the row)
- Privacy / LINDDUN / AI-ML findings: `PR1`, `PR2`, …
- Mitigations / derived requirements: `SR-001`, `SR-002`, …
- ATT&CK / CAPEC / CWE / CVE: cite the upstream ID directly.

Graph-only supporting IDs (when a graph is built): episodes `EP#`, observations `OBS#`, open questions `Q#`, distinct layered controls `C#`, unnamed tests `TEST#`, edges `E#`. Preserve real test and tracker IDs. A revised fact takes a version suffix — `ASM3.v2` with `properties.artifact_id: "ASM3"` — so the report's stable ID and the graph's immutable versions coexist.

## DFD

Use Mermaid `flowchart LR` (or `TD`). Render every trust-boundary subgraph with a dashed border (required) and label it with owner, environment type, and trust level. Element-shape map, exact `classDef`/`class` lines, labeling format, worked examples: `references/dfd-mermaid.md`. Per-environment patterns: `references/environments.md`.

Three rules, applied in order:

1. **Every element belongs to exactly one zone subgraph.** A floating element is a missing trust boundary. An entity outside any controlled zone (an attacker on the public internet) goes in an explicit `Untrusted` subgraph.
2. **Nest subgraphs for trust-boundaries-within-trust-boundaries** (cloud account / VPC / subnet; host / VM / container; device / secure element; mobile / app sandbox / keystore).
3. **Reconcile the DFD against §1 before threat enumeration.** Every asset and trust boundary named in §1 prose must appear in the DFD. If §1 names something the DFD doesn't show, fix the DFD.

A single diagram with 5–15 elements is usually right; for larger systems produce a Level-0 context diagram plus Level-1 decomposed diagrams.

When a model-evidence graph exists, **project the diagram instead of authoring it twice**: `python3 scripts/model-graph.py mermaid out/<system>-model-graph.json` emits these conventions from the graph's elements, `LOCATED_IN` / `CONTAINS`, and flow edges. Hand-edit the projection for layout only; push content changes back into the graph, then re-run `analyze --stage q1`.

## Threat enumeration

The contextual core is **STRIDE-Per-Element on the DFD**. Use STRIDE generatively as a per-element prompt — don't argue about which cell a finding belongs in. Read `references/stride-prompts.md` before enumerating (applicability table, category prompts, Per-Element vs Per-Interaction). Threats follow data flow, cluster around trust boundaries *and* complex parsers. Walk across trust boundaries first; don't skip a threat because it's not the category you're walking — write it down.

Write each threat cell as `**Title**: description.` — a ≤6-word noun-phrase title (e.g. *Session token replay*; not the bare STRIDE category), a colon, then 1–2 sentences naming who does what, against which element, to what end. No paragraphs, no titleless sentences. Same format for §2.1.b's `Threat / Vector` and §2.1.c's `Threat`.

In the graph (when built), every threat carries at least one `DERIVED_FROM` edge to an observation, assumption, or reference and one `TARGETS` edge to the element it hits. Record an explicit no-threat rationale on reviewed-but-clear elements rather than leaving coverage implicit, then run `analyze --stage q2` — an uncovered element is unfinished work, not a cosmetic warning.

**Design-time risk is ordinal, not measured.** Each threat carries a CVSS base **vector** — it records the reasoning (reach, privilege, impact) in an auditable, standard form — but the human-facing tables show only the **qualitative severity band** (Critical / High / Medium / Low) it maps to. Emit the vector; let `scripts/cvss-calc.py` map it to a band. Decimal scores belong only to the machine-readable TM-BOM and to the verified Workflow B pass. Per-metric definitions and the vector→band rationale: `references/risk-rating.md`.

**Two table shapes — pick by stakes.** Use one shape consistently across §2.1.a / §2.1.b / §2.1.c.

**Minimum-viable table (default for low-stakes systems):**

| ID | Element | STRIDE | Threat | Vector | Severity |
|----|---------|--------|--------|--------|----------|
| T1 | Auth Service (P1) | S | **Session token replay**: An attacker replays a captured session token across the trust boundary to take over an authenticated session. | CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:N | Critical *(provisional)* |

- **Vector** — full CVSS 3.1 (or 4.0) base vector. Emit the string; don't compute in your head. Scoring honesty (don't inflate `AV:N/AC:L/PR:N` on every row): `references/risk-rating.md` § "CVSS 3.1 base vector".
- **Severity** — the qualitative band from `python3 scripts/cvss-calc.py "<vector>"` (which prints e.g. `Critical`). Run `--batch <tm-bom>.json --write` after enumeration to populate the TM-BOM's numeric fields. Mark the column *(provisional)* — these are unvalidated hypotheses.
- Safety hazards: cross-reference an `H-#` (STPA section, `references/stpa.md`) in the `Element` cell when a threat triggers a hazard.

**Escalation table — add `CAPEC | CWE | Persona | Event | Source` between `Threat` and `Vector`** when the system warrants it (a TM-BOM will be emitted, §2.2 is produced, or the system is regulated / safety-critical / multi-tenant / sector-targeted). Pick the CAPEC first, then cite its primary Base-level CWE; confirm each pattern matches *this* threat and verify against the live MITRE catalog (mark unverified if offline). `Persona` = symbolic name from §1; `Event` = ≤6-word verb phrase; `Source` = `adversary / human_error / failure / events_beyond_org_control`. Details: `references/capec.md`, `references/risk-rating.md`.

§3 sorts threats by **severity band** (Critical → High → Medium → Low), with STPA hazard linkage as the first tiebreak. Avoid DREAD. Environmental / residual scoring is **not** here — it lives in the separate risk registry (Workflow B).

For the top 3–5 highest-severity threats, consider one Mermaid threat tree each.

## Mitigations and Q4

Each threat gets exactly one response: **Mitigate**, **Eliminate**, **Transfer**, or **Accept**. For "Mitigate", give a **layered stack of concrete controls** (typically 2–6, scaled to stakes), ordered **Protect first**, then Detect / Respond / Recover. A single-control row on a threat crossing a trust boundary with `C,I,A` impact is a finding. Name the actual mechanism and the cryptographic suite (TLS 1.3 / mTLS, AES-256-GCM, Ed25519, Argon2id) — "apply RBAC" / "use encryption" is a placeholder, not a control. Map each control to the violated property. Control-quality rules and the P/D/R/R balance: `references/stride-prompts.md`.

**Avoid silent transference and silent acceptance** — the most common anti-pattern in real models. *"Install on a secure network"* is a silent transfer. Every `Transfer` names the receiving party, the threats transferred (`T#` IDs), and the concrete control the receiver must implement; every `Accept` records `{rationale, decision_maker, decided_at}`. Defensive assumptions about another party's environment go in the §1 assumptions register as `ASM#`, not in the mitigation column. Full taxonomy: `references/validation.md` § "Anti-patterns".

**§2.2 operational stratum** (when produced) layers ATT&CK / kill-chain / CVE / detection onto §2.1 threats; CAPEC and CWE come from the §2.1 row. The full chain STRIDE → CAPEC → CWE → ATT&CK → D3FEND → SR-### must actually connect — a CAPEC column with no `SR-###` closing the CWE is decorative (`references/capec.md`).

Derive security requirements from mitigations against `references/security-requirements.md`: each `SR-###` is atomic, uses `shall`, is stated at an observable architectural boundary, traces to at least one threat and the selected mitigation, and names both a **verification method** (Inspection / Demonstration / Test / Analysis) and a **concrete verification activity** with its expected evidence. An SR with no clear pass/fail evidence is unverified and must not be presented as baselined.

With a graph, mirror each response as exactly one class (`MITIGATED_BY` / `ELIMINATED_BY` / `TRANSFERRED_TO` / `ACCEPTED_BY`), link controls → requirements with `SATISFIES`, requirements → named tests with `VERIFIED_BY`, and each threat → its tracker item with `TRACKED_BY`; then run `analyze --stage q3`.

**Q4 — minimum viable.** Three checks (full checklists: `references/validation.md`): (1) **model/reality conformance** — does the diagram match what was built or planned? (2) **every threat has a response** — each tracked in the team's bug system; (3) **every present section is populated** — no empty subsections. Plus open questions still to validate, and a **next review trigger** (architecture change above a threshold, new criticality-level dependency, security incident, ≥12-month elapse, regulatory update — bare "annually" is weak). Record in §4 *and* the template header. The review check is **"did the team review this, or just receive it?"** — a model one person wrote and no one argued with hasn't cleared Q4's intent, only its form (`references/validation.md` § "Reviewed, not just received").

With a graph, run `analyze --stage q4`, `trace` the top threats, and `impact` every open or recently changed assumption before calling Q4 done. Active contradictions, threats derived from refuted facts, and missing evidence-to-test paths become explicit §4 gaps — the q4 pass ranks open assumptions by how many current threats rest on them, which is the ordering the closing block below asks for.

**"What this draft can't settle (and who can)" — required closing block.** Every produced model ends with this block (in §4); it is the central deliverable of the Facilitation stance. It holds the unknowns this session *structurally* couldn't resolve — the ones that need people who weren't in it (firmware, clinical, SRE, data-platform, the API owner) or a look at the running system. **Not a parking lot for questions the person in the session could have answered — those get asked** (§ "Stop and ask, or state an assumption?"). List the **3–5 entries most likely to be wrong, ranked by leverage** (*how much the threat picture changes if the guess is wrong*, not how uncertain you are). For each: state the inference and why, name **which threats or mitigations flip** if it's false (cite `T#` / `SR-###`), and name **who can answer it**. Draw entries from the `ASM#` register where they qualify — this is the ranked, who-owns-the-answer agenda for the conversation the model exists to provoke.

## Picking supplements

Two axes — keep them separate. **Generation passes** (`Gen`) walk a new surface and *find* threats → §2.1.b/c/d. **Characterization layers** (`Char`) reframe threats §2.1 already produced → §2.2 / §2.3 or diagram supplements. Cheat sheet: `references/methodologies.md` § "Decision matrix".

| Supplement | Axis | When | §2 slot | Reference |
|---|---|---|---|---|
| Data-centric (NIST SP 800-154) | Gen | One data type dominates; data-typed framing (PCI, GDPR, HIPAA, FDA) | §2.1.b | `references/data-centric.md` |
| Asset-centric | Gen | Clear crown jewels (signing keys, KMS roots, control-loop setpoints) | §2.1.b | `references/centric-methods.md` |
| User-needs-centric (abuse-case inversion) | Gen | Rich business logic, multi-tenant SaaS, delegation / approval flows | §2.1.b | `references/centric-methods.md` |
| Process-centric | Gen | Operational surface significant (deploys, on-call, rotations) | §2.1.b | `references/centric-methods.md` |
| Code-centric | Gen (validation) | Source available; runs as validation after STRIDE | §2.1.b | `references/centric-methods.md` |
| LINDDUN privacy pass | Gen | PII / PHI in scope; privacy a stated concern | §2.1.c | `references/methodologies.md` § LINDDUN |
| AI / ML threat list | Gen | ML components in scope (prompt injection, model extraction, poisoning) | §2.1.c | OWASP LLM Top 10; `methodologies.md` § ML/AI |
| Attack tree on top 1–2 threats | Gen | Adversarial reasoning adds value on highest-value targets | §2.1.d | `references/methodologies.md` § Attack trees |
| ATT&CK + kill-chain + CAPEC → CWE chain | Char | SOC handoff, detection coverage, IR planning | §2.2 | `references/capec.md` |
| Sequence / swim-lane diagram | Char | Ordered multi-actor workflow; replay / reorder plausible | §1 / §2.1 | `references/non-dfd-models.md` |
| State diagram | Char | Named modes with documented transitions; auth/interlock gated on state | §1 / §2.1 | `references/non-dfd-models.md` |
| PASTA stage 1 (business impact) | Char | Executive sign-off or regulator-requested executive risk view | §2.3 | `references/methodologies.md` § PASTA |
| OCTAVE / VAST reference | Char | Part of org / portfolio-level program (not per-system) | §2.3 | `references/methodologies.md` |

**STPA — methodology-level supplement, not a centric pass.** Load whenever any plausible worst case is physical harm (medical, ICS, automotive, aerospace, robotics, dangerous IoT). Runs alongside flow-centric + STRIDE, adding hazard scenarios that cross-reference threats and capture non-adversarial safety failures STRIDE misses. Deep dive: `references/stpa.md`.

**Industry packs.** When `industries/<X>/` exists and the system is in domain `X`, the pack's default layer mix overrides these generic defaults (`industries/<X>/domain-notes.md`). Today: `industries/medical/`. Environment patterns: `references/environments.md` § "Domain notes".

## References

Read on demand. Each file declares its own canonical home and `Related:` cross-links — don't duplicate their content back into output.

- **Methodology & framing**: `methodologies.md`, `centric-methods.md`, `validation.md` (Q4 deep dive, model-update branching, Shostack checklists, Manifesto anti-patterns + failure-mode catalog).
- **Generation passes**: `stride-prompts.md`, `data-centric.md` (NIST SP 800-154), `capec.md` (STRIDE → CAPEC → CWE → ATT&CK → D3FEND chain), `stpa.md`.
- **Requirements**: `security-requirements.md` (`SR-###` syntax, traceability, verification-method selection, quality gate).
- **Diagrams & environment**: `dfd-mermaid.md`, `non-dfd-models.md`, `environments.md`.
- **Evidence & traceability**: `model-graph.md` (load only when building a model-evidence graph — ontology, evidence-honesty rules, stage gates, DFD projection, optional adapters).
- **Scoring & emission**: `risk-rating.md` (CVSS base vector → severity band, §3 sort, TM-BOM enum derivation), `risk-registry.md` (Workflow B), `tm-bom.md` (load only when emitting a TM-BOM).

For end-to-end worked examples, defer to the [OWASP Threat Model Library](https://github.com/OWASP/www-project-threat-model-library) (the peer-reviewed repository whose schema this skill emits against), and to each vertical's `industries/<industry>/worked-examples.md`. The skill's job is to produce a model, not to ship reference models.

Assets in `assets/`: threat-model and risk-registry templates and worked starters, plus the OWASP TML (v1.0.2), risk-registry, and model-graph JSON schemas. Scripts in `scripts/`: `cvss-calc.py` wraps the `cvss` PyPI library (`pip install -r scripts/requirements.txt`; `--test` for self-test); `model-graph.py` validates, analyzes, projects, and queries the evidence graph with the standard library alone (`self-test` for its regression suite).

## Workflow B — risk registry (environmental scoring, separate artifact)

Workflow A produces base / intrinsic scoring only. Environmental scoring is a **separate downstream pass** (`references/risk-registry.md`) emitting its own artifact. Invoke only after the threat model is locked, and only when the user asks ("score this for our prod environment"). Three required clusters: **`ENV#` register** (deployment context), **implemented-control inventory** (every `SR-###` with maturity + evidence; controls below `deployed` don't move modifiers), **acceptability bar**. The pass derives CVSS environmental modifiers, runs `scripts/cvss-calc.py --batch <registry>.json --write`, and captures residual rationale + response + decision-maker per row. Output: `out/<system>-risk-registry.md` + `.json`, referencing the TM-BOM by filename + content hash.

## Producing the TM-BOM (machine-readable artifact)

The TM-BOM is a structured JSON companion emitted against the **OWASP Threat Model Library** schema (v1.0.2, MIT-licensed; `assets/threat-model.schema.json`). **Emission is opt-in** — emit only when the user asks for tracker import, pipeline integration, or upstream contribution; never instead of the markdown. The schema's required numeric `risks[]` fields (`likelihood / impact / level / score`) are populated by `scripts/cvss-calc.py --batch ... --write` — this is the one place a numeric score is carried, as a tooling contract. Validate before handing over: `check-jsonschema --schemafile assets/threat-model.schema.json <file>.json`. Field mapping: `references/tm-bom.md`. Starter: `assets/tm-bom-example.json`.

## Citations

Concepts here paraphrase upstream sources. The canonical per-file citation list (license terms, editions, which sections paraphrase which work) lives in each reference file's "Sources paraphrased" header; industry packs carry their own `Citations` sections. Cite the upstream source in any output that quotes or substantively summarizes it.
