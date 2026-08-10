# Threat Model: <System Name>

**Version**: 0.1
**Date**: <YYYY-MM-DD>
**Author(s)**:
**Reviewer(s)**:
**Status**: Draft / Internal / Reviewed / Approved

**Configuration baseline** — bind this TM to a specific system release so verification activities and findings are anchored:
- **System release / tag**: <e.g. v1.4.2, sprint-23, firmware-2026-05>
- **Commit / build SHA**: <git SHA, container image digest, or firmware build ID>
- **SBOM reference**: <SBOM file path / URL / hash if one exists>

**Model evidence graph** — delete this block if no graph was built; otherwise state why it exists (see SKILL.md § "Model evidence graph"):
- **Graph file**: `out/<system>-model-graph.json`
- **Graph SHA-256**: <hash once the model is locked>
- **Last stage check**: <q1 / q2 / q3 / q4 — date, exit code, gaps carried into §4>

**Next review trigger** — pick at least one concrete trigger (a vague "annually" alone is weak; see SKILL.md § "Mitigations and Q4"):
- [ ] Architecture / design change above threshold (new external integration, new data class, new trust boundary, change of identity provider): <describe>
- [ ] New dependency above criticality threshold (new SDK, vendor, SaaS): <describe>
- [ ] Security incident in this system or sector (CVE in load-bearing dependency; sector ISAC advisory matching this system's profile)
- [ ] Time-elapsed: <12 months for low-stakes; quarterly for safety-critical / regulated>
- [ ] Regulatory update affecting framing (new FDA guidance, IEC revision, GDPR opinion): <describe>

> Section 2 below sketches three strata as a default layout (Contextual, Operational, Strategic). **Delete subsections you don't need — no stubs required.** The three-stratum layout is convenience scaffolding, not a coverage requirement. The system-type matrix in `references/methodologies.md` § "Decision matrix" suggests which contextual supplements and which strategic references typically fit each system type.

---

## 1. What are we working on?

### System description

<1–2 paragraphs. What does it do, who uses it, where does it run.>

### Scope

**In scope**:
-

**Out of scope**:
-

### Assumptions

> **This is the Assumptions register** — equivalent to the MITRE Threat Modeling Playbook §2.4.6 deliverable. Every assumption referenced anywhere in §2 / §3 prose must resolve to a numbered `ASM#` here. Versioned across iterations via the §4 changelog (a removed or revised assumption is a model change, not an edit; with a graph, `valid_to` + `SUPERSEDES`). Use the `ASM` prefix to keep these distinct from `AS#` asset IDs (`A1` looks too much like `AS1` on first read and breaks grep). Phrase each one falsifiably — "the load balancer terminates TLS before traffic reaches the app server" is testable; "the network is secure" is not. Placed before the asset and trust-level tables so a reviewer scanning §1 sees the register first. The **Falsifier** column is what makes an assumption resolvable rather than decorative, and the open rows here feed §4's ranked closing block. Drop the **Evidence** column when no model evidence graph was built.

| ID | Falsifiable statement | Confidence | Status | Evidence | Falsifier |
|---|---|---|---|---|---|
| ASM1 | | low / medium / high / confirmed | proposed / validated / refuted / superseded | OBS# / EP# | <the cheap check that would disprove it> |
| ASM2 | | | | | |
| ASM3 | | | | | |

### Scope classification (required for the OWASP TML TM-BOM; useful for prioritization either way)

> See `SKILL.md` § "Round 1 — Scope and system understanding". Pick one value per field; these populate the schema's required `scope` enums.

- **Business criticality** (`minimal / low / moderate / high / maximal`):
- **Data sensitivity** (multi-select from `pii / phi / fin / ip / cred / biz / gov / pci / op`):
- **Exposure** (`internal / external`):
- **Tier** (`mission_critical / business_critical / important / non_critical`):

### Assets

> Use `AS` prefix for assets to keep them distinct from supplementary-pass findings (`V`-prefixed) in §2.1.

| ID | Asset | Description | Why it matters |
|----|-------|-------------|----------------|
| AS1 |      |             |                |

### Trust levels

| ID | Trust level | Description |
|----|-------------|-------------|
| TL1 | Anonymous external | |
| TL2 | Authenticated user | |
| TL3 | Privileged user / admin | |
| TL4 | Service / machine identity | |

### Technology stack and environment

> Fill this in before drawing the DFD. See `references/environments.md` for the per-environment trust-boundary patterns this drives, and SKILL.md § "Round 1.5" for what to capture. If any field is unclear, record an assumption above and proceed.

- **Protocols on each flow**: <cite the actual protocol per flow — generic labels like "data" hide threats>
- **Runtimes / hosts per process**: <e.g. service on AWS Fargate / Node 20; embedded firmware on Cortex-M33 / FreeRTOS>
- **Identity / secrets**: <e.g. Okta SSO + AWS IAM; AD-integrated; device certificate from internal CA>
- **Environment types in scope** (from `environments.md` taxonomy): <cloud / on-prem enterprise / embedded / OT/ICS / mobile / hybrid>
- **Ownership per zone**: <who owns each environment in the DFD; e.g. "Vendor owns the cloud account; Customer IT owns the on-prem network">
- **Physical / operational context**: <where the device/host lives; tamper protections; exposed ports; network exposure>

### Data Flow Diagram

> Subgraph label convention: `subgraph ID["<owner> | <env-type> | <trust>"]` — see `references/dfd-mermaid.md` § "Subgraph labeling convention". The per-environment boundary patterns in `references/environments.md` should drive *which* subgraphs you draw. With a model evidence graph, generate this block with `python3 scripts/model-graph.py mermaid out/<system>-model-graph.json` rather than authoring it twice.

```mermaid
flowchart LR
    subgraph ZoneA["<owner> | <env-type> | <trust>"]
        P1(Process 1)
        DS1[(Data Store 1)]
    end

    subgraph ZoneB["<owner> | <env-type> | <trust>"]
        EE1[External Entity 1]
    end

    EE1 -- "<protocol + auth>" --> P1
    P1 -- "<protocol + auth>" --> DS1

    classDef tb fill:none,stroke:#888,stroke-dasharray: 5 5
    class ZoneA,ZoneB tb
```

> The `classDef tb` + `class ... tb` lines above render every trust-boundary subgraph with a dashed border — required for every DFD this skill produces. Don't delete them. See `references/dfd-mermaid.md` § "Rendering trust boundaries as dashed subgraphs".

### DFD element catalog (required for the TM-BOM; useful as a reading aid either way)

> One row per DFD element. The "Symbolic name" column is the lowercase-hyphenated id used in the TM-BOM (e.g. DFD `P1` → `p-1`; subgraph `Hospital` → `hospital`). See `SKILL.md` § "Symbolic-name derivation".

**Actors (external entities)** — populates TM-BOM `actors[]`:

| Symbolic name | Title | Type | Trust zone | Description |
|---|---|---|---|---|
| user-1 | End-user | user | untrusted-internet | |

> `type` enum: `system / user / power_user / administrator / engineer / third_party`.

**Components (processes)** — populates TM-BOM `components[]`:

| Symbolic name | Title | Trust zone | Description |
|---|---|---|---|
| p-1 | <process name> | <zone symbolic name> | |

**Data stores** — populates TM-BOM `data_stores[]`:

| Symbolic name | Title | Type | Trust zone | Vendor | Product | Description |
|---|---|---|---|---|---|---|
| ds-1 | <store name> | sql | <zone symbolic name> | | | |

> `type` enum: `sql / key_value / document / object / graph / time_series`. Pick the closest fit; if it's a queue or stream, use `time_series` or `key_value` depending on access pattern, and note the actual technology in `product`.

**Data flows** — populates TM-BOM `data_flows[]`:

| Symbolic name | Title | Source (type, object) | Destination (type, object) | Has sensitive data | Encrypted | Description |
|---|---|---|---|---|---|---|
| flow-1 | <flow label> | (actor, user-1) | (component, p-1) | true | true | <protocol + auth from the Mermaid label> |

> `Has sensitive data` is `true` if the flow carries data classified under `pii / phi / fin / cred / pci`. `Encrypted` is `true` if the flow uses TLS / mTLS / signed transport — `false` for cleartext (and a finding).

### Trust boundaries

| Boundary | Owner (left) | Owner (right) | What crosses | Mediating control | Access control | Authentication |
|---|---|---|---|---|---|---|
| ZoneA ↔ ZoneB | | | | | <none / acl / rbac / mac / dac / abac> | <none / password / otp / challenge_response / public_key / token / biometrics / sso / social> |

### Threat personas (required for the TM-BOM; a brief one-liner per persona is enough)

> See `SKILL.md` § "Round 2 — Context that shapes threats". At least one persona must be defined so threats can reference them. Common starter set: `external-anonymous`, `internal-user`. Add more if the system faces distinct adversaries.

| symbolic_name | Title | is_person | skill_level | access_level | malicious_intent | applicability_to_org | One-line description |
|---|---|---|---|---|---|---|---|
| external-anonymous | External attacker | true | script_kid | anonymous | true | moderate | Untargeted commodity attacker on the public internet |
| internal-user | Authenticated user | true | insider | user | false | moderate | Legitimate user; threat surface is mistakes and curiosity, not malice |

### Data of interest (only if §2.1 includes a data-centric pass)

> Delete this subsection if no data-centric pass is run. Workflow: `references/data-centric.md`.

- **Data class**: <e.g. signing key; refresh token; payment card>
- **Custodian**:
- **Security objectives in scope**: C / I / A — justify each drop
- **Authorized locations** (storage / transmission / execution / input / output): list with `L1`, `L2`, ... — reference the corresponding DFD elements where they exist; mark lifecycle-only locations explicitly

> **For STPA analyses**, copy the Losses / Hazards / Constraints / Control-layer / Component-layer scaffolding from `references/stpa.md` § "Section template (copy when in scope)" into this section.

---

## 2. What can go wrong?

> Three subsections below are the default layout. Add content where you have something to say; delete subsections you don't need.

### 2.1 Contextual stratum (system-specific)

#### 2.1.a Flow-centric STRIDE-Per-Element

> **Pick the table shape by stakes** (see `SKILL.md` § "Threat enumeration"). The six-column table below is the minimum-viable default. When a TM-BOM will be emitted, §2.2 is produced, or the system is regulated / safety-critical / multi-tenant / sector-targeted, switch to the escalation shape — insert `CAPEC | CWE | Persona | Event | Source` between `Threat` and `Vector`. Use one shape consistently across §2.1.a / §2.1.b / §2.1.c.

| ID | Element | STRIDE | Threat | Vector | Severity |
|----|---------|--------|--------|--------|----------|
| T1 |         |        |        | CVSS:3.1/AV:_/AC:_/PR:_/UI:_/S:_/C:_/I:_/A:_ | <band> *(provisional)* |
| T2 |         |        |        |        |          |

> **Threat**: `**Title**: description.` — a ≤6-word noun-phrase title, then a 1–2 sentence concrete description. E.g. `**Session token replay**: An attacker captures a session token and replays it across the trust boundary to take over an authenticated session.` See `SKILL.md` § "Threat enumeration".
> **Vector**: full CVSS 3.1 base vector string (or 4.0 if the team scores in 4.0). Per-metric definitions: `references/risk-rating.md` § "CVSS 3.1 base vector". Safety hazards cross-referenced as `H-#` in the `Element` cell — physical-harm severity lives in the STPA section (`references/stpa.md`), not in the vector.
> **Severity**: the qualitative band (`Critical` / `High` / `Medium` / `Low`) from `python3 scripts/cvss-calc.py "<vector>"` — the right-hand word it prints, marked *(provisional)* because these are unvalidated hypotheses. **Don't put a decimal score here** — design-time risk is ordinal (`references/risk-rating.md` § "Why a band at design time, not a decimal"). The decimal lives only in the TM-BOM: `python3 scripts/cvss-calc.py --batch <tm-bom>.json --write` fills `risks[].likelihood / impact / level / score` there. Do not hand-compute.
> **Escalation columns** (insert between `Threat` and `Vector` when warranted): **CAPEC + CWE** — pick the CAPEC, then cite the one primary Base-level CWE from its Related Weaknesses that the threat exploits; CAPEC abstraction level by SDLC stage (Meta / Standard / Detailed), how to pick the CWE, and the closest-pattern fallback for domain protocols in `references/capec.md`. **Persona** — symbolic_name from the Threat personas table above (e.g. `external-anonymous`). **Event** — short verb-phrase summary (e.g. *"session takeover"*). **Source** — one or more of `adversary / human_error / failure / events_beyond_org_control`.

#### 2.1.b Supplementary entry-point pass (add when warranted)

> Pick from the system-type matrix in `references/methodologies.md`. Most common: data-centric (PHI / signing keys / tokens), asset-centric (crown jewels), user-needs-centric (rich business logic), process-centric (ops-heavy), code-centric (validation, if code is available). Delete this subsection if no supplementary pass is needed.

**Pass type**: <data-centric / asset-centric / user-needs-centric / process-centric / code-centric>

| ID | Location / Asset / Need / Process | Category | Threat / Description | Vector | Severity |
|----|-----------------------------------|----------|----------------------|--------|----------|
| V1 |                                   |          |                      |        |       |
| V2 |                                   |          |                      |        |       |

> Use the same table shape as §2.1.a (escalation columns inserted between `Threat / Description` and `Vector` when warranted); `Threat / Description` uses the same `**Title**: description.` format.
> Cross-reference to flow-centric IDs where the same finding surfaced there: `V3 ↔ T7` (don't duplicate; cross-reference).

#### 2.1.c Privacy / AI-specific pass (only if applicable)

> Add LINDDUN if PII/PHI is in scope (Linking / Identifying / Non-repudiation / Detecting / Data disclosure / Unawareness / Non-compliance). Add an AI/ML threat list if ML components are present (prompt injection, model extraction, training-data poisoning, adversarial examples — see OWASP LLM Top 10 / OWASP ML Security Top 10). Delete this subsection if neither applies. Use `PR` prefix to keep these IDs distinct from DFD process labels (`P1`, `P2` …).

| ID | Element / Data | Category | Threat | Vector | Severity |
|----|----------------|----------|--------|--------|----------|
| PR1 |               |          |        |        |       |

> Use the same table shape as §2.1.a (escalation columns inserted between `Threat` and `Vector` when warranted).

#### 2.1.d Threat tree(s) for top 1–2 highest-value threats (optional)

```mermaid
flowchart TD
    G[Goal: <attacker goal>] --> A[<sub-goal>]
    G --> B[<sub-goal>]
```

### 2.2 Operational / Tactical stratum (only if produced)

> Include this stratum when the team will use it (handoff to SOC, detection coverage, IR roadmap). CAPEC and CWE are already in the §2.1 row — this table just layers ATT&CK / kill-chain / CVE / detection on top. Delete this section if the team won't use it.

| Threat ID | ATT&CK | Kill chain | CVE / CVSS | Detection / handoff notes |
|-----------|--------|------------|------------|---------------------------|
| T1 (example) | T1078 (Valid Accounts) | Exploitation | — | mTLS + cert pinning; SOC: alert on cert mismatch |
| T2 (example) | — | — | — | Proprietary-protocol attack; CAPEC abstraction noted in §2.1 row |
|           |        |            |            |                           |

### 2.3 Strategic stratum (only if it shapes decisions)

> Include when sector landscape, regulators, or named-adversary context shape the threat picture. Delete this section if it doesn't.

- **Sector ISAC / threat-intel context**: <list relevant advisories — full ISAC list in `methodologies.md` § "Decision matrix">
- **Regulatory framing**: <FDA / IEC / HIPAA / GDPR / PCI / EU AI Act / NIST AI RMF — whichever apply>
- **Named-adversary context** (only if applicable): <e.g. ransomware groups targeting the sector, state actors — cite source>
- **Business-impact framing** (PASTA-borrowed, only if executive sign-off is required): <link threats to revenue / regulatory fine exposure / reputational scenarios>

---

## 3. What are we going to do about it?

### Mitigation table — single prioritized list across present strata

> Sort top-to-bottom by severity band (descending: Critical → High → Medium → Low) from the §2 `Severity` column; tiebreak first by STPA-hazard linkage, then by amplifier / compound-pair lift (`references/risk-rating.md` § "§3 sort heuristic"). CAPEC / CWE are in the §2.1 row — `Cross-refs` here is for ATT&CK / sector advisories not already in §2.1.
> **Control cell takes a layered stack**, typically 2–6 controls per Mitigate row, ordered **Protect first** then Detect / Respond / Recover. Each control names the actual mechanism (built-in preferred over custom code), the cryptographic suite when applicable (not the class), and is tagged inline with its CSF function and — optionally — its NIST SP 800-53 r5 family. A single-control row on a high-impact threat is a finding. See `SKILL.md` § "Mitigations and Q4" and `references/stride-prompts.md` § "Choosing the right primitive".
> **Environmental / residual scoring lives in workflow B** (`references/risk-registry.md`) — *not* in this table. This table is the design-time mitigation plan; the registry is the deployment-time residual-risk record.

| Threat ID(s) | Cross-refs (ATT&CK / D3FEND / sector) | Response | Control / mitigation | Status | Priority | Owner |
|--------------|----------------------------------------|----------|----------------------|--------|----------|-------|
| T1           | ATT&CK T1078; D3-MFA                   | Mitigate | • TLS 1.3 + mTLS with X.509 from internal CA (Protect, SC-8 / SC-12)<br>• Cert-pinning at the client (Protect, SC-17)<br>• Cert-mismatch alert to SIEM (Detect, AU-6 / SI-4)<br>• Auto-revoke + force re-auth on alert (Respond, IR-4) | suggested | high | |
| T2           |                                        | Accept   | (rationale — no control row in TM-BOM) | — | — |       |

> **Status** populates the TM-BOM's `controls[].status`: `assumed / active / suggested / under_review / approved / scheduled / retired / wont_do`. Default for new mitigations: `suggested`. Already deployed → `active`.
> **Priority** populates `controls[].priority`: `none / low / medium / high / critical`. Derived from the row's `level` (which itself comes from the base CVSS score per `references/risk-rating.md` § "Translation to TM-BOM `risks[]` enums"): `level: critical` → `critical`; `very_high` / `high` → `high`; `medium` → `medium`; `low` / `very_low` → `low` / `none`.
> The skill's response (`Mitigate / Eliminate / Transfer / Accept`) is captured in the TM-BOM via the top-level `extensions["threat-modeler.tmskill/response-by-control"]`; `Accept` rows don't get a `controls[]` entry — log them in the Accept register below.

### Accept register

> Required for every threat with response = `Accept`. An unjustified Accept is indistinguishable from a missed threat (failure-mode catalog). Populates the top-level TM-BOM extension `extensions["threat-modeler.tmskill/accept-rationale-by-threat"]`.

| Threat | Rationale (why not mitigate / eliminate / transfer) | Decision-maker (name / role) | Decided | Residual risk |
|---|---|---|---|---|
| T2 | Mitigation cost exceeds expected loss; re-evaluated next review | A. Smith, Eng Director | 2026-05-10 | `medium` (per §3 derivation) — accepted |

### Risk register (TM-BOM `risks[]`; one row per threat or per cluster of cross-referenced threats)

> Populates the TM-BOM's required `risks[]` array. Values are **derived from the base CVSS vector** by `scripts/cvss-calc.py --batch <tm-bom>.json --write` — don't hand-pick them. Mapping table: `references/risk-rating.md` § "Translation to TM-BOM `risks[]` enums".
> Environmental / residual scoring is **not** in this register — it lives in the separate risk registry (workflow B, `references/risk-registry.md`). This register is the design-time, base-only view; the registry is the deployment-time, environmental view.

| symbolic_name | Threats | Likelihood | Impact | Score | Level | Impact description |
|---|---|---|---|---|---|---|
| risk-1 | t-1 | likely | major | 23 | very_high |  |

### Derived security requirements

> Write these against `references/security-requirements.md` — atomic, `shall`, stated at an observable architectural boundary. Cite the verified CWE the requirement closes when the §2.1 row has one (CAPEC → CWE lookup); that's what makes it traceable to a known weakness class rather than to a free-text threat sentence. **Every SR names both a verification method and a concrete verification activity.** An SR with no clear pass/fail evidence is unverified and must not be presented as baselined. With a graph, record `threat -MITIGATED_BY-> control -SATISFIES-> SR-### -VERIFIED_BY-> test`.

- **SR-001**: The <architectural element> shall <one observable security behavior>.
  Mitigates: T1, T3, V2. Weakness: CWE-287, CWE-290.
  Verification method: <Inspection / Demonstration / Test / Analysis>.
  Verification activity: <named procedure, suite, review, analysis, or drill — and the evidence it produces>.
- **SR-002**: When <condition>, the <architectural element> shall <one observable security behavior>.
  Mitigates: V1. Weakness: CWE-89.
  Verification method: <as above>.
  Verification activity: <as above>.

---

## 4. Did we do a good enough job?

### Self-assessment checklist

**Model evidence graph** — delete this block if no graph was built
- [ ] Header names the graph file, hash, and last stage check
- [ ] Every node and edge cites a source episode; assistant reasoning is recorded as `model_inference` + assumption, never as an observation
- [ ] §1's DFD and element catalog agree with the graph (ideally projected from it with `model-graph.py mermaid`)
- [ ] `model-graph.py analyze --stage q4` exits 0 or 3 — no errors; every gap it reports is fixed or carried below
- [ ] Top threats inspected with `trace`: each reaches evidence, a target, one response class, a test, and a tracker item
- [ ] Every open or changed assumption inspected with `impact`; dependents updated or listed below
- [ ] No active contradiction, refuted basis, or superseded fact is silently used by a current threat

**Diagram and setup**
- [ ] DFD reflects the system as actually built or specified, not an aspirational version
- [ ] Technology stack and environment section is filled in (protocols on each flow, runtimes, identity/secrets, environment types, owners, physical/operational context)
- [ ] Every subgraph carries an owner | env-type | trust label and ownership is reflected in the trust-boundary table
- [ ] Per-environment boundary patterns from `references/environments.md` checked for the in-scope environment types
- [ ] Flows are labeled with concrete protocols and authentication, not generic terms like "data"
- [ ] Assumptions are listed and falsifiable; out-of-scope items are explicit
- [ ] All assumptions referenced in §2 / §3 prose resolve to a numbered `ASM#` in §1; new or revised assumptions between revisions are reflected in the §4 changelog

**Threats and responses**
- [ ] Every applicable STRIDE category was walked at every applicable element
- [ ] Every threat cell reads as `**Title**: description.` — a ≤6-word noun-phrase title, then a 1–2 sentence concrete description
- [ ] Threats are cross-referenced across present strata, not duplicated
- [ ] Every threat row carries a full CVSS 3.1 (or 4.0) vector in the `Vector` column and a qualitative `Severity` band (`Critical / High / Medium / Low`, marked *(provisional)*) from `scripts/cvss-calc.py` — no hand-computed scores, no decimals in the markdown table (decimals belong only in the TM-BOM); if the escalation table is in use, `CAPEC` / `CWE` / `Persona` / `Event` / `Source` are populated too
- [ ] All threats share one ID space; vector metric values come from the enums in `references/risk-rating.md` § "CVSS 3.1 base vector"
- [ ] Every threat has a response (Mitigate / Eliminate / Transfer / Accept)
- [ ] Every "Mitigate" decision has a concrete, testable control
- [ ] Top risks have an owner identified
- [ ] No section that is present is empty or stubbed; subsections that don't apply are deleted, not stubbed

**Review**
- [ ] The model was **reviewed, not just received** — at least one stakeholder beyond the author argued with it (challenged an assumption, added a threat, pushed back on a mitigation), not merely read it (note who below; see `references/validation.md` § "Reviewed, not just received")
- [ ] The high-leverage callouts from "What this draft can't settle (and who can)" (below) were taken to the people who can actually answer them

> **STPA users**: add the additional Q4 checks from `references/stpa.md` § "Q4 — Validation additions" (loss → hazard → constraint coverage; UCA → system-flaw traceability; hazard-scenario tree leaf-to-root mitigation).

### Reviewers

-

### Open questions / to validate

-

### What this draft can't settle (and who can)

> **Required closing block** (see `SKILL.md` § "Mitigations and Q4"). The unknowns this session *structurally* couldn't resolve — the ones that need people who weren't in it (firmware, clinical, SRE, data-platform, the API owner) or a look at the running system. **Not** a parking lot for questions the person in the session could have answered — those get asked, not deferred. List the **3–5 entries most likely to be wrong, ranked by leverage**: by *how much the threat picture changes if the guess is wrong*, not by how uncertain it is. This is the agenda for the team conversation this model exists to provoke — not a disclaimer. Distinct from the §1 assumptions register (which lists *everything* the model leans on) and from "Open questions / to validate" above (general loose ends). Cross-reference the `ASM#` it came from where one applies.

| Rank | Inference (what I assumed + why) | If it's wrong, the threat picture changes how (cite T# / SR-###) | Who can answer | ASM# |
|---|---|---|---|---|
| 1 | <e.g. assumed the on-prem network is segmented from the clinical VLAN> | <T4, T9 drop from Critical to Low; SR-006 becomes unnecessary> | <hospital network / SRE team> | ASM3 |
| 2 | | | | |
| 3 | | | | |

### Changelog

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 0.1     |      |        | Initial draft |
