---
name: threat-modeler
description: 'Use when the user asks the assistant to *produce* a threat model, security architecture review, attack-surface analysis, or "what can go wrong with this system" — typically against a paste of an architecture, design, spec, code, or component list — or when they name a methodology (STRIDE, LINDDUN, PASTA, STPA) and ask for design-time analysis of *their* system. Also use for regulatory threat-model deliverables (FDA premarket cybersecurity, IEC 81001-5-1, IEC 62443, ISO 26262 cyber). The trigger is the request to *produce an artifact*, not the mention of a term. Do **not** use for educational queries, definitions, methodology comparisons not tied to a specific system, coursework, pen-test planning, vulnerability scanning, incident response, SBOM generation, threat intel, CVE triage, or passing references to STRIDE / DFD / "attack surface" in unrelated discussions. When in doubt: is the user asking me to produce an artifact about a system they''ve described? If yes, use the skill; if no, answer directly.'
license: Apache-2.0
compatibility: 'Produces a Markdown threat-model document; core workflow runs offline. Optional: MITRE catalog network access to verify CAPEC / CWE / CVE IDs; `check-jsonschema` CLI for TM-BOM / registry JSON validation; the `cvss` PyPI package (`pip install -r scripts/requirements.txt`) for `scripts/cvss-calc.py`. Portable across Claude.ai, Claude Code, and the API.'
metadata:
  author: tmart234
  version: 1.0.0
  repository: https://github.com/tmart234/threat-model-claude-skill
---

# Threat Modeler

Produce a working threat model for an engineering team. State assumptions and proceed rather than interrogating. Ship a useful approximation rather than polishing. When STRIDE categorization is debatable, record the threat and move on. Before shipping, scan the draft against `references/manifesto.md` § "Failure-mode catalog" — padded asset lists, single-threat-per-element, generic mitigations like "apply RBAC", threat cells that aren't title-plus-description, mitigation table that doesn't match the threat table. A model with those shapes is worse than no model — it implies threats were considered when they weren't.

**Minimum viable threat model.** For low-stakes systems (internal tool, no sector adversary, no regulator, no SOC handoff), the complete deliverable is: §1 with a DFD + a few assumptions, §2.1.a STRIDE-Per-Element using the **six-column minimum-viable threat table** (§ "Threat enumeration"), §3 with one response per threat, and the three-check Q4. That's a finished threat model — not a deficient one. §2.1.b/c/d, §2.2, §2.3, TM-BOM JSON, and the five escalation columns (`CAPEC / CWE / Persona / Event / Source`) are escalations the *system* pulls in (regulated, multi-tenant, safety-critical, sector-targeted), not defaults the skill imposes.

**Two workflows, one skill.** Workflow A below produces the threat model + TM-BOM JSON with **base CVSS vectors**. Workflow B (`references/risk-registry.md`), invoked *after* A is locked, runs an environmental-context interview and emits a **separate risk registry** with environmental scoring and residual-acceptance decisions. The threat model never carries environmental scoring.

## Pick a mode

- **Guided interview** — user said "help me threat model X" without a system description. Run §"Guided interview" to scope, then produce the model.
- **Fast-path** — user pasted architecture, a DFD, a component list, a spec, code, or a description detailed enough to identify external entities, processes, data stores, and trust boundaries. Skip the interview, but **before drawing the DFD** pin down the four things from Round 1.5 (technology stack, environment type, environment ownership, physical/operational context). If any aren't in the artifact, state your inferred answer as a numbered assumption ("ASM3: assumed customer IT owns the on-prem network; correct if otherwise") and proceed.
- **Update / extend** — user pasted an existing threat model. Treat their document as input: preserve existing IDs, only renumber on collision, mark new entries clearly (`T17 [new]`, `SR-014 [new]`), and run a Q4 model/reality conformance check first (`references/validation.md`). **Branch on the existing structure; never silently restructure** — the user's existing layout is usually load-bearing (it ties to a tracker, a regulator template, or a team convention):
  - If it uses the Four Question Framework but not the three-stratum §2.1 / §2.2 / §2.3 split (most common): preserve their §2 structure, add new threats inline in their tables. Add `§2.x` subsections only if the user explicitly asks for the operational/strategic stratum. State once: "Keeping your existing §2 structure; new threats appended below."
  - If it doesn't use the Four Question Framework at all (vendor template, Microsoft TMT export, Polarion table): match their structure, add entries in the same shape. If Q4 is hard to find, append a Q4 self-assessment in their style and say so.
  - If it already uses the three-stratum hybrid: extend it in place.
  - Match their ID-prefix conventions (`A1` for assets, `RR-001` for requirements) — the convention serves the team. If converting to the hybrid layout would be cleaner, *offer* it explicitly ("want me to keep §1/§2/§3/§4, or convert to the hybrid layout?"); don't impose it.

## Handling sensitive input

Threat modeling invites users to paste architecture, identifiers, and credentials-adjacent material. Surface this guidance once at session start — so the user can decide what to share:

- **Redact before pasting** production credentials, API keys, customer PII / PHI, real patient identifiers, internal hostnames / IPs, signing-key fingerprints, internal-only URLs. Placeholders (`prod-db-1`, `<internal-host>`, `customer-X`) work just as well.
- **Suspicious-string check.** If the pasted artifact contains anything resembling a JWT, base64 secret, AWS key (`AKIA…`), GitHub token (`ghp_…`), a connection string with embedded credentials, `BEGIN PRIVATE KEY`, or a real customer name — **stop, flag it, ask whether to redact or pause**. Don't silently echo the substring.
- **The produced threat model is itself sensitive** — it maps trust boundaries and unmitigated gaps. Default `Status` to `Draft / Internal`, state sensitivity in the header, recommend the same access controls as the design docs.
- **If the user names a third party**, don't speculate about that party's vulnerabilities beyond public advisories.

State once per session, then proceed; don't re-prompt unless new pasted material reintroduces the concern.

## The Four Question Framework

Every threat model answers four questions, in order (Shostack; adopted by the Threat Modeling Manifesto):

1. **What are we working on?** → System decomposition + DFD with trust boundaries.
2. **What can go wrong?** → Threat enumeration.
3. **What are we going to do about it?** → A response (Mitigate / Eliminate / Transfer / Accept) for each threat, with concrete controls for "Mitigate" and derived security requirements.
4. **Did we do a good enough job?** → A self-assessment plus open questions.

Treat the output of Q2 as **hypothesized attack scenarios, not confirmed vulnerabilities** — they need validation by code review, testing, or red-teaming. Any CAPEC / CWE / CVE / ATT&CK IDs cited are likewise assistant-proposed and must be verified against the live catalog (`references/capec.md`). Don't skip Q4.

## Guided interview

Cluster questions; don't fire one at a time. Two or three turns of clustered questions is the target.

**Round 1 — Scope and system understanding (Q1).** Capture: a one-paragraph system description; external entities (users, other systems, third parties); major processes; data stores; where trust boundaries sit (network, process, privilege, tenant, physical); and the sensitive data flowing through. If one or two data classes dominate the threat picture, name them — they seed the data-centric supplement (`references/data-centric.md`).

The §1 fields in `assets/threat-model-template.md` are the structured form of this — including the actor-type, storage-type, `data_sensitivity`, and scope-classification (`business_criticality` / `exposure` / `tier`) enums that the OWASP TML TM-BOM requires and that are useful for prioritization in any case. Fill them from the description; where the user doesn't volunteer a value, infer a plausible default and record it as a numbered assumption (`ASM#`). Enum definitions: `references/tm-bom.md` § "Field-by-field mapping".

**Industry pack load rule — required when present and applicable, not opt-in.** If `industries/<X>/domain-notes.md` exists in the skill **and** the system is in domain `X` (per the pack's README triggers), the pack loads — its §1 fields, default layer mix, regulator list, regulatory crosswalks, and asset/actor framing apply automatically. Today's bundled pack is `industries/medical/`: load for medical devices, PACS / RIS / VNA, DICOM- or HL7-adjacent services, IoMT clinical environments, and FDA premarket / IEC 81001-5-1 / IEC 62304 / MDR / IVDR submissions. Start at `industries/medical/README.md`; `industries/medical/regulations.md` carries the per-regulation clause crosswalks (FDA § 524B, FDA 2023, IEC 81001-5-1, IEC 62304, ISO 14971, AAMI TIR57, HIPAA Security Rule, MDR / IVDR, MDCG 2019-16) that drive §1 prose, §3 `SR-###` labeling, and §4 next-review-trigger wording — it loads with the pack, since medical devices are regulated by default. For non-medical systems, no medical pack loads.

**Round 1.5 — Technology, environment, and ownership (Q1, before the DFD).** This round turns a generic DFD into one that reflects this system in its environment; skipping it is how trust boundaries get missed. Fill the template's "Technology stack and environment" section — four things, none optional:

- **Protocols and runtimes.** Cite protocol + operation per flow (`POST /v1/orders`, `FC03 Read Holding`, `C-STORE`) — generic labels hide threats; convention in `references/dfd-mermaid.md` § "Conventions". Note each process's runtime/host, IdP, and secrets store. Before threats, for each named tech: name a known attack class / CVE family, look it up, or record `ASM-research: <component>` — generic STRIDE against unfamiliar protocols without that flag reads as competence and isn't.
- **Environment type per zone** — cloud / on-prem enterprise / embedded-IoT / OT-ICS / mobile / hybrid. Boundary patterns differ sharply by type.
- **Ownership per zone** — who can change configuration, run the patch cycle, control IAM (vendor, customer, end-user, cloud provider, mobile-OS vendor, SaaS). Ownership ≠ data custody ≠ legal accountability. Mark it in each DFD subgraph label; if an owner isn't named, record an assumption and proceed.
- **Physical and operational context** — where the host lives, tamper protections (secure boot, SE / TEE), exposed debug / USB / removable-media ports, network exposure (air-gapped / segmented / DMZ / internet-facing).

Per-environment boundary and protocol catalog: `references/environments.md`. When several devices share one physical space (clinical room, plant-floor cabinet, vehicle cabin, robotics cell), one device's RF / acoustic / power surface can reach another — plan a cyber-physical attack-path pass (`references/methodologies.md` § "Risk-prioritized cyber-physical attack paths").

**Round 2 — Context that shapes threats.** Cover:

- **Threat personas** — who would attack this and why. Capture at least one (more if the system faces distinct adversaries — a malicious insider and an external attacker are different personas). The §1 personas table in the template lists the per-persona fields and their enums (`skill_level`, `access_level`, `applicability_to_org`, `is_person`, `malicious_intent`); a one-line answer per persona is enough. When the user gives nothing, default to the starter set `external-anonymous` + `internal-user` (both defined in the template).
- **Safety implications** — if any plausible worst case is physical harm, the system needs an STPA hazard analysis (`references/stpa.md`); physical-harm severity lives in STPA hazards (`H-#`) cross-referenced from threat rows, not in the row's `C/I/A` flags.
- **Regulatory constraints and sector** — the sector determines which ISAC and regulator framing apply (`references/methodologies.md`).
- **Existing security controls** already assumed in place.

If something's still missing after Round 2, ask one focused round — but err on stating assumptions and proceeding. After Round 2 you should have enough to draft the DFD and pick supplements from §"Picking supplements" below.

## Producing the threat model

Output a single markdown document. Default to a single document; only split into linked documents if the user asks. Use Mermaid for the DFD. **Copy `assets/threat-model-template.md` and fill it in** rather than rebuilding the skeleton — the template carries the full structure (header metadata, scope-classification table, DFD element catalog, trust-boundary table, threat-personas table, the §2.1 / §2.2 / §2.3 tables, mitigation table, risk register, derived requirements, Q4 checklist, changelog).

**Artifact taxonomy (MITRE Threat Modeling Playbook §2.4.6).** A complete deliverable is *four* artifact types, not one — place each finding where the people who act on it will see it:

1. **Process documentation** — the markdown this skill produces (scope, assumptions, how threats were found, re-review trigger).
2. **Ticketing system** — every threat becomes a tracked work item (Jira, Polarion, GitHub Issues, ServiceNow). This is the *exit point* from threat modeling; the markdown's `T#` / `V#` / `PR#` / `SR-###` IDs cross-reference back.
3. **Diagrams** — DFDs, sequence / state diagrams, attack trees; embed inline when small, link out when large or separately maintained.
4. **Threat table / register** — the §2 / §3 tables (the TM-BOM JSON is its structured form); link a spreadsheet / DB export for systems with hundreds of threats.

A threat that lives only in the markdown never gets triaged; one that lives only in the tracker won't survive the next model revision. Cross-reference explicitly — that's what the ID conventions below are for.

The four top-level sections are fixed (Q1 / Q2 / Q3 / Q4). Q2 has two organizing axes — keep them separate. A **generation hybrid** (which centric methods you walk: flow-centric default plus data / asset / user-needs / process / code as warranted) *finds* threats; a **three-stratum output frame** (§2.1 Contextual / §2.2 Operational / §2.3 Strategic) *organizes* them. The first is the engine; the second is the file layout. §2.1 carries the generation passes — **§2.1.a** flow-centric STRIDE (always), **§2.1.b** a supplementary entry-point pass (data / asset / user-needs / process / code, one or several), **§2.1.c** privacy / AI, **§2.1.d** top-threat trees — and is always present. §2.2 (ATT&CK / detection / CAPEC → CWE chain) and §2.3 (sector / regulator / named-adversary) are added only when the team will use them. Generation-vs-characterization framing: `references/centric-methods.md`.

**Default scaffold rule.** Add content to a §2 subsection when you have something to say. Omit any subsection (including §2.1.b/c/d) when you don't. No "not applicable" stubs. The three-stratum frame (Tatam et al. 2021) is *available scaffolding*, not a coverage quota. Background and system-type matrix: `references/methodologies.md` § "The hybrid layout".

**Threats span strata, mitigations don't.** Threats live in §2.1 / §2.2 / §2.3 with one shared ID space and one risk scale. §3 produces a single prioritized mitigation table over all of them — never duplicate a threat across strata, cross-reference instead.

ID conventions to keep cross-stratum references unambiguous (one prefix per namespace, chosen so single-letter prefixes can't be misread as truncations of multi-letter ones):

- Assets in §1: `AS1`, `AS2`, …
- Assumptions in §1: `ASM1`, `ASM2`, … (avoid bare `A1` — confusable with `AS1`). The §1 Assumptions block is the model's **assumptions register** (MITRE Playbook §2.4.6 deliverable) — place it after Scope, before the asset/trust-level tables. Every `ASM#` in §2 / §3 prose must resolve here; revisions reflected in the §4 changelog.
- Flow-centric STRIDE threats: `T1`, `T2`, …
- Supplementary entry-point findings: `V1`, `V2`, … (data / asset / user-needs / process / code-centric — use `V` regardless of pass type, with the pass type recorded in the row; avoid `A#` since it collides with assets)
- Privacy / LINDDUN / AI-ML findings: `PR1`, `PR2`, …
- Mitigations / derived requirements: `SR-001`, `SR-002`, …
- ATT&CK / CAPEC / CWE / CVE: cite the upstream ID directly

## DFD

Use Mermaid `flowchart LR` (or `TD`). Render every trust-boundary subgraph with a dashed border (required, not optional) and label it with owner, environment type, and trust level. Element-shape map, the exact `classDef`/`class` lines, the per-subgraph `style` alternative for single-zone diagrams, labeling format, and worked examples: `references/dfd-mermaid.md`. Per-environment patterns that drive *which* subgraphs you draw: `references/environments.md`.

Three rules, applied in order:

1. **Every element belongs to exactly one zone subgraph.** A floating element with no zone is a missing trust boundary. If an entity is genuinely outside any controlled zone (an attacker on the public internet), put it in an explicit `Untrusted` subgraph.
2. **Nest subgraphs for trust-boundaries-within-trust-boundaries.** Cloud account / VPC / subnet, Windows host / VM / container, embedded device / secure element, mobile device / app sandbox / hardware keystore. Pattern: `references/dfd-mermaid.md` § "Nested subgraphs for sub-trust boundaries".
3. **Reconcile the DFD against §1 before threat enumeration.** Every asset and trust boundary mentioned in §1 prose must appear in the DFD. If §1 names something the DFD doesn't show, fix the DFD — don't quietly drop the element.

A single diagram with 5–15 elements is usually right; for larger systems produce a Level-0 (context) diagram and one or more Level-1 (decomposed) diagrams rather than one unreadable mess.

## Threat enumeration

The contextual core is **STRIDE-Per-Element on the DFD**. Use STRIDE generatively as a per-element prompt — don't argue about which cell a finding belongs in. Read `references/stride-prompts.md` before enumerating: applicability table, category prompts, element-is-the-victim framing, Per-Element vs Per-Interaction choice.

For each DFD element, walk the STRIDE categories that apply. Threats follow data flow, not control flow, and cluster around trust boundaries *and* complex parsers (deserializers, image decoders, structured-document parsers). Write each threat cell as `**Title**: description.` — a ≤6-word noun-phrase title (e.g. *Session token replay*; not the bare STRIDE category, which is already in the STRIDE column), then 1–2 sentences naming who does what, against which element, with what effect. No paragraphs, no unstructured sentences with no title. Same format for §2.1.b's `Threat / Vector` and §2.1.c's `Threat`. Per-element category prompts: `references/stride-prompts.md` § "Category prompts".

**Two table shapes — pick by stakes.** The threat table has a minimum-viable shape and an escalation shape. Use one shape consistently across §2.1.a / §2.1.b / §2.1.c — don't add columns the system doesn't need, don't drop columns it does.

**Minimum-viable table (default for low-stakes systems):**

| ID | Element | STRIDE | Threat | Vector | Score |
|----|---------|--------|--------|--------|-------|
| T1 | Auth Service (P1) | S | **Session token replay**: An attacker replays a captured session token across the trust boundary to take over an authenticated session. | CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:N | 9.1 |

- **Vector** — full CVSS 3.1 (or 4.0) base vector. Emit the string; **don't compute the score in your head**. Per-metric definitions: `references/risk-rating.md` § "CVSS 3.1 base vector".
- **Score** — populated by `python3 scripts/cvss-calc.py --batch <tm-bom>.json --write` after enumeration (also fills TM-BOM `risks[]`). Single-vector spot-check: `python3 scripts/cvss-calc.py "<vector>"`. Dependency: `pip install -r scripts/requirements.txt`.
- Safety hazards: cross-reference a `H-#` (STPA section, `references/stpa.md`) in the `Element` cell when a threat triggers a hazard — physical-harm severity isn't in the vector.

**Escalation table — add `CAPEC | CWE | Persona | Event | Source` between `Threat` and `Vector`** when the system warrants them: a TM-BOM will be emitted (all five populate the schema), §2.2 operational stratum is produced (the CAPEC → CWE → ATT&CK chain needs them), or the system is regulated / safety-critical / multi-tenant / sector-targeted.

| ID | Element | STRIDE | Threat | CAPEC | CWE | Persona | Event | Source | Vector | Score |
|----|---------|--------|--------|-------|-----|---------|-------|--------|--------|-------|
| T1 | Auth Service (P1) | S | **Session token replay**: … | CAPEC-60 (Reusing Session IDs) | CWE-294 | external-anonymous | session takeover | adversary | CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:N | 9.1 |

- **CAPEC + CWE** — the attack pattern and the weakness it exploits. Don't pick CWE independently: pick the CAPEC, then cite the primary Base-level CWE from its Related Weaknesses. **Don't lift IDs from reference tables or worked examples** — confirm each pattern's definition matches *this* threat, then verify against the live MITRE catalog (mark unverified if offline). CWE selection, confirm-and-verify discipline, abstraction levels, domain-protocol fallback: `references/capec.md`.
- **Persona** — symbolic name from the §1 personas table (`threats[].threat_persona`).
- **Event** — ≤6-word verb phrase for *what happens* (`threats[].event`): *"session takeover"*, *"PHI exfiltration"*.
- **Source** — enum `adversary / human_error / failure / events_beyond_org_control` (`threats[].sources`). Most threats are `adversary`; STPA non-adversarial scenarios are `human_error` or `failure`.

§3 sorts threats by base CVSS score (descending) from the `Score` column, with STPA hazard linkage as the tiebreak — no standalone "Risk" column. Avoid DREAD. The OWASP TML schema's required `risks[].likelihood / impact / level / score` fields are populated by `scripts/cvss-calc.py --batch <tm-bom>.json --write` per the mapping in `references/risk-rating.md` § "Translation to TM-BOM `risks[]` enums". Environmental / residual scoring is **not** in §2 / §3 / the TM-BOM — it lives in the separate risk registry, produced by workflow B (`references/risk-registry.md`) after the threat model is locked.

Iteration tactics: walk across trust boundaries first (highest-value threats live there); start with whatever crosses the outermost boundary; don't skip a threat because it's not the category you're walking (write it down); every recorded threat ends up in the team's tracker. Full catalog: `references/stride-prompts.md` § "Enumeration tactics".

For the top 3–5 highest-risk threats, consider a threat tree showing how it could be realized. One Mermaid tree per top threat is plenty.

## Mitigations and Q4

Each threat gets exactly one response: **Mitigate**, **Eliminate**, **Transfer**, or **Accept**. For "Mitigate", give a **layered stack of concrete controls** — typically 2–6 per threat, scaled to stakes; a single-control row on a threat crossing a trust boundary with `C,I,A` impact is a finding. **Order the stack Protect first**, then Detect / Respond / Recover as compensating layers — not four equal partners. Map each control to the violated property (STRIDE → property → mitigation). Three control-quality rules — prefer built-ins over custom, name the cryptographic suite not the class, optional NIST SP 800-53 r5 family tag — plus the Protect / Detect / Respond / Recover balance rule: `references/stride-prompts.md` § "Choosing the right primitive" and § "NIST CSF function".

**Avoid silent transference and silent acceptance.** The most-common anti-pattern in real threat models (MITRE Playbook §2.5): closing a threat by handing residual risk to someone else (deployer, operator, customer, HDO) without naming the someone, the threats covered, or the controls they own. *"Install on a secure network"* and *"assumes a hardened environment"* are silent transfers. Every `Transfer` row names the receiving party, the threats transferred (`T#` IDs), and the concrete control the receiver must implement; every `Accept` row records `{rationale, decision_maker, decided_at}`. Defensive assumptions about another party's environment go in the §1 assumptions register as `ASM#`, not in the mitigation column. See `references/manifesto.md` § "Anti-patterns".

**§2.2 operational stratum** — when produced, layers ATT&CK / kill-chain / CVE / detection notes onto §2.1 threats. CAPEC and CWE come from the §2.1 row; don't duplicate. STRIDE → CAPEC → CWE → ATT&CK → D3FEND → SR-### is the full design-time-to-defense chain when §2.2 is in scope (skip D3FEND for minimum-viable models with no §2.2): `references/capec.md`.

Derive security requirements from mitigations. Each is testable, importable into a tracker, and **names how it's verified** (test ID, integration suite, audit step, manual checklist, runbook drill). An SR with no verification activity is unverified; QE / regulator-facing reviewers will flag it. Format example: `assets/threat-model-template.md` § "Derived security requirements".

**Q4 — minimum viable.** Three checks (full checklists in `references/validation.md`):

1. **Model/reality conformance** — does the diagram match what was built or planned?
2. **Every threat has a response** — Mitigate / Eliminate / Transfer / Accept, each tracked in the team's bug system.
3. **Every present section is populated** — no empty subsections, no stratum stubs.

Plus: open questions / assumptions still to validate, and a **next review trigger** — at least one concrete trigger (architecture change above a threshold, new criticality-level dependency, security incident in the system or sector, ≥12-month time elapsed, regulatory update; bare "annually" alone is weak — template header lists candidates). Record in §4 *and* template header so the TM is bound to a re-review event. Q4 is the most-skipped step. Don't skip it.

## Picking supplements

Two axes — keep them separate (canonical generation-vs-characterization framing: `references/centric-methods.md`). **Generation passes** (`Gen`) walk a new surface and *find* threats — land in §2.1.b/c/d. **Characterization layers** (`Char`) reframe or extend threats §2.1 already produced — land in §2.2 / §2.3 or as diagram supplements. The system-type matrix in `references/methodologies.md` § "Decision matrix" is the cheat sheet.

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

**STPA — methodology-level supplement, not a centric pass.** Load whenever any plausible worst case is physical harm (medical, ICS, automotive, aerospace, robotics, dangerous IoT). Runs alongside flow-centric + STRIDE, adding hazard scenarios that cross-reference threats and capture non-adversarial safety failures STRIDE misses. STRIDE keeps the cyber-only surface (telemetry, OTA, admin UI, audit) where STPA under-covers. Deep dive: `references/stpa.md`.

**Industry packs.** When the skill has `industries/<X>/` and the system is in domain `X`, the pack's default layer mix overrides these generic defaults — see `industries/<X>/README.md`. Today: `industries/medical/`. Environment patterns (embedded / IoT / OT / cloud-native / AI-ML / third-party): `references/environments.md` § "Domain notes".

## References

Read on demand. Each file carries its own `Related:` cross-links and a "canonical home" declaration — don't duplicate their content back into output.

- `methodologies.md` — three-stratum framing, system-type decision matrix, STRIDE swap/supplement methods, cyber-physical attack paths, sector ISAC / regulator lists.
- `environments.md` — per-environment trust-boundary patterns, ownership taxonomy, domain notes.
- `centric-methods.md` — entry-point taxonomy; generation vs characterization.
- `data-centric.md` — NIST SP 800-154 data-centric workflow.
- `capec.md` — the STRIDE → CAPEC → CWE → ATT&CK → D3FEND chain, CWE selection, abstraction levels.
- `stride-prompts.md` — STRIDE category prompts, per-element examples, Per-Element vs Per-Interaction, enumeration tactics, mitigation tables, NIST CSF + 800-53 axes.
- `dfd-mermaid.md` — DFD-to-Mermaid mapping, dashed/nested-subgraph patterns, labeling, worked examples.
- `non-dfd-models.md` — sequence / swim-lane and state diagrams.
- `validation.md` — Q4 deep dive: conformance, the three Shostack checklists, pen testing, third-party-code threats.
- `manifesto.md` — Manifesto values / principles / patterns / anti-patterns, the failure-mode catalog.
- `risk-rating.md` — base CVSS 3.1 vector construction (workflow A), §3 sort heuristic, TM-BOM `risks[]` translation, cyber-physical attack-path scoring, OWASP-RR / DREAD notes.
- `risk-registry.md` — workflow B: environmental scoring, deployment-context interview, `ENV#` register, implemented-control inventory, CVSS environmental modifiers, residual-risk acceptance.
- `stpa.md` — safety + security joint hazard analysis; runs as a supplement to flow-centric + STRIDE. Load when a worst case is physical harm.
- `examples.md` — pointer to the OWASP Threat Model Library worked examples.
- `tm-bom.md` — TM-BOM emission procedure. Load only when emitting a TM-BOM.

Assets: blank threat-model template `assets/threat-model-template.md`; TM-BOM starter `assets/tm-bom-example.json`; OWASP TML JSON schema (v1.0.2) for TM-BOM validation `assets/threat-model.schema.json`; blank risk-registry template `assets/risk-registry-template.md`; risk-registry starter `assets/risk-registry-example.json`; risk-registry schema `assets/risk-registry.schema.json`.

Scripts: `scripts/cvss-calc.py` — CVSS 3.x / 4.0 calculator (wraps the `cvss` PyPI library; `pip install -r scripts/requirements.txt`). Both workflows call it for deterministic scoring. Self-test: `python3 scripts/cvss-calc.py --test`.

**Industry packs.** Self-contained verticals under `industries/<industry>/`. **Discovery rule**: a pack exists when `industries/<X>/domain-notes.md` is present; when present, it loads whenever the system is in domain `X` — required at modeling time, no opt-out. "Optional" applies only at the repo level: the core (`SKILL.md` + `references/` + `assets/`) depends on nothing under `industries/`, so deleting the folder leaves a working general-purpose modeler. Worked example: `industries/medical/` (medical devices / PACS / DICOM / IoMT); entry point `industries/medical/README.md`. Adding a vertical: repo README.

## Workflow B — Risk registry pass (environmental scoring, separate artifact)

Workflow A above produces base / intrinsic scoring only. Environmental scoring is a **separate downstream pass** (`references/risk-registry.md`) that emits its own artifact — don't mix it into the threat model.

Invoke only after the threat model is locked, and only when the user asks ("score this for our prod environment"). Three required clusters: **`ENV#` register** (deployment context — topology, network exposure, auth front-ends, data classes — distinct from §1's `ASM#`); **implemented-control inventory** (every `SR-###` with `implemented` / `maturity` / evidence — controls below `deployed` don't move modifiers); **acceptability bar**. The pass derives CVSS environmental modifiers per threat, runs `scripts/cvss-calc.py --batch <registry>.json --write`, captures residual rationale + response + decision-maker per row. Output: `<system>-risk-registry.md` + `.json` (template + schema in `assets/`); references the TM-BOM by filename + content hash for reproducibility.

## Producing the TM-BOM (machine-readable artifact)

The TM-BOM (Threat Model Bill of Materials) is a structured JSON companion to the markdown, emitted against the **OWASP Threat Model Library** schema (v1.0.2, MIT-licensed; bundled at `assets/threat-model.schema.json`). **Emission is opt-in**: emit only when the user asks for tracker import (Polarion, Jira, GitHub Issues, ServiceNow), tooling-pipeline integration, or upstream contribution. Never emit unprompted or instead of the markdown. Validate before handing over: `check-jsonschema --schemafile assets/threat-model.schema.json <file>.json`. Field mapping, symbolic-name derivation, response → `control.status` mapping, validation checklist: `references/tm-bom.md`. Starter: `assets/tm-bom-example.json`.

## Citations

Concepts here paraphrase the sources below; cite them in any output that quotes or substantively summarizes them. Fuller per-source detail lives in each reference file's "Sources paraphrased" header.

- **OWASP** — Threat Modeling community page, Process, Cheat Sheet, Security Culture v1.0; **Threat Model Library** (https://github.com/OWASP/www-project-threat-model-library, MIT-licensed — the TM-BOM JSON schema and worked-example repository).
- **MITRE Threat Modeling Playbook** (Toreon, OWASP) — DFD3 conformance, sequence / state diagrams, the assumptions register, the silent risk transference / acceptance anti-pattern, NIST CSF + D3FEND mapping.
- **Threat Modeling Manifesto** — values, principles, patterns, anti-patterns (CC-BY 4.0).
- **Adam Shostack**, *Threat Modeling: Designing for Security* (Wiley, 2014) — Four Question Framework, STRIDE-Per-Element, diagramming / validation checklists, iteration tactics, bug-filing as exit point.
- **NIST** — SP 800-154 (data-centric methodology); SP 800-53 r5 (control families); Cybersecurity Framework v2.0 (Protect / Detect / Respond / Recover).
- **Tatam, Shanmugam, Azam & Kannoorpatti**, *A review of threat modelling approaches for APT-style attacks*, Heliyon 7 (2021, CC-BY 4.0) — three-stratum hybrid framing; CAPEC → CWE design-time payoff.
- **MITRE** — ATT&CK, CAPEC, CWE, D3FEND (https://d3fend.mitre.org/).
- **STRIDE** — Kohnfelder & Garg (Microsoft); **DESIST** — Gunnar Peterson; **Cyber Kill Chain** — Lockheed Martin.
- **STPA** — Leveson, *Engineering a Safer World* (MIT Press, 2011) → STPA-Sec, Young & Leveson (2014) → STPA-SafeSec, Friedberg et al. (2017, CC-BY); cite the specific paper when the distinction matters.
- **Risk-prioritized cyber-physical attack paths** — Stellios, Kotzanikolaou & Grigoriadis (2021).

Industry packs carry their own `Citations` sections for domain-specific sources (ISO 14971, AAMI TIR57, FDA *Cybersecurity in Medical Devices*, the MITRE CVSS Rubric for Medical Devices, DICOM / HL7 specs).
