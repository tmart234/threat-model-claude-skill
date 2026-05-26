# Methodologies beyond STRIDE

> **Last verified**: 2026-05. ATT&CK (versioned), the Cyber Kill Chain, OWASP LLM Top 10, OWASP ML Security Top 10, NIST AI RMF, EU AI Act, sector ISAC scopes, and the regulatory framings cited throughout this file all drift on independent cadences. Re-confirm specific technique IDs (e.g. `T1078`), Top-10 entry numbering, regulatory edition years, and ISAC membership eligibility against upstream sources before relying on them in a deliverable.
> **Sources paraphrased**: Threat Modeling Manifesto (CC-BY 4.0); Tatam, Shanmugam, Azam & Kannoorpatti, Heliyon 7 (2021, CC-BY 4.0); Microsoft STRIDE-Per-Element / Per-Interaction conventions (paraphrase, no direct quote); LINDDUN (linddun.org); UcedaVelez & Morana, *Risk Centric Threat Modeling: Process for Attack Simulation and Threat Analysis* (Wiley, 2015) for PASTA framing; Friedberg et al., *STPA-SafeSec* (2017, CC-BY); Stellios, Kotzanikolaou & Grigoriadis (Computers & Security 107, 2021); MITRE ATT&CK incl. Groups index (CC-BY-4.0); Lockheed Martin Cyber Kill Chain (paraphrase); Pols, *The Unified Kill Chain* (2017, public — paraphrase); OWASP material (CC-BY 4.0); NIST AI RMF (US public domain); CISA / sector ISAC / national CERT pointers (public). Substantive direct quotes need attribution upstream; paraphrasing here is permitted under each license.

> **Related**: ← `SKILL.md` • `centric-methods.md` (entry points; canonical home for generation-vs-characterization) • `stride-prompts.md` (STRIDE-Per-Element / Per-Interaction) • `capec.md`, `risk-rating.md`, `validation.md` (operational/strategic-stratum supporting refs). Industry-specific decision-matrix rows and worked examples live in the relevant `industries/<industry>/` pack.

This file is the **canonical home** for the hybrid-layout framing (three strata, applicability matrix by system type, single-doc vs linked-doc shapes, pruning rules) and for the categorization-lens choices (LINDDUN, PASTA, attack trees, ATT&CK, kill chains, OCTAVE, VAST, AI/ML). SKILL.md references this; don't duplicate.

This file covers **full-methodology swaps or supplements** — replacing the STRIDE *categorization lens* with something different (LINDDUN, PASTA, etc.) or adding an output characterization layer (ATT&CK, kill chains).

For the related but distinct question of "what's my **entry point** to enumerate threats?" — asset-centric, flow-centric, process-centric, user-needs-centric, code-centric, attacker-centric — see `centric-methods.md`. The two decisions are independent: you can pair flow-centric generation with STRIDE *or* with LINDDUN, and you can pair STRIDE with flow-centric *or* asset-centric entry. Don't conflate them.

STRIDE is the default categorization in this skill because it's the lingua franca: developers know it, OWASP teaches it, Microsoft tooling supports it, the Threat Modeling Manifesto authors use it. But it's not universal. This file is a quick-reference for when to swap or supplement.

## Decision flow

First decide whether you have a *categorization* problem or an *entry point* problem:

- "I'm not sure what to look at first" → entry-point problem → see `centric-methods.md`.
- "I'm not sure STRIDE is the right lens for what I'm enumerating" → categorization problem → use this file.

Then, for the categorization decision:

```
A specific data type dominates (PHI, signing key, token) — or regulatory framing
is data-typed (HIPAA / GDPR / PCI / FDA)?
  → Use data-centric (NIST SP 800-154) as the entry point — see centric-methods.md.
    STRIDE still works as the per-location lens.

Any plausible worst case involves physical harm — to a person, to
equipment, or to the environment? (Medical devices, ICS, automotive,
aerospace, robotics, drones, building control with safety implications,
consumer IoT that controls something dangerous. Trigger is the
*consequence*, not control-loop shape or regulator presence.)
  → Add STPA as a supplement (always — never as a swap). §2.1.a STRIDE
    keeps the cyber surface; §2.1.e carries the STPA hazard scenarios.
    Regulators that ask for a joint safety+security artifact
    (FDA premarket cybersec, IEC 62304, IEC 81001-5-1, IEC 61508,
    ISO 26262) accept cross-referenced threats + hazard scenarios as
    the integration form. Deep dive: stpa.md.

Privacy is the dominant concern (PII/PHI/GDPR-heavy)?
  → Use LINDDUN alongside STRIDE. Often combine with data-centric entry point.

Need business-impact-driven scoring with executive buy-in?
  → Consider PASTA. Heavy process; budget for it.

High-value asset, want to reason adversarially about how it could be stolen/compromised,
and you can characterize the adversary?
  → Add an attack tree for that asset.

Operational threat modeling (detection coverage, threat hunting, IR planning)?
  → MITRE ATT&CK + Cyber Kill Chain — but as a mapping layer over threats already generated.
    Not a substitute for design-time STRIDE.

Modeling at org/portfolio level, not per-system?
  → OCTAVE (process-heavy) or VAST (DevOps-friendly).

System has ML/AI components?
  → STRIDE + AI-specific threat list (prompt injection, model extraction, training-data poisoning, etc.).

Otherwise:
  → STRIDE-Per-Element.
```

## LINDDUN — privacy threat modeling

Privacy counterpart to STRIDE. Categories:
- **L**inking — data points can be tied to the same person.
- **I**dentifying — anonymous data can be re-identified.
- **N**on-repudiation (privacy sense) — a person can't deny an action they wished to make plausibly deniable.
- **D**etecting — an attacker can detect that a record exists / a person is in the dataset.
- **D**ata disclosure — unintended exposure.
- **U**nawareness — user doesn't know what's happening to their data.
- **N**on-compliance — violation of privacy policies / regulations.

When to use: GDPR-heavy systems, health data, location data, surveillance-adjacent systems, anything where "the data is sensitive even if it's not technically a security breach". Use *with* STRIDE, not instead — they cover different concerns.

Site: linddun.org

## PASTA — Process for Attack Simulation and Threat Analysis

Seven stages, business-driven:
1. Define business objectives.
2. Define technical scope.
3. Application decomposition.
4. Threat analysis (intel-driven).
5. Vulnerability and weakness analysis.
6. Attack modeling.
7. Risk and impact analysis.

When to use: regulated enterprise environments, executive-sponsored security programs, situations where threats need to be tied to business impact in dollars before anyone will act on them. Heavy: weeks to months for a real PASTA exercise.

Trade-off: thorough but slow. Don't pick PASTA for a sprint-level review.

**Compliance touch.** PASTA's stage-1 business-impact framing is occasionally requested by regulators (e.g. FDA / IEC 81001-5-1 reviewers) and enterprise compliance teams as the executive-tied risk view that connects technical findings to revenue / fine / reputational exposure. When that's the ask, bolt PASTA's stage 1 onto the strategic stratum (`§2.3` of the threat-model template) — write the business-impact framing as a §2.3 sub-paragraph and cross-reference the affected threats. Don't redo the contextual or operational work; the rest of PASTA's seven stages largely overlap with what STRIDE + ATT&CK + the risk register already produced.

## Attack trees

A tree where the root is an attacker goal ("steal the firmware signing key", "fraudulently issue a refund", "modify a record after acquisition") and the children are sub-goals or attack steps. Leaves are atomic actions. Branches are AND (all required) or OR (any sufficient).

Attack trees are **goal/adversary-centric**: they answer "how would an attacker realize this threat" rather than "what threats exist." That distinction matters. They're a complement to a generative method like flow- or asset-centric STRIDE, not a substitute for one.

When to use:
- A specific high-value asset deserves adversarial reasoning, *and* you can name and characterize the adversary.
- You want to evaluate the cost / skill / detection probability of an attack path.
- You need to communicate "how would someone actually do this" to non-security stakeholders.
- **Multi-hop cyber-physical paths** where individual elements look fine under per-element STRIDE but their composition is dangerous (one device's RF surface enables another device's safety failure across a room or plant floor). For the construction technique that makes this tractable, see "Risk-prioritized cyber-physical attack paths (Stellios et al., 2021)" below.

**When to be cautious:** attack trees are most at home in environments with named, capability-assessed adversaries — government / classified work, nation-state-target finance, defense contractors. In settings where realistic threats come mostly from commodity attackers, opportunistic ransomware, or insiders rather than characterized APTs, a flow-centric STRIDE pass is usually more productive; reserve attack trees for one or two of the highest-priority threats (e.g. "how could someone forge a firmware signature") where adversarial reasoning genuinely adds value. Don't draw an attack tree per threat — that's a sign the methodology is being applied for its own sake.

The other failure mode — specific to multi-device cyber-physical / IoT environments — is **exponential blow-up without risk-based pruning**: the Agadakos et al. (2017) IoT-attack-graph baseline enumerates every reachable path and quickly produces graphs no team can review. The Stellios et al. (2021) fix is to score each hop with a CVSS-derived metric (CVV) and prune below a threshold *before* expanding the next layer — see "Risk-prioritized cyber-physical attack paths" below. If you're building an attack tree for a multi-device cyber-physical environment, do this from the start; an unpruned graph is not an artifact, it's a wall.

Pair with STRIDE: STRIDE finds the threats, attack trees explore the worst few.

Format in Mermaid:

```mermaid
flowchart TD
    G[Goal: forge signed firmware] --> A[Steal signing key]
    G --> B[Compromise signing infrastructure]
    G --> C[Find signature verification flaw]
    A --> A1[Phish key custodian]
    A --> A2[Compromise HSM]
    B --> B1[Compromise CI/CD]
    B --> B2[Insider on signing team]
    C --> C1[Length-extension flaw]
    C --> C2[Algorithm confusion]
```

### Risk-prioritized cyber-physical attack paths (Stellios et al., 2021)

A variant of attack-tree construction designed to scale to cyber-physical / IoT environments where naive enumeration explodes combinatorially. Stellios, Kotzanikolaou & Grigoriadis (*Assessing IoT-enabled cyber-physical attack paths against critical systems*, Computers & Security 107, 2021) extend the Agadakos et al. (2017) IoT attack-graph baseline by adding risk-based pruning, so the search yields the small set of paths a defender can act on rather than the full graph. The construction generalizes to any multi-device cyber-physical environment where a low-criticality device can be the entry point for a high-criticality target — smart buildings, ICS / SCADA plant floors, automotive fleets, robotics cells, industrial IoT gateways, and IoMT clinical rooms are equally good fits.

**Two terms used throughout:** *CVV* (Cyber-physical Vulnerability Vector) is a CVSS-derived per-hop risk score extended with physical-interaction parameters; the *P1/P2/P3* taxonomy classifies the between-device physical surface that each hop crosses. CVV is what enables risk-based pruning; P1/P2/P3 is what enables cross-device hop enumeration.

Method:

- **Target-rooted, source-driven construction.** Root the tree at the high-value target (the safety-critical actuator, the patient-attached device) and walk *outwards* across each device's physical interaction surface, enumerating which other devices can influence it. Then walk inwards from each plausible attacker entry point. The candidate paths are the intersection — not the full reachability graph.
- **CVV-based pruning.** Each hop is scored with a Cyber-physical Vulnerability Vector (CVV) — a CVSS-derived metric extended with physical-interaction parameters — and paths whose product CVV falls below a threshold are dropped *before* the next layer is expanded. This is what stops the exponential blow-up.
- **P1 / P2 / P3 between-device physical-surface taxonomy.** **P1** = direct physical contact (USB, JTAG, an attached cable, a service-port adapter); **P2** = physical proximity within the same controlled space (BLE/NFC reach, line-of-sight IR, audible-range acoustic injection, near-field EM); **P3** = shared physical medium *without* a proximity requirement (the 2.4 GHz ISM band shared across Wi-Fi / BLE / Zigbee in a room, where a malicious BLE peripheral can DoS a Wi-Fi-attached controller without ever associating with it; or a shared power rail, a shared HVAC duct for acoustic side channels). The taxonomy makes "one device's physical surface is another device's threat" explicit and is what enables the cross-device hops that per-element STRIDE misses.
- **Adversary → CVSS mapping.** Adversary capability is encoded in the CVV's exploitability sub-vectors (skill, access, authentication required) rather than as a separate persona, so the same tree serves multiple threat actors by re-running the prune with different CVV thresholds — no need for one tree per attacker profile.

When this beats vanilla attack trees: when the threat is *composition* — no single device looks dangerous under per-element STRIDE, but a chain of P2/P3 hops between commodity peripherals reaches a safety-critical target. Also when the team needs a defensible reason for *not* analyzing 95% of the graph (the CVV-pruned subset is the auditable artifact). For the risk-rating side of CVV — when CVSS-based path scoring beats per-element OWASP-RR — see `risk-rating.md` § "CVSS-based attack-path risk (cyber-physical IoT)".

Pair with: STPA (which gives the safety-critical targets to root the tree at, plus non-adversarial hazard scenarios that surface targets a pure security pass would miss) and flow-centric STRIDE (which surfaces the per-device surfaces the P-hops connect).

## STPA — safety + security for control-loop systems

A safety + security joint hazard analysis. "STPA" in this skill is the umbrella term — the workflow draws from STPA (Leveson 2011) for the hazard-analysis frame, STPA-Sec (Young & Leveson 2014) for the security extension, and STPA-SafeSec (Friedberg et al. 2017) for the integrated workflow plus the component-layer mapping that makes mitigations enforceable on real hardware. The component layer (Friedberg's contribution) is what closes the abstraction gap; cite the specific paper when the distinction matters.

What STPA generates is **hazard scenarios**, not threats. Adversarial-cause hazard scenarios are threat-shaped; non-adversarial-cause hazard scenarios are safety-failure-shaped. The output is a superset of what STRIDE produces.

**Always a supplement, never a swap.** STPA runs alongside flow-centric + STRIDE; §2.1.a/b run normally and STPA adds a new pass (§2.1.e) producing hazard scenarios that cross-reference threats and capture non-adversarial safety failures STRIDE misses. STPA centres on the control loop and under-weights confidentiality and audit threats — the cyber surface (telemetry, OTA, admin UI, mobile companion app, audit logs) needs STRIDE-on-DFD coverage that swap-mode would lose. Regulators that ask for a joint safety+security artifact (FDA premarket cybersecurity, IEC 62304, IEC 81001-5-1, IEC 61508, ISO 26262) accept cross-referenced threats + hazard scenarios as the integration form. Background and the supplement-only argument: `stpa.md` § "How STPA fits".

When **not** to use STPA at all: worst case is a data breach or unauthorized access (use STRIDE alone); no controlled physical process.

Output shape: Losses → Hazards → Constraints → Control layer → Component layer → UCAs → System flaws → Hazard-scenario trees → Mitigations at control or component layer + requirements traced to constraints.

Deep dive — workflow, ID conventions, two-layer system model, integrity/availability causal-factor tables, mitigation strategy effectiveness, Q4 additions: `stpa.md`.

## MITRE ATT&CK + Cyber Kill Chain

ATT&CK and the Lockheed Martin Cyber Kill Chain are **output characterization layers**, not generative methods — they organize threats you've already generated, they don't enumerate them. For the full framing of characterization layers vs generation methods (and the rest of the catalog: CAPEC, CWE, CVSS, STRIDE-as-characterization), see `centric-methods.md` § "Output characterization layers (these are not entry points)" — that's the canonical place. The ATT&CK / kill-chain specifics:

- **MITRE ATT&CK** — a knowledge base of adversary tactics, techniques, and procedures (TTPs). Catalogs *how* attacks happen rather than telling you which attacks apply to your system. The ATT&CK **Groups** index (`G####`) catalogs named intrusion sets with aliases — use it for persona binding (see below).
- **Cyber Kill Chain** — a 7-stage attack lifecycle: Reconnaissance → Weaponization → Delivery → Exploitation → Installation → Command & Control → Actions on Objectives. Useful for executive-level communication and high-level sequencing; thin on internal lateral movement and assumes a single forward pass.
- **Unified Kill Chain (Pols, 2017)** — an 18-phase synthesis of the Cyber Kill Chain and ATT&CK that addresses the 7-stage chain's known APT shortcomings: it adds internal-network phases (pivoting, discovery, privilege escalation, lateral movement, persistence) and is explicitly designed for **multi-stage, non-linear** attacks. Prefer it over the 7-stage chain when the system is a realistic APT target; keep the 7-stage chain for executive summaries.

**APT backtracking / non-linearity.** Tatam et al. (2021) emphasize a finding the 7-stage chain obscures: APT operators **pivot back to prior stages when blocked** (re-reconnaissance after a failed exploit, switching delivery vector after detection, re-weaponizing for a different target inside the perimeter). Map a single threat to *multiple* stages when warranted, and prefer a threat tree (§2.1.d) over a linear stage-list when the attack has plausible alternate branches. The Unified Kill Chain accommodates this directly; the 7-stage chain does not.

**ATT&CK intrusion-set linkage (operational-stratum persona binding).** When sector CTI binds activity to a known group (e.g. APT29 = `G0016`, FIN7 = `G0046`, Volt Typhoon = `G1017`), record the group ID on the relevant `threat_persona` (§1 personas table) and reference it from the §2.2 operational rows that map that threat. That's what turns "sector is targeted" from a generic risk paragraph into an evidenced statement with traceable TTPs (each `G####` page lists the techniques the group has used). The Groups index lists ~150+ groups with hundreds of aliases — let the source ISAC / national CERT / vendor CTI feed pick the canonical `G####` rather than naming aliases ad hoc. Persona-to-group is many-to-one (a single `external-targeted-apt` persona can carry multiple `G####` IDs); don't fragment personas per alias.

You generate threats with one of the centric methods, then optionally *map* them to ATT&CK techniques, intrusion-set group IDs, and kill-chain stages for organizational, communication, or detection-coverage purposes. Mapping ≠ generation.

When to use (as a mapping/characterization layer):
- Designing detection coverage ("which ATT&CK techniques can we see?").
- Threat hunting hypotheses.
- IR playbooks and tabletops.
- Communicating to a SOC.
- Binding a sector-targeted persona to one or more `G####` intrusion sets so downstream TTP coverage is traceable.

When *not* to use as the primary lens: greenfield design. ATT&CK assumes a system already exists and adversaries are already operating against it; it's not a design-time generative tool. Use STRIDE (or another design-time lens) for design, ATT&CK for ops. They compose well — a STRIDE Spoofing threat at design time may map to ATT&CK techniques like T1078 (Valid Accounts) at operations time.

## OCTAVE / VAST

**OCTAVE** — Operationally Critical Threat, Asset, and Vulnerability Evaluation. Risk-management-focused, organizational-level, asset-centric. Heavy process. Used in some federal / regulated environments.

**VAST** — Visual, Agile, and Simple Threat modeling. Designed for DevOps and scale; differentiates "application threat models" from "operational threat models". Vendor-aligned with ThreatModeler.

When to use either: portfolio or organization-level risk programs. Not for a single system review.

**Compliance touch.** OCTAVE shows up in IEC 62443 / industrial-control compliance contexts as the org-level risk-management lens; if a regulator or compliance team asks for it alongside a per-system threat model, surface it as a §2.3 strategic-stratum reference ("this system is part of an OCTAVE-managed portfolio; org-level threat catalog at `<link>`") rather than re-running OCTAVE on the single system. Same pattern for VAST in DevOps / portfolio-tooling contexts.

## ML/AI-specific threats (supplement, not replacement)

For systems with ML/AI components, run STRIDE first, then a supplementary pass for model-specific threats:

- **Prompt injection / jailbreaks** (LLM systems)
- **Training data poisoning** — adversary contributes to training corpus.
- **Model extraction** — querying the model to reconstruct it.
- **Membership inference** — determining if a record was in the training set.
- **Model inversion** — recovering training data from the model.
- **Adversarial examples** — inputs crafted to misclassify.
- **Supply chain on models** — compromised pre-trained weights.

OWASP has a Top 10 for LLM Applications and a Machine Learning Security Top 10 that map to these. Reference, don't reinvent.

## The hybrid layout

Flow-centric DFD + STRIDE-Per-Element is this skill's contextual core, and on its own it is a complete threat model — for a low-stakes system that *is* the deliverable (`SKILL.md` § "Minimum viable threat model"). The **hybrid layout** is scaffolding for models that need to grow: it organizes `§2 What can go wrong?` into three strata so operational and strategic content has a stable home when the system's stakes pull it in. A mature, high-stakes model draws from multiple layers — that is an escalation the system warrants, not a floor every model must clear.

The framing is from Tatam et al. (*A review of threat modelling approaches for APT-style attacks*, Heliyon 7 (2021)): no single threat-modeling approach covers all permutations of system, adversary, and operational concern, so mature programs layer multiple methods. The Threat Modeling Manifesto's "Multiple representations" pattern says the same thing more loosely. This skill operationalizes both.

### The three strata

| Stratum | What it covers | What goes in it (from this skill) |
|---------|----------------|------------------------------------|
| **Contextual** (system-specific) | "What's threatening *this* system?" — the design-time, system-level model | Flow-centric DFD + STRIDE-Per-Element (always), plus one or more supplementary entry points (data-centric, asset-centric, user-needs-centric, process-centric), plus LINDDUN if privacy is in scope, plus AI/ML-specific threats if ML components, plus an attack tree on the top 1–2 highest-value threats, plus code-centric as validation if code is available |
| **Operational / Tactical** (generic techniques) | "How would an attacker actually realize these threats? How would we see it?" — adversary TTPs, detection, IR, and the design-time **STRIDE → CAPEC → CWE → mitigation** chain that makes derived requirements traceable | MITRE ATT&CK mapping for the top threats; Cyber Kill Chain mapping where it clarifies sequencing; **CAPEC pattern references with abstraction-level discipline** (Meta for early architecture, Standard for design review, Detailed for component-level — see `capec.md`); **CWE references** (each CAPEC pattern lists its CWEs — cite them; this is the design-time payoff CAPEC offers and ATT&CK doesn't); CVSS for any threats that map to known CVEs |
| **Strategic** (sector landscape) | "What does the threat picture for *our sector* look like? Who are the named adversaries and what regimes apply?" | Sector threat-intel pointers (H-ISAC for medical, FS-ISAC for finance, E-ISAC for energy, MS-ISAC for state/local gov, ICS-CERT/CISA advisories for ICS) and national CERT advisories — use the public memos (TLP:CLEAR / TLP:GREEN under TLP 2.0) to **calibrate which `G####` intrusion sets currently target the sector** and bind them to §1 personas per the §2.2 intrusion-set linkage note; named-adversary context where one applies; regulatory framing (FDA premarket cybersecurity, IEC 62443, IEC 81001-5-1, HIPAA, GDPR, PCI, ISO 27001); business-impact framing borrowed from PASTA where executive sign-off is needed; org-level context (OCTAVE / VAST) if part of a portfolio review |

Risk rating (a CVSS 3.1 base vector per row by default, scored deterministically by `scripts/cvss-calc.py`, or OWASP-RR / FMEA where the org requires it — see `risk-rating.md`) sits *across* the strata: every threat at every layer carries the same vector format so they can be merged into one prioritized list sorted by base score. Environmental scoring is a separate downstream pass — see `risk-registry.md`.

### Three strata as default scaffolding, not a coverage quota

The three-stratum layout is the default scaffold for `§2 What can go wrong?` — it gives the document a stable shape and makes cross-stratum cross-references easy. **Add content to a stratum when there's something to say there. Omit a stratum entirely when there isn't. Don't write "not applicable" stubs.** The default *layout* shows three subsections; the *content* per stratum scales with stakes — sometimes that's three populated subsections, sometimes that's only the contextual stratum.

The Tatam et al. (2021) framing this scaffold comes from describes mature-program practice across multiple methods; it isn't a practitioner consensus and isn't a coverage requirement. Treat it as available scaffolding the user can override. For a small internal tool with no sector adversary, no regulator, and no operational SOC handoff, the right output is contextual-only — a DFD, a STRIDE table, and a mitigation list. That's a complete threat model, not a "single-method" deficient one.

The system-type matrix below suggests which contextual supplements *typically* fit each system type; the operational and strategic strata are added when the team will use them, not because the layout has slots for them.

### Decision matrix — which layers, by system type

This is a cheat sheet, not a straitjacket. The "core" cell is what the contextual stratum starts from. The "typical supplement" cell is the contextual supplement most systems of this type warrant — add it when one is warranted; skip it when nothing in the system asks for it. Operational and strategic columns list what's *typically* worth including for that system type; include them when the team will use them, omit when they'd be padding. "Often" / "Sometimes" columns are situational. Industry-specific rows (e.g. medical device / PACS / DICOM) live in the relevant `industries/<industry>/` pack so this matrix stays industry-agnostic.

| System type | Contextual core | Typical contextual supplement | Typical operational | Typical strategic | Often add | Sometimes |
|---|---|---|---|---|---|---|
| Generic web app | flow-centric DFD + STRIDE | user-needs-centric (business logic) | ATT&CK on top threats | OWASP Top 10 framing; sector if regulated | LINDDUN (if PII); CWE on code findings | Process-centric (if ops-heavy); attack tree (one high-value flow) |
| Cloud-native multi-tenant SaaS | flow-centric DFD + STRIDE | user-needs-centric (tenancy + RBAC); process-centric (deploy / on-call) | ATT&CK; CSP shared-responsibility map | Sector regulator; SOC 2 / ISO 27001 framing | LINDDUN (if PII); asset-centric (signing keys, KMS roots) | Attack tree on tenant-isolation breach |
| ICS / SCADA / OT | flow-centric DFD + STRIDE — **when the control loop's worst case is physical (process upset, equipment damage, operator injury), add STPA as a supplement** (IEC 61508 / IEC 62443 joint artifact via cross-referenced threats + hazard scenarios) — see `stpa.md` | asset-centric (control loop, HMI, PLC) + process-centric | ATT&CK for ICS; kill chain | **E-ISAC; CISA ICS-CERT advisories; IEC 62443; named-adversary context (sector is targeted)** | Attack tree (one safety-critical path); **STPA on safety-critical control loops** | LINDDUN if operator PII; data-centric on setpoint integrity; **risk-prioritized cyber-physical attack paths (Stellios) when multiple devices share a physical space / RF medium and the cross-device path is the threat** |
| Embedded / IoT | flow-centric DFD + STRIDE — **for control-loop devices (automotive ECUs, robotics, drones), add STPA as a supplement** (ISO 26262 joint analysis via cross-referenced threats + hazard scenarios) | data-centric (firmware image; device keys); asset-centric | ATT&CK | Sector regulator; supply-chain framing (SBOM, signed firmware) | Code-centric on bootloader / parser; attack tree on firmware-signing bypass | LINDDUN if device collects PII; **STPA for control-loop devices**; **risk-prioritized cyber-physical attack paths (Stellios) when several devices share a physical space (smart building, vehicle cabin, robotics cell) and per-element STRIDE misses cross-device P2/P3 hops** |
| AI / ML system | flow-centric DFD + STRIDE | **data-centric (training data; model weights)** + AI/ML-specific threat list (prompt injection, model extraction, training-data poisoning, etc.) | ATT&CK; OWASP LLM Top 10; OWASP ML Security Top 10 | Sector framing; AI-specific regulator (EU AI Act, NIST AI RMF) | LINDDUN (if PII in training data); attack tree on model extraction | Code-centric on inference pipeline |
| Greenfield internal tool, low stakes | flow-centric DFD + STRIDE | asset-centric (single-pass, light) | ATT&CK on top 3 threats | One paragraph: sector + regulator | — | (keep light) |

### How the strata nest in the output document

Two valid shapes; pick by audience.

**Single-document hybrid (default).** All strata in one markdown file, with the document structure from SKILL.md § "Producing the threat model". Section 2 ("What can go wrong?") has up to three subsections — 2.1 Contextual, 2.2 Operational, 2.3 Strategic — each populated when there's content for it. Threats across present strata share a single ID space and the same CVSS vector format per row so Section 3 ("What are we going to do about it?") can prioritize across them with a single sort by base score. This is what most engineering teams want.

**Linked-documents hybrid.** Contextual stratum lives in the per-system threat model file; Operational stratum lives in a SOC-owned ATT&CK / detection coverage doc; Strategic stratum lives in a program- or org-level threat landscape doc. The per-system doc *links* to the operational and strategic docs rather than embedding them. Use this when the strata are owned by different teams and updated on different cadences (typical of larger orgs with a separate CTI / SOC function). The per-system doc still references the higher strata explicitly — never leave them out, even when they live elsewhere.

In either shape: cross-reference threats across strata by ID. *"V3 (data-centric) ≈ T7 (flow-centric); CAPEC-150 (Standard) → CWE-532; maps to ATT&CK T1119 (Automated Collection); within-sector precedent: sector-ISAC advisory 2023-07."* That's the chain that makes a hybrid actually hybrid rather than three disconnected lists. The CAPEC → CWE step in the middle is what turns the chain from a list of references into something a developer can act on — see `capec.md` for the full mapping by STRIDE category, abstraction-level rule of thumb, and the embedded/ICS subset.

### Pruning

Hybrid's failure mode is producing more documentation than the team will read. Two pruning rules:

1. **Don't repeat threats across strata** — cross-reference instead. If the same finding shows up in flow-centric, data-centric, and ATT&CK mapping, it gets one ID, one row in the prioritized list, and pointers from the other strata.
2. **Drop the stratum's section entirely if there's genuinely nothing to add.** Silent omission is fine when the stratum has no content for this system. No "not applicable" stubs and no coverage check that demands all three strata be present.

### Worked example

A worked end-to-end hybrid example — flow-centric DFD + data-centric pass in the contextual stratum, ATT&CK / CAPEC mapping in the operational stratum, sector-ISAC and regulatory references in the strategic stratum — is bundled with each industry pack under `industries/<industry>/worked-examples.md`.
