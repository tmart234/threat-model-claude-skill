# threat-modeler

A Claude skill that produces structured hybrid threat models (contextual / operational / strategic) for software, systems, IoT/embedded, medical devices, and business processes.

See `SKILL.md` for the full skill body, `references/` for on-demand methodology details (industry-agnostic), `industries/` for optional industry-specific vertical packs, `assets/threat-model-template.md` for a blank template, `assets/tm-bom-example.json` for a worked TM-BOM JSON example, and `assets/threat-model.schema.json` for the bundled OWASP Threat Model Library JSON schema (v1.0.2) used to validate emitted TM-BOMs.

## Methodology lineage and outputs

The two diagrams below show the published sources each workflow composes and the artifacts each ships. Both are oriented around the **`SKILL.md`** entry point: inputs (methodologies, catalogs, scripts) feed in on the left, the skill pass sits in the middle, outputs flow out on the right.

**Workflow A** produces a single markdown threat-model report (structured by Shostack's Four Question Framework) with **base CVSS vectors per threat** and an optional OWASP TML TM-BOM JSON companion. **Workflow B**, invoked separately after the threat model is locked, runs a deployment-context interview and emits a standalone **risk registry** (markdown + JSON) carrying environmental CVSS scoring, implemented-control inventory, and residual-acceptance decisions — re-runnable per deployment without modifying the threat model.

### Workflow A — threat model report + TM-BOM

```mermaid
flowchart LR
    %% ============== INPUTS ==============
    subgraph TE["🛡️ Threat enumeration<br/>(the per-element lenses)"]
        direction TB
        Shostack["📕 <b>Shostack (2014)</b><br/><i>Threat Modeling: Designing for Security</i> (Wiley)<br/>— defines DFD3 + STRIDE-Per-Element +<br/>the Four Question Framework"]
        STRIDE["<b>Microsoft STRIDE</b><br/>(Kohnfelder, Garg, Osterman)<br/>— six-category threat mnemonic"]
        LINDDUN["<b>LINDDUN</b> (linddun.org)<br/>— STRIDE's equivalent for privacy threats"]
    end

    subgraph Safety["🚨 Safety analysis<br/>(loaded when worst case is physical harm)"]
        direction TB

        subgraph STPABox["🔬 STPA lineage — the gold-standard hazard analysis"]
            direction TB
            Leveson["<b>Leveson (2011)</b> <i>Engineering a Safer World</i> (MIT)<br/>— original STPA, loss-driven hazard analysis"]
            YoungLev["<b>Young &amp; Leveson (2014)</b> CACM 57(2)<br/>— STPA-Sec, security extension"]
            SafeSec["<b>Friedberg et al. (2017)</b> JISA 34<br/>— STPA-SafeSec, joint safety+security workflow<br/>+ component-layer mapping"]
            Thomas["<b>Thomas (2013)</b> MIT thesis<br/>— UCA state-space refinement"]
            Khalil["<b>Khalil, Bahsi &amp; Korõtko (2023)</b><br/>— recent STPA application"]
        end

        ISO14971["<b>ISO 14971 + AAMI TIR57</b><br/>— medical safety risk file +<br/>P1×P2 cyber-to-safety bridge (STPA feeds this)"]
        SafetyStd["<b>IEC 61508 · 62304 · 81001-5-1 · ISO 26262</b><br/>— sector functional-safety standards"]
    end

    subgraph RiskA["📊 Risk analysis &amp; base scoring"]
        direction TB
        NIST154["<b>NIST SP 800-154 Draft</b> Souppaya &amp; Scarfone (2016)<br/>— data-centric threat modeling workflow"]
        PASTA["<b>UcedaVelez &amp; Morana (2015)</b><br/><i>Risk Centric TM: PASTA</i> (Wiley)<br/>— business-impact risk framing"]
        Stellios["<b>Stellios et al. (2021)</b> Comp &amp; Sec 107<br/>— CVV scoring + P1·P2·P3 cyber-physical hop pruning"]
        CVSSBase["<b>CVSS 3.1 / 4.0 base</b> (FIRST.org)<br/>+ <b>MITRE Medical-Device CVSS Rubric</b><br/>— per-threat base vector"]
        OWASPRR["<b>OWASP Risk Rating Methodology</b><br/>— alt likelihood × impact scoring"]
        TML["<b>OWASP Threat Model Library</b> JSON schema v1.0.2<br/>— output contract (CycloneDX TM-BOM aligned)"]
    end

    subgraph Framing["🧩 Hybrid framing &amp; community guidance"]
        direction TB
        Tatam["<b>Tatam et al. (2021)</b> Heliyon 7<br/>— literature review: no single method covers all APTs;<br/>mature programs layer methods"]
        Manifesto["📜 <b>Threat Modeling Manifesto</b> (2020, CC-BY 4.0)<br/>— values, principles, patterns, anti-patterns"]
        OWASPPB["<b>OWASP Threat Modeling Playbook</b> (Toreon)<br/>— DFD3 conformance, artifact taxonomy,<br/>silent-transference anti-pattern"]
        MDIC["<b>MDIC / MITRE Playbook for Threat</b><br/><b>Modeling Medical Devices</b><br/>— Figure 16 joint TIR57 / ISO 14971 workflow"]
    end

    subgraph Catalogs["🎯 Attack &amp; weakness catalogs (cited per threat)"]
        direction TB
        MITRECat["<b>MITRE ATT&amp;CK · CAPEC · CWE · D3FEND</b><br/>— techniques, attack patterns,<br/>weaknesses, defensive countermeasures"]
        KillChain["<b>Lockheed Martin Cyber Kill Chain</b><br/>— intrusion-phase labels for §2.2 operational stratum"]
        OWASPTop["<b>OWASP LLM Top 10 · ML Security Top 10</b><br/>— AI-specific threat lists"]
    end

    subgraph Compliance["⚖️ Compliance, sector regulations &amp; protocols"]
        direction TB
        NIST["<b>NIST CSF · AI RMF · SP 800-53r5</b><br/>— control families, P/D/R/R tags, AI governance"]
        Regs["<b>FDA premarket cyber · HIPAA · GDPR · PCI ·</b><br/><b>EU AI Act · MDR / IVDR</b><br/>— regulatory framings the §2.3 stratum must compose with"]
        Protocols["<b>DICOM · HL7 v2 / FHIR</b><br/>— domain protocols (medical vertical pack)"]
    end

    Mermaid["📐 <b>Mermaid</b> (rendering only)<br/>— DFD / sequence / state diagrams"]
    CVSSCalc["🧮 <b>scripts/cvss-calc.py</b><br/>— deterministic CVSS 3.x / 4.0 base scoring<br/>(thin wrapper around the `cvss` PyPI library)"]

    %% ============== SKILL ==============
    Skill[["⚙️ <b>threat-modeler skill — workflow A pass</b><br/>SKILL.md · references/ ·<br/>industries/ · assets/"]]

    TE         ==> Skill
    Safety     ==> Skill
    RiskA      ==> Skill
    Framing    ==> Skill
    Catalogs   ==> Skill
    Compliance ==> Skill
    Mermaid    ==> Skill
    CVSSCalc   ==> Skill

    %% ============== OUTPUTS ==============
    subgraph Outputs["📤 Workflow A outputs — structured by Shostack's Four Questions<br/>(base / intrinsic scoring only — no environmental scoring)"]
        direction TB
        Report["📑 <b>Threat model report</b> — single markdown file (always shipped)<br/>━━━━━━━━━━━━━━━━━━━━━━━━━<br/><b>Q1 · What are we working on?</b><br/>§1 scope · assumptions register (ASM#) · asset table (AS#)<br/>DFD with trust-boundary subgraphs ·<br/>technology / environment / ownership per zone<br/>Optional: sequence / state diagrams · data-of-interest block<br/>━━━━━━━━━━━━━━━━━━━━━━━━━<br/><b>Q2 · What can go wrong?</b><br/>§2.1.a flow-centric STRIDE-Per-Element (always)<br/>§2.1.b supplementary entry-point pass — data / asset /<br/>user-needs / process / code-centric (when warranted)<br/>§2.1.c LINDDUN privacy + AI/ML threat list (when applicable)<br/>§2.1.d threat trees for top 1–2 highest-value threats<br/>§2.2 operational — ATT&amp;CK / kill-chain / CVE / detection (when used)<br/>§2.3 strategic — sector / regulator / named-adversary (when used)<br/>Each row carries a full <b>CVSS 3.1 base vector</b>; score from cvss-calc.py<br/>━━━━━━━━━━━━━━━━━━━━━━━━━<br/><b>Q3 · What are we going to do about it?</b><br/>§3 single prioritized mitigation table across present strata<br/>Sorted by base CVSS score (STPA hazard linkage as tiebreak)<br/>Per threat: Mitigate / Eliminate / Transfer / Accept<br/>Layered Protect → Detect → Respond → Recover control stacks<br/>Derived security requirements (SR-###) with verification activity<br/>━━━━━━━━━━━━━━━━━━━━━━━━━<br/><b>Q4 · Did we do a good enough job?</b><br/>§4 model/reality conformance · every threat has a response ·<br/>every present section populated · reviewed-not-just-received<br/>Open questions · <b>&quot;What this draft can't settle (and who can)&quot;</b><br/>(high-leverage unknowns ranked by impact-if-wrong; ask-first<br/>for blocking, answerable-here gaps) ·<br/>next-review trigger · changelog<br/>━━━━━━━━━━━━━━━━━━━━━━━━━<br/><b>Conditional overlays:</b><br/>+ STPA losses / hazards / constraints in §1 and<br/>hazard scenarios cross-referenced (H-#) from §2 threats —<br/>when worst case is physical harm<br/>+ medical §1 context fields (device class, intended use,<br/>invasiveness, user roles) + §2.3 sector framing —<br/>when medical industry pack loads"]
        TMBOM["📦 <b>TM-BOM JSON</b> — optional separate file<br/>OWASP TML v1.0.2 schema<br/>base CVSS vector per threat in extensions[]<br/>risks[] enums populated by cvss-calc.py --batch --write<br/>(for tracker / pipeline import;<br/>also the required input handoff to workflow B)"]
    end

    Skill ==> Report
    Skill -.-> TMBOM

    %% ============== STYLING ==============
    classDef te    fill:#dbeafe,stroke:#1d4ed8,stroke-width:1px,color:#000
    classDef saf   fill:#fee2e2,stroke:#b91c1c,stroke-width:1px,color:#000
    classDef stpa  fill:#fecaca,stroke:#991b1b,stroke-width:2px,color:#000
    classDef risk  fill:#ede9fe,stroke:#6d28d9,stroke-width:1px,color:#000
    classDef fram  fill:#fef3c7,stroke:#a16207,stroke-width:1px,color:#000
    classDef cat   fill:#fce7f3,stroke:#be185d,stroke-width:1px,color:#000
    classDef comp  fill:#fef9c3,stroke:#854d0e,stroke-width:1px,color:#000
    classDef tool  fill:#f5f5f4,stroke:#57534e,stroke-width:1px,color:#000
    classDef skill fill:#d1fae5,stroke:#047857,stroke-width:2.5px,color:#000
    classDef out      fill:#cffafe,stroke:#0e7490,stroke-width:1.5px,color:#000
    classDef optout   fill:#ecfeff,stroke:#0891b2,stroke-width:1.5px,stroke-dasharray:6 4,color:#000

    class Shostack,STRIDE,LINDDUN te
    class ISO14971,SafetyStd saf
    class Leveson,YoungLev,SafeSec,Thomas,Khalil stpa
    class NIST154,PASTA,Stellios,CVSSBase,OWASPRR,TML risk
    class Tatam,Manifesto,OWASPPB,MDIC fram
    class MITRECat,KillChain,OWASPTop cat
    class NIST,Regs,Protocols comp
    class Mermaid,CVSSCalc tool
    class Skill skill
    class Report out
    class TMBOM optout
```

### Workflow B — risk registry (deployment-time residual scoring)

```mermaid
flowchart LR
    %% ============== INPUTS FROM WORKFLOW A ==============
    subgraph FromA["📥 Handoff from workflow A<br/>(must exist before workflow B runs)"]
        direction TB
        TMBOMin["📦 <b>TM-BOM JSON</b> (required input)<br/>OWASP TML v1.0.2 — per-threat base vectors,<br/>SR-### IDs, DFD elements, trust boundaries"]
        ReportRef["📑 <b>Threat model report</b> (reference)<br/>version + content hash recorded in registry header;<br/>not modified by workflow B"]
    end

    %% ============== METHODOLOGY INPUTS ==============
    subgraph RiskBSrc["♻️ Environmental scoring + residual decisions"]
        direction TB
        CVSSEnv["<b>CVSS 3.1 environmental group</b> (FIRST.org §4 / §7)<br/>— MAV / MAC / MPR / MUI / MS / MC / MI / MA<br/>+ CR / IR / AR data-sensitivity weights"]
        NIST80030["<b>NIST SP 800-30 r1</b><br/>— risk-assessment vocabulary +<br/>threat-source taxonomy"]
        ISO27005["<b>ISO 27005</b><br/>— residual-risk framing +<br/>acceptance criteria"]
        MITREPB["<b>MITRE Threat Modeling Playbook §2.5</b><br/>— silent-transference / silent-acceptance<br/>anti-patterns"]
    end

    %% ============== DEPLOYMENT INTERVIEW ==============
    subgraph Interview["🗣️ Required deployment-context interview<br/>(elicited at invocation; no defaults)"]
        direction TB
        ENV["<b>ENV# register</b><br/>— topology, exposure, auth front-ends,<br/>data classification per zone"]
        Ctrls["<b>Implemented-control inventory</b><br/>— every SR-### with maturity + evidence<br/>(designed / implemented / verified / operating)"]
        Bar["<b>Acceptability bar</b><br/>— residual-score threshold per stakeholder<br/>(who can accept what, up to which score)"]
    end

    CVSSCalcB["🧮 <b>scripts/cvss-calc.py</b><br/>— deterministic environmental + residual scoring<br/>(`--batch --write` mutates TM-BOM-shaped JSON in place)"]

    %% ============== SKILL ==============
    WFB[["⚙️ <b>threat-modeler skill — workflow B pass</b><br/>SKILL.md · references/risk-registry.md ·<br/>assets/risk-registry-template.md ·<br/>assets/risk-registry.schema.json<br/>━━━━━━━━━━━━━━━━━━━━━━━━━<br/>Invoked <i>after</i> workflow A is locked, on user request<br/>(&quot;score this for our prod environment&quot;).<br/>Derives CVSS environmental modifiers per threat from<br/>ENV# / SR-### / acceptability bar;<br/>delegates arithmetic to cvss-calc.py"]]

    TMBOMin   ==> WFB
    ReportRef -.-> WFB
    RiskBSrc  ==> WFB
    ENV       ==> WFB
    Ctrls     ==> WFB
    Bar       ==> WFB
    CVSSCalcB ==> WFB

    %% ============== OUTPUT ==============
    Registry["📑 <b>Risk registry</b> — separate artifact, markdown + JSON<br/>(assets/risk-registry-template.md · assets/risk-registry.schema.json)<br/>━━━━━━━━━━━━━━━━━━━━━━━━━<br/>Header: deployment context · acceptability bar ·<br/>link to threat-model report version + TM-BOM content hash<br/>━━━━━━━━━━━━━━━━━━━━━━━━━<br/>Per threat: base vector + score · <b>environmental vector + score</b> ·<br/>implemented_controls (SR-### IDs at deployed/verified maturity) ·<br/>residual_rationale (named modifier shifts + ENV# / SR-### drivers) ·<br/>response (Mitigate / Eliminate / Transfer / Accept on residual risk) ·<br/>decision (decision-maker name + role + date for Accept rows) ·<br/>next_review_trigger<br/>━━━━━━━━━━━━━━━━━━━━━━━━━<br/>Re-runnable per deployment without re-doing the threat model<br/>(cloud vs. on-prem vs. air-gapped re-scores against same TM-BOM)<br/>━━━━━━━━━━━━━━━━━━━━━━━━━<br/><b>Conditional overlay:</b><br/>+ medical: ISO 14971 / AAMI TIR57 <code>severity × P1 × P2</code> column<br/>(P2 = deployment-time control-loop barriers) — when medical pack loads"]

    WFB ==> Registry

    %% ============== STYLING ==============
    classDef optout   fill:#ecfeff,stroke:#0891b2,stroke-width:1.5px,stroke-dasharray:6 4,color:#000
    classDef riskB    fill:#e0e7ff,stroke:#4338ca,stroke-width:1px,color:#000
    classDef interview fill:#fef3c7,stroke:#a16207,stroke-width:1px,color:#000
    classDef tool     fill:#f5f5f4,stroke:#57534e,stroke-width:1px,color:#000
    classDef skill    fill:#d1fae5,stroke:#047857,stroke-width:2.5px,color:#000
    classDef out      fill:#cffafe,stroke:#0e7490,stroke-width:1.5px,color:#000
    classDef inA      fill:#cffafe,stroke:#0e7490,stroke-width:1.5px,color:#000

    class TMBOMin optout
    class ReportRef inA
    class CVSSEnv,NIST80030,ISO27005,MITREPB riskB
    class ENV,Ctrls,Bar interview
    class CVSSCalcB tool
    class WFB skill
    class Registry out
```

## Intended use

The skill is general-purpose — it scales down to a low-stakes internal web app (DFD + STRIDE-Per-Element + a response per threat is a complete deliverable) and up to regulated safety-critical work. It also runs **per-change**: for teams doing agile / continuous threat modeling, it anchors a single feature, user story, or PR to a persistent baseline, triages whether the change even warrants a pass, and emits just the *delta* of new threats + mitigations rather than re-modeling the whole system (`SKILL.md` § "Per-change threat modeling"). The **core skill** (`SKILL.md` + `references/` + `assets/`) is industry-agnostic. **Industry depth** is layered on top through optional vertical packs under `industries/`, loaded on demand.

The deeper machinery is aimed at:

- **Medical devices and clinical systems** — FDA premarket cybersecurity submissions, IEC 81001-5-1, IEC 62304, EU MDR / IVDR, HIPAA, H-ISAC sector framing; PACS / RIS / VNA, DICOM- and HL7-adjacent services, IoMT / multi-device clinical rooms. Includes the §1 context block aligned to regulatory submissions, the AAMI TIR57 `P1 × P2` cyber-to-safety bridge into ISO 14971, and the FDA-aligned CVSS rubric for medical devices. This depth lives in the `industries/medical/` vertical pack — see `industries/medical/README.md`.
- **Safety-critical systems** — anything where a worst-case outcome is physical harm to people, equipment, or the environment: medical, ICS / SCADA / OT (IEC 62443), automotive (ISO 26262 cyber), aerospace, robotics, consumer IoT that controls something dangerous. STPA / STPA-Sec joint hazard analysis lives in `references/stpa.md`; CVSS base scoring in `references/risk-rating.md`; deployment-time residual scoring (where the safety-case `P2` composition lives) in `references/risk-registry.md`.
- **Regulated and sector-targeted software** — multi-tenant SaaS with compliance scope (PCI, GDPR, HIPAA), AI / ML systems, third-party-integrated systems, anything with a SOC handoff or sector ISAC adversary model.
- **General software and architecture review** — web apps, cloud-native, embedded / IoT, mobile, on-prem enterprise. Per-environment trust-boundary patterns and domain notes in `references/environments.md`.

The trigger is a request to *produce an artifact* (§1 system description / §2 threats / §3 responses / §4 validation), not the mention of a methodology term — see `SKILL.md` frontmatter for the full activation rules.

## Adapting to other industries

The skill is structured so industry depth lives in its own folder under `industries/` and loads on demand. **`industries/medical/` is the worked example of a vertical pack.** It is optional and self-contained — nothing in `SKILL.md`, `references/`, or `assets/` depends on it, so deleting `industries/` leaves a fully-functional general-purpose threat modeler. The dependency runs one way: a vertical pack references `references/`, never the reverse.

To add another vertical (automotive, aerospace, financial, energy / utilities, rail, defense, pharma manufacturing, etc.), create `industries/<industry>/` mirroring `industries/medical/`'s structure:

- A **§1 context block** — the structured fields a regulator or domain reviewer expects to see in the system description (device-class equivalent, intended use, operational envelope, criticality tier, user roles). The pack surfaces them as part of §1 output when it loads.
- **Default layer mix and a decision-matrix row** — which strata (contextual / operational / strategic) and which methodologies (STRIDE, LINDDUN, STPA, data-centric) load by default for this domain.
- **Domain-specific STRIDE / CAPEC notes** — protocols and abuse patterns the generic prompts don't surface (DICOM C-STORE for medical, CAN bus / UDS for automotive, Modbus / DNP3 for ICS, ISO 20022 for payments, etc.).
- **Regulatory and sector list** — the standards, regulators, and ISACs whose framing the threat model must compose with.
- **Asset / actor framing** — the domain's "patient-as-asset" equivalent (driver and bystander for automotive, grid stability for utilities, market integrity for finance).
- **Worked examples** — at least one end-to-end model in the domain.

Then point `SKILL.md` § "Picking supplements" and § "References" at the new folder so the skill loads it on the right triggers, and (if relevant) extend `references/environments.md` § "Domain notes" with anything that's really an environment pattern rather than an industry one. No core skill changes are required — the contextual / operational / strategic scaffolding is industry-agnostic by design. The per-file walkthrough is in `industries/medical/README.md` § "How this folder is a template for other industries".

## File structure

```
threat-modeler/
├── LICENSE                              # Apache 2.0 license
├── README.md                            # This file
├── SKILL.md                             # Skill body (frontmatter + instructions); entry point loaded by Claude
├── assets/
│   ├── threat-model-template.md         # Blank threat model template
│   ├── threat-model.schema.json         # OWASP TML JSON schema (v1.0.2) — bundled for TM-BOM validation
│   ├── tm-bom-example.json              # Worked TM-BOM JSON example (OWASP TML schema)
│   ├── risk-registry-template.md        # Blank risk registry template (workflow B output)
│   ├── risk-registry.schema.json        # JSON schema for the risk registry
│   ├── risk-registry-example.json       # Worked risk-registry example
│   └── security-catalog-index.json      # Offline CAPEC + CWE id→title index for the hook's membership/title check — GENERATED CACHE, not committed; lazy-built by scripts/build-catalog-index.py --if-missing on first use
├── scripts/
│   ├── cvss-calc.py                     # CVSS 3.x / 4.0 calculator (thin wrapper around the `cvss` PyPI library)
│   ├── build-catalog-index.py           # Lazy-builds assets/security-catalog-index.json from the official MITRE CAPEC + CWE XML (--if-missing; stdlib only)
│   ├── verify-refs.py                   # Pre-ship reference verifier: Tier 1 offline (lazy-builds the index on first run) + Tier 2 live (--online: MITRE / NVD / ATT&CK)
│   └── requirements.txt                 # `cvss>=3.0` — install with `pip install -r scripts/requirements.txt`
├── references/                          # Industry-agnostic methodology — the core skill
│   ├── capec.md                         # CAPEC attack pattern catalog guidance
│   ├── centric-methods.md               # Entry-point taxonomy (asset / data / flow / process / etc.)
│   ├── data-centric.md                  # Data-centric threat modeling (NIST SP 800-154)
│   ├── dfd-mermaid.md                   # Data flow diagrams in Mermaid syntax
│   ├── environments.md                  # Per-environment trust-boundary patterns + domain notes
│   ├── manifesto.md                     # Threat Modeling Manifesto principles
│   ├── methodologies.md                 # Hybrid framing, system-type matrix; STRIDE, PASTA, LINDDUN, etc.
│   ├── non-dfd-models.md                # Sequence / swim-lane and state diagrams in Mermaid
│   ├── risk-rating.md                   # Workflow A — base CVSS vector construction, TM-BOM `risks[]` derivation
│   ├── risk-registry.md                 # Workflow B — environmental scoring + residual-risk acceptance
│   ├── stpa.md                          # STPA — safety + security joint hazard analysis
│   ├── stride-prompts.md                # STRIDE per-element prompts and checklists
│   ├── tm-bom.md                        # TM-BOM (OWASP TML JSON) emission procedure and schema mapping
│   └── validation.md                    # Threat model validation and review guidance
├── industries/                          # Optional, deletable industry vertical packs
│   └── medical/                         # The worked-example vertical (medical devices / PACS / DICOM / IoMT)
│       ├── README.md                    # Vertical entry point + per-file index + how to build another vertical
│       ├── domain-notes.md              # §1 context fields, layer mix, patient-as-asset, regulators, TIR57 workflow
│       ├── risk-rating.md               # Clinical-context CVSS rubric (extends workflow A); ISO 14971 / AAMI TIR57 view (lives in workflow B's risk registry)
│       ├── regulations.md               # Per-regulation clause crosswalks (FDA 524B / 2023, IEC 81001-5-1 / 62304 / 62443-4-1, ISO 14971, AAMI TIR57, HIPAA, MDR / IVDR, MDCG 2019-16)
│       └── worked-examples.md           # PACS DFD, data-centric pass, infusion-pump diagrams, per-element STRIDE
├── agents/                              # Optional Claude Code companion — see agents/README.md
│   ├── README.md                        # What this is, how to install, why it isn't bundled into SKILL.md
│   └── threat-model-critic.md           # Read-only subagent: independent pre-ship critique against the manifesto failure-mode catalog
├── hooks/                              # Optional Claude Code companion — see hooks/README.md
│   ├── README.md                        # What this is, how to install, why it isn't bundled into SKILL.md
│   ├── validate-threat-artifact.py      # PostToolUse hook: CAPEC/CWE membership+title, CVE / CVSS-score / JSON-schema checks at write time
│   └── settings.snippet.json            # Drop-in ~/.claude/settings.json snippet that wires the hook to Write|Edit
└── workflows/                          # Optional Claude Code companion — see workflows/README.md
    ├── README.md                        # What this is, when to run it vs. the critic, why it's a template
    └── threat-enum-and-verify.workflow.js  # Escalation-tier dynamic workflow: per-element STRIDE fan-out + one-verifier-per-failure-mode panel
```

The core skill — `SKILL.md`, every file under `references/`, and `assets/` — must all be present at these paths for the skill to function correctly; `SKILL.md` references them by relative path. The `industries/` tree is **optional**: each vertical pack is self-contained and loaded only when a system matches its domain. Deleting `industries/` (or any single vertical under it) leaves the core skill fully functional. The `agents/`, `hooks/`, and `workflows/` trees are **also optional and Claude Code-specific**: the skill is fully portable to Claude.ai and the API without them — see "Optional Claude Code companion" below.

## Install

The skill name (in `SKILL.md` frontmatter) is `threat-modeler`. Anthropic's convention is that the skill directory name matches the skill name, so install this repository under that directory:

```sh
# user-scoped
git clone https://github.com/tmart234/threat-model-claude-skill ~/.claude/skills/threat-modeler

# project-scoped
git clone https://github.com/tmart234/threat-model-claude-skill .claude/skills/threat-modeler
```

If you cloned with the default directory name (`threat-model-claude-skill/`), rename it to `threat-modeler/` so the skill loader picks it up.

This is a single-skill repository: the repo root *is* the skill directory, so `README.md`, `LICENSE`, and `.git/` sit alongside `SKILL.md` after cloning. That is expected and harmless — the skill loader reads only `SKILL.md` and the `references/`, `assets/`, and `industries/` files it links; it never loads `README.md`, so there is nothing to delete. (`industries/medical/README.md` is the medical pack's entry point and *is* linked from `SKILL.md`, so it loads on demand like any other reference file.)

## Optional Claude Code companion

Three opt-in extras live under `agents/`, `hooks/`, and `workflows/`. All are **Claude Code-only** and **not part of the portable skill** — `SKILL.md` does not depend on them, so the skill works identically on Claude.ai and the API whether they're installed or not. They harden the weakest points in any artifact-producing skill: review-by-author, reference hallucination, and (at scale) single-context laziness and goal drift.

- **`agents/threat-model-critic.md`** — a read-only subagent (tools: `Read`, `Grep`, `Glob` only — no `Edit`, no `Write`, no `Bash`) that runs an independent pre-ship critique against `references/manifesto.md` § "Failure-mode catalog" and the Q4 conformance checks in `references/validation.md`. `SKILL.md` already tells Claude to do this self-review pass; the agent exists because review-by-author is the weakest review — the model that wrote a padded asset list is the least likely model to flag it. Invoke it after a draft exists with *"use the threat-model-critic agent to review the draft at `<path>`"* and it returns a single markdown punch list grouped by **Blocking / Should-fix / Nits**. Install: copy `agents/threat-model-critic.md` into `~/.claude/agents/` (user-scoped) or `.claude/agents/` (project-scoped). Full notes in `agents/README.md`.

- **`hooks/validate-threat-artifact.py`** — a `PostToolUse` hook on `Write|Edit` that validates threat-model artifacts at write time and surfaces problems to Claude as same-turn feedback. It checks (a) **CAPEC / CWE membership + title** against the offline catalog index (`assets/security-catalog-index.json`): the cited ID must exist in the MITRE catalog, and any parenthetical label must match the catalog's canonical title — catching not just `CAPEC-9999`-style hallucinations but the more common *real ID with the wrong meaning* (`CAPEC-60 (SQL Injection)` when CAPEC-60 is "Reusing Session IDs"); the index is a generated cache (lazy-built on first run of `verify-refs.py`, not shipped), and when it's absent the hook degrades to a CAPEC plausibility ceiling and points at the one-time build, (b) CVE-year sanity, (c) CVSS-vector ↔ nearby-score consistency (computes the score with `scripts/cvss-calc.py` and flags mismatches with the corrective command), and (d) TM-BOM / risk-registry JSON validity against `assets/threat-model.schema.json` and `assets/risk-registry.schema.json` via `check-jsonschema`. The hook never blocks (exit 0); it only warns. It short-circuits cheaply on files that aren't threat-model artifacts so the cost on unrelated edits is negligible. `SKILL.md`'s discipline ("verify CAPEC / CWE / CVE IDs against the live catalog", "run `cvss-calc.py`") is model-level — Claude has to remember it. This hook is harness-level — it runs deterministically every time and can't be talked around. The two are complementary, not redundant. Install: merge `hooks/settings.snippet.json` into `~/.claude/settings.json` (paths in the snippet assume the skill is at `~/.claude/skills/threat-modeler/`). Optional deps: `pip install -r scripts/requirements.txt` for CVSS checks; `pip install check-jsonschema` for JSON schema checks. The offline CAPEC/CWE index is a generated cache, not shipped in the repo: it's lazy-built on first run of `scripts/verify-refs.py` (or `scripts/build-catalog-index.py --if-missing`), which needs network once — run `build-catalog-index.py` without `--if-missing` to force a refresh when MITRE publishes a new catalog version. A deeper, on-demand pre-ship pass (including live confirmation against MITRE / NVD / ATT&CK) is available via `scripts/verify-refs.py --online`. Full notes in `hooks/README.md`.

- **`workflows/threat-enum-and-verify.workflow.js`** — a [dynamic workflow](https://code.claude.com/docs/en/claude-code-on-the-web) for the **escalation tier** (regulated / safety-critical / multi-tenant / sector-targeted). It fans STRIDE-Per-Element out across the DFD (one clean context per element), synthesizes the results into one ID space, then runs an adversarial panel of one verifier per manifesto failure mode before a skeptic culls false positives — defeating the agentic-laziness, self-preferential-bias, and goal-drift failure modes that a single long context falls into on a large model. It is the *superset* of `agents/threat-model-critic` — Phase 3 is a parallelized decomposition of that single-pass procedure (panel = the catalog scan, one verifier per failure mode; a separate verifier = the Q4 / systems-faithfulness / ID-chain lenses), so no check runs twice. Run one **or** the other by stakes, never both; on the MVP tier it gates itself out. It ships as a **template** Claude adapts per run, not a script to execute verbatim. Full notes — including the MVP-vs-escalation decision table — in `workflows/README.md`.

All three companion pieces follow the same rule the rest of the repo follows: deletable, self-contained, no upstream dependency. The skill stays portable; Claude Code users get extra layers of write-time enforcement, independent review, and — at the escalation tier — parallel enumeration.

## License

Apache 2.0 — see `LICENSE`.
