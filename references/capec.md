# CAPEC — using the attack-pattern catalog in a hybrid threat model

> **Last verified**: 2026-05 against the live CAPEC catalog (capec.mitre.org). CAPEC IDs and CWE references in this file were spot-checked at that date; the catalog updates regularly, so re-confirm pattern numbers when citing. Re-verify quarterly or whenever a referenced pattern is added/retired.
> **Sources paraphrased**: MITRE CAPEC (public domain) and MITRE CWE (public domain). Cite the upstream pattern ID directly in any output that references it — paraphrasing pattern names and CWE numbers in this file does not require attribution per upstream license, but the threat-model artifact this skill produces should still cite `MITRE CAPEC` and `MITRE CWE` once in its references section.

> **Related**: ← `SKILL.md` • `stride-prompts.md` (STRIDE is the input to the CAPEC chain) • `centric-methods.md` (CAPEC is a characterization layer, not an entry point) • `methodologies.md` § "The hybrid layout" (CAPEC's place in the operational stratum). Industry-specific CAPEC guidance (e.g. for medical-device / DICOM / HL7 work) lives in the relevant `industries/<industry>/` pack — for medical, `industries/medical/domain-notes.md`.

This file is the working reference for CAPEC (Common Attack Pattern Enumeration and Classification, MITRE) inside this skill's hybrid output. CAPEC is one of the operational-stratum characterization layers (see `methodologies.md` § "The hybrid layout"). It is **not** an entry point — you don't enumerate threats from CAPEC; you map already-enumerated threats to CAPEC patterns to make them concrete and traceable.

CAPEC's distinctive design-time payoff over MITRE ATT&CK: each CAPEC pattern references the **CWE** weaknesses it exploits, which gives you a chain from the abstract STRIDE category to a concrete weakness (a specific CWE) to a known mitigation. ATT&CK doesn't provide that chain at design time (it's a TTP catalog for ops). Surface and use the chain explicitly.

CAPEC site: https://capec.mitre.org/

## The chain that makes CAPEC worth citing

The threat-table column order in this skill's hybrid output is:

```
STRIDE  →  CAPEC pattern  →  CWE(s) the pattern exploits  →  Mitigation
```

Without the CAPEC and CWE columns, mitigations are derived ad-hoc from the threat sentence. With them, each mitigation traces to a specific catalogued weakness. This is what makes derived security requirements (`SR-001`, `SR-002`, ...) traceable to a known CWE rather than just to a free-text threat description.

Worked chain:

| STRIDE | Threat | CAPEC | CWE(s) | Mitigation |
|--------|--------|-------|--------|------------|
| Spoofing | Attacker spoofs a trusted service identity to deliver malicious data | CAPEC-151 (Identity Spoofing); child CAPEC-21 (Exploitation of Trusted Identifiers) | CWE-287 (Improper Authentication), CWE-290 (Authentication Bypass by Spoofing) | mTLS; pin the service identity to a certificate |
| Elevation | Attacker injects SQL via management interface to escalate | CAPEC-66 (SQL Injection) | CWE-89 (SQL Injection) | Parameterized queries; ORM with bound parameters; least-privilege DB role |
| Tampering | Attacker overflows a protocol parser to modify execution | CAPEC-100 (Overflow Buffers); CAPEC-46 (Overflow Variables and Tags) | CWE-119 (Improper Restriction of Operations within Bounds), CWE-787 (Out-of-bounds Write) | Bounds-checked parsing; memory-safe language for parser; fuzz-test the parser |

The columns to the right of each CAPEC ID come from CAPEC itself (each pattern lists its CWEs and typical mitigations). Don't reinvent them; cite them.

## Three CAPEC abstraction levels — which to cite when

The abstraction level is **modeler bookkeeping**, not a column the user has to read. Pick the level using the SDLC-stage rule below and emit only the CAPEC ID in the threat row. The one exception: when no Detailed pattern exists for a domain-specific protocol (Modbus, OPC, a proprietary device protocol), drop to the closest Standard or Meta pattern and footnote the row with `(closest pattern; no Detailed available)` so a downstream reviewer knows the choice was forced rather than lazy. Don't make users figure out Meta-vs-Standard-vs-Detailed themselves.

CAPEC patterns come at three abstraction levels. Citing the wrong level is a common mistake: too abstract makes the citation decorative; too detailed claims more knowledge of the implementation than the threat model has.

| Level | What it is | Cite when… | Examples |
|-------|------------|------------|----------|
| **Meta** | Broad, technology-independent attack patterns | Early architecture review; you don't yet know the implementation; you want stratum-level coverage | CAPEC-156 (Engage in Deceptive Interactions), CAPEC-118 (Collect and Analyze Information), CAPEC-225 (Subvert Access Control) |
| **Standard** | More specific; technology-aware but not technology-locked | Mid-design; protocol or component class is known; multiple implementations possible | CAPEC-151 (Identity Spoofing), CAPEC-66 (SQL Injection), CAPEC-100 (Overflow Buffers), CAPEC-176 (Configuration/Environment Manipulation) |
| **Detailed** | Concrete, technology-specific or step-specific | Component-level review; you know the parser / protocol / library; implementation details exist | CAPEC-7 (Blind SQL Injection), CAPEC-46 (Overflow Variables and Tags), CAPEC-470 (Expanding Control over the Operating System from the Database) |

**Rule of thumb tied to SDLC stage**:

- **Pre-architecture / requirements review** → Meta only. The model can't support more.
- **Architecture / design review** → Standard. This is where most threat models live; the system's components and data flows are known but implementation isn't locked.
- **Pre-implementation / component review** → Standard + Detailed where the implementation is specified.
- **Code review (validation pass, see `centric-methods.md` § Code-centric)** → Detailed. By this point you can see the parser, the framework, the DB driver.

If unsure, **cite the Standard pattern and link to the Detailed children**. That's honest about what the threat model knows while leaving the trail for component-level follow-up.

## Two CAPEC views — which to enter from

CAPEC organizes patterns under two top-level views. For threat modeling, enter from the right one for the question you're answering.

- **CAPEC-1000: Mechanisms of Attack.** Groups patterns by *what the attacker does*. This is the entry point for STRIDE-driven threat modeling — the categories below map roughly to STRIDE (see the mapping in the next section).
- **CAPEC-3000: Domains of Attack.** Groups patterns by *where the attack happens*: Software (CAPEC-513), Hardware (CAPEC-515), Communications (CAPEC-512), Supply Chain (CAPEC-437), Social Engineering (CAPEC-403), Physical Security (CAPEC-514). Useful for embedded / ICS / hardware modeling that crosses multiple domains.

Practical pattern: walk Mechanisms first (STRIDE-aligned, finds the bulk of patterns), then walk Domains for any domain not covered by the contextual core (almost always: Hardware, Supply Chain, Physical Security for embedded/ICS).

## STRIDE → CAPEC mapping

These are the most-cited parent patterns per STRIDE category. Walk down to children as the implementation detail allows. **Most threat models will cite Standard-level parents**; the children listed are illustrative starting points.

### Spoofing (Authentication violation)

Mechanisms-of-Attack root: **CAPEC-156 (Engage in Deceptive Interactions)**.

| CAPEC | Level | Use for |
|-------|-------|---------|
| CAPEC-151 (Identity Spoofing) | Standard | Impersonating an external entity, certificate forgery |
| CAPEC-148 (Content Spoofing) | Meta | Tampering with content the user/process trusts (manipulated documents or images) |
| CAPEC-21 (Exploitation of Trusted Identifiers) | Standard | Replayed session tokens, reused API keys, identifiers used without TLS pinning |
| CAPEC-194 (Fake the Source of Data) | Standard | Forged sensor readings, spoofed telemetry, fake firmware-update server |
| CAPEC-89 (Pharming) | Detailed | DNS / hosts manipulation to redirect to attacker server |

CWEs commonly chained: CWE-287 (Improper Authentication), CWE-290 (Auth Bypass by Spoofing), CWE-291 (Reliance on IP Address for Authentication), CWE-294 (Auth Bypass by Capture-replay).

### Tampering (Integrity violation)

Mechanisms roots: **CAPEC-255 (Manipulate Data Structures)**, **CAPEC-262 (Manipulate System Resources)**, **CAPEC-152 (Inject Unexpected Items)**.

| CAPEC | Level | Use for |
|-------|-------|---------|
| CAPEC-176 (Configuration/Environment Manipulation) | Standard | Device config tampering, env-var override, plist/registry tampering |
| CAPEC-153 (Input Data Manipulation) | Standard | Modified data in transit, structured-field manipulation |
| CAPEC-100 (Overflow Buffers) | Standard | Protocol parser overflow, image decoder overflow (JPEG2000, PNG, etc.) |
| CAPEC-46 (Overflow Variables and Tags) | Detailed | Specific tag/length overflow in TLV-style protocols |
| CAPEC-441 (Malicious Logic Insertion) | Standard | Firmware compromise, OTA-update payload tampering, signed binary substitution |
| CAPEC-438 (Modification During Manufacture) | Standard | Supply-chain tampering of devices before delivery |
| CAPEC-548 (Contaminate Resource) | Standard | Poisoning a shared store (training data, signed-package cache, DNS cache) |
| CAPEC-271 (Schema Poisoning) | Detailed | Schema/contract tampering (XSD, OpenAPI, GraphQL introspection abuse) |

CWEs: CWE-345 (Insufficient Verification of Data Authenticity), CWE-353 (Missing Support for Integrity Check), CWE-494 (Download of Code Without Integrity Check), CWE-119/-787 (bounds errors).

### Repudiation (Non-repudiation / accountability violation)

CAPEC coverage of repudiation specifically is thin — most repudiation findings cite **Tampering** patterns against logs:

| CAPEC | Level | Use for |
|-------|-------|---------|
| CAPEC-93 (Log Injection-Tampering-Forging) | Standard | Forged or altered audit log entries |
| CAPEC-81 (Web Logs Tampering) | Detailed | Specifically web-server log manipulation |
| CAPEC-571 (Block Logging to Central Repository) | Detailed | Disrupting log forwarding to deny correlation |
| CAPEC-268 (Audit Log Manipulation) | Standard | General audit-log tampering |

CWEs: CWE-117 (Improper Output Neutralization for Logs), CWE-778 (Insufficient Logging), CWE-779 (Logging of Excessive Data), CWE-223 (Omission of Security-Relevant Information).

### Information Disclosure (Confidentiality violation)

Mechanisms root: **CAPEC-118 (Collect and Analyze Information)**.

| CAPEC | Level | Use for |
|-------|-------|---------|
| CAPEC-117 (Interception) | Standard | Eavesdropping on un-TLS'd protocol traffic, wireless capture |
| CAPEC-150 (Collect Data from Common Resource Locations) | Standard | Sensitive data in logs / cores / temp files / debug output / telemetry |
| CAPEC-189 (Black Box Reverse Engineering) | Standard | Side-channel inference (timing, power), ML model extraction |
| CAPEC-188 (Reverse Engineering) | Meta | Firmware extraction from device, binary analysis to recover keys/secrets |
| CAPEC-545 (Pull Data from System Resources) | Standard | API enumeration, sequential-ID harvesting (IDOR-adjacent) |
| CAPEC-37 (Retrieve Embedded Sensitive Data) | Detailed | Hardcoded secrets in firmware/binaries/containers |

CWEs: CWE-200 (Exposure of Sensitive Information), CWE-319 (Cleartext Transmission), CWE-311 (Missing Encryption), CWE-532 (Insertion of Sensitive Info into Log File), CWE-798 (Use of Hard-coded Credentials).

### Denial of Service (Availability violation)

Mechanisms root: **CAPEC-262 (Manipulate System Resources)** for resource attacks; **CAPEC-227 (Sustained Client Engagement)** for protocol exhaustion.

| CAPEC | Level | Use for |
|-------|-------|---------|
| CAPEC-262 (Manipulate System Resources) | Meta | Memory/handle/connection-pool exhaustion — cite the matching child below (CAPEC-125 / CAPEC-130) where it fits. (The former *Deplete Resources* parent pattern, ID 119, is **deprecated** in current CAPEC; don't cite it.) |
| CAPEC-125 (Flooding) | Standard | Network-layer flooding, protocol-association flooding, syslog flooding |
| CAPEC-130 (Excessive Allocation) | Standard | Decompression bombs, billion laughs, oversized protocol payloads |
| CAPEC-227 (Sustained Client Engagement) | Standard | Slowloris-style attacks against web frontends |
| CAPEC-2 (Inducing Account Lockout) | Detailed | Triggering lockout policies to deny legitimate access |

CWEs: CWE-400 (Uncontrolled Resource Consumption), CWE-770 (Allocation Without Limits), CWE-834 (Excessive Iteration), CWE-409 (Improper Handling of Highly Compressed Data).

### Elevation of Privilege (Authorization violation)

Mechanisms root: **CAPEC-225 (Subvert Access Control)**, plus **CAPEC-152 (Inject Unexpected Items)** for code-injection paths to EoP.

| CAPEC | Level | Use for |
|-------|-------|---------|
| CAPEC-233 (Privilege Escalation) | Meta | General EoP framing |
| CAPEC-122 (Privilege Abuse) | Standard | Using legitimate privileges in unintended ways |
| CAPEC-114 (Authentication Abuse) | Standard | Using auth in ways outside intended use |
| CAPEC-115 (Authentication Bypass) | Standard | Skipping authentication entirely (missing checks at boundaries) |
| CAPEC-1 (Accessing Functionality Not Properly Constrained by ACLs) | Standard | IDOR, missing authz checks, broken access control |
| CAPEC-242 (Code Injection) | Standard | RCE paths from input → execution |
| CAPEC-66 (SQL Injection) | Standard | DB injection → data extraction or RCE |
| CAPEC-88 (OS Command Injection) | Standard | Shelling out from web/management interface |
| CAPEC-549 (Local Execution of Code) | Detailed | Specifically local code execution after foothold |

CWEs: CWE-285 (Improper Authorization), CWE-269 (Improper Privilege Management), CWE-863 (Incorrect Authorization), CWE-732 (Incorrect Permission Assignment), CWE-22 (Path Traversal), CWE-94 (Improper Control of Generation of Code), CWE-89 (SQLi), CWE-78 (OS Command Injection).

## Picking the right CWE

The CWE in a threat row is not an independent judgment call — pick the CAPEC, then take the CWE from it. But the relationship is **one-to-many, not 1:1**: every CAPEC pattern has a *Related Weaknesses* section listing several CWEs (the pattern is general; it can exploit any of them), and any one CWE is referenced by many CAPECs. The row's `CWE` column carries **one primary CWE** — the weakness the specific threat in the `Threat` cell actually exploits — not the CAPEC's whole list.

Two rules narrow that list to the one CWE.

**1. Match the CWE to the threat sentence, not to the CAPEC.** The CAPEC lists several weaknesses because it is a general pattern; your threat cell is specific. Read the threat, then take the one Related Weakness whose mechanism matches it. A *"replayed session token"* threat mapped to CAPEC-21 (Exploitation of Trusted Identifiers) cites CWE-294 (Authentication Bypass by Capture-replay) — the Base weakness that matches replay — rather than a broad Class such as CWE-287 (Improper Authentication). When two weaknesses are *jointly* required to realise the threat (a chain), cite both and say so — CWE records these as `CanPrecede` / `CanFollow` (e.g. CWE-190 Integer Overflow `CanPrecede` CWE-787 Out-of-bounds Write).

**2. Cite at the Base level.** CWE is a hierarchy with four abstraction levels — **Pillar → Class → Base → Variant** — and every entry also carries a **Mapping** usage attribute (`Allowed` / `Allowed-with-Review` / `Discouraged` / `Prohibited`). Cite a **Base-level, `Allowed`** CWE by default:

| CWE level | Examples | Cite in a threat row? |
|-----------|----------|------------------------|
| **Pillar** | CWE-707 (Improper Neutralization), CWE-664 (Improper Control of a Resource Through its Lifetime), CWE-284 (Improper Access Control) | No — `Prohibited` for mapping; names a category, not a fixable defect |
| **Class** | CWE-287 (Improper Authentication), CWE-285 (Improper Authorization), CWE-119 (Improper Restriction of Operations within Bounds of a Memory Buffer), CWE-74 (Injection) | Avoid — usually `Discouraged`; too abstract to drive a mitigation. CWE-20 (Improper Input Validation) is the perennially over-cited example |
| **Base** | CWE-294 (Auth Bypass by Capture-replay), CWE-862 (Missing Authorization), CWE-787 (Out-of-bounds Write), CWE-89 (SQL Injection) | **Yes — the default.** Specific enough to carry actionable mitigations |
| **Variant** | CWE-467 (Use of sizeof() on a Pointer Type) | Only in a code-centric pass, where the implementation is visible |

If a CAPEC's Related Weaknesses lists only Class-level CWEs, walk *down* CWE's `ParentOf` tree to the Base child that matches the threat and cite that. If genuinely no Base CWE fits, cite the Class and footnote the row `(no Base-level CWE matches; Class cited)` — the same honesty rule as the closest-CAPEC-pattern fallback (§ "Honest about CAPEC coverage").

**Why Base, specifically.** The CWE column is not decoration — the chosen CWE's own **Potential Mitigations** and **Detection Methods** sections are what make the derived security requirement (`SR-###`) concrete and testable. A Pillar or Class CWE carries only generic mitigation text; a Base CWE's mitigations are specific enough to lift straight into an `SR`. Cite the CWE that earns its column.

**Reverse direction.** In a code-centric validation pass (`centric-methods.md` § Code-centric) you enter from the CWE — a scanner finding or a manual review result — and walk *up* `ChildOf` to the Class, then across to the CAPEC that references it. Same chain, entered from the weakness end.

## Don't anchor on this file — confirm, then verify

The tables in this file are a **search index, not an answer key.** The STRIDE → CAPEC mapping gets you to the right *neighbourhood*; it does not hand you the citation. The most common way the `CAPEC` / `CWE` columns go wrong is **anchoring** — lifting an ID straight from a table here, or from a worked example in `SKILL.md` or `industries/medical/worked-examples.md`, because it is in front of you, without checking that the pattern actually describes *this* threat.

**Confirm before you cite.** For every threat row:

1. **Read the pattern, don't pattern-match the row.** Check the actual CAPEC pattern's *Description* and *Execution Flow* against the mechanism in your threat sentence. "Spoofing → CAPEC-151" is wrong if the threat is a forged sensor reading (CAPEC-194) or a manipulated document (CAPEC-148) — the STRIDE category is not the pattern.
2. **Derive from the threat, not the category.** The citation must change when the threat changes. If every Spoofing row carries the same CAPEC, or two mechanically different threats carry an identical `CAPEC + CWE` pair, that is a copy smell — re-examine both rows.
3. **Never reuse the example IDs as defaults.** The IDs in the worked chains above and in `SKILL.md` (CAPEC-60 / CWE-294, CAPEC-151, CAPEC-66, CAPEC-100, …) illustrate the *format*; they are not fallbacks. A model whose IDs all trace back to the examples has not been threat-modelled.
4. **Cite the closest honest match, flagged.** When no pattern genuinely fits — common for domain protocols (§ "Honest about CAPEC coverage") — say so in the row instead of forcing a confident-looking wrong ID.

**Then verify the IDs.** Confirmation makes the *choice* defensible; it does not make the *ID real*. An assistant-proposed CAPEC / CWE / ATT&CK / D3FEND / CVE ID is a **hypothesis** — like the threat itself (`SKILL.md` § "The Four Question Framework") — and is wrong often enough that the artifact must not be relied on until each ID is checked against the live catalog:

- **Network available** — verify every cited ID before shipping. A CAPEC resolves at `https://capec.mitre.org/data/definitions/<n>.html`, a CWE at `https://cwe.mitre.org/data/definitions/<n>.html`. Confirm three things: the ID exists; its name and description match what the row claims; and the CWE appears in that CAPEC's *Related Weaknesses*. Correct or footnote any ID that fails. (ATT&CK techniques resolve at `attack.mitre.org`, D3FEND at `d3fend.mitre.org`.)
- **Offline** — live confirmation cannot run, but an **offline check still applies *if the index has been built***. CAPEC and CWE IDs can be confirmed against `assets/security-catalog-index.json` (a compact id→canonical-title map of the full MITRE CAPEC + CWE catalogs): the ID must *exist*, and its catalog title must *match the meaning the row claims*. This catches the most common error — a real-looking ID with the wrong meaning — with no network. The index is a **generated cache, not shipped in the repo**: it's lazy-built on first run of `scripts/verify-refs.py` (or `scripts/build-catalog-index.py --if-missing`), which needs network *once*. When it hasn't been built, the offline check degrades — CAPEC to a plausibility ceiling, CWE to unverified. ATT&CK / D3FEND / CVE have no offline index at all; mark those as **assistant-proposed, unverified** and record catalog verification as an explicit open item in §4 (Q4) for a reviewer to close before the model is used.

The IDs are not trustworthy on emission; they become trustworthy on verification. Treat that as part of producing the artifact, not optional polish.

**Tooling that operationalizes this** (Claude Code companion; optional, see `hooks/README.md`):

- `hooks/validate-threat-artifact.py` runs the offline CAPEC/CWE membership + title check automatically at write time (Tier 1), flagging a hallucinated or wrong-meaning ID in the same turn it is written.
- `scripts/verify-refs.py <artifact>` runs that same Tier-1 check over a finished artifact on demand, and `--online` adds Tier-2 live confirmation against the MITRE definition pages (CAPEC/CWE, flagging deprecated entries), the NVD REST API (CVE), and `attack.mitre.org` (ATT&CK techniques). Use it as the pre-ship verification pass.
- `scripts/build-catalog-index.py --if-missing` lazy-builds the offline index (the generated cache the two tools above consume); run it without `--if-missing` to force a rebuild when MITRE publishes a new catalog version.

## Domain-specific subset for embedded / ICS / hardware

For embedded, ICS, and hardware work the relevant CAPEC subset is small enough to keep in one place. This is the working set; cite from here first and reach for the broader catalog only when none fit.

| Threat scenario | CAPEC | Notes |
|-----------------|-------|-------|
| Firmware modification (unsigned / weak-signed) | CAPEC-441, CAPEC-185 (Malicious Software Download) | CWE-494 chain |
| Supply-chain compromise of device pre-delivery | CAPEC-438 (Modification During Manufacture), CAPEC-439 (Manipulation During Distribution) | Rarely fixable post-deployment — emphasize provenance / SBOM |
| Management interface auth bypass | CAPEC-115, CAPEC-114 | Map to CWE-287/-285 |
| Management interface SQLi | CAPEC-66 | CWE-89; parameterized queries |
| Management interface command injection | CAPEC-88, CAPEC-242 | CWE-78/-94 |
| Device config tampering (operator panel, exposed serial console) | CAPEC-176 | Often paired with physical-access threats |
| Sensitive data exfiltration via debug log / core dump / telemetry | CAPEC-150 | Maps to data-centric Output / Execution locations (`data-centric.md`) |
| Side-channel on cryptographic ops | CAPEC-189, CAPEC-188 | Power/timing/EM; relevant for embedded HSM-less devices |
| JTAG / debug-port exploitation | CAPEC-401 (Physically Hacking Hardware) | Domain: Hardware (CAPEC-515) |
| Hardware fault injection (glitching) | CAPEC-624 (Hardware Fault Injection) | Domain: Hardware |
| Wireless interception of telemetry / OTA traffic | CAPEC-117 | Often pair with CAPEC-194 (fake source) for active attacks |
| Decompression bomb / oversized payload | CAPEC-130 | Availability + safety implication if it wedges processing |
| Operator credential phishing | CAPEC-98 (Phishing) | Domain: Social Engineering (CAPEC-403) |

Industry-specific protocol CAPEC guidance — e.g. for medical-device / DICOM / HL7 work — lives in the relevant `industries/<industry>/` pack (for medical, `industries/medical/domain-notes.md`).

## Honest about CAPEC coverage

CAPEC has thorough coverage of:
- Web-application attack patterns (injection family, broken access control, session attacks)
- General network-protocol attack patterns
- Cryptographic / authentication misuse patterns
- Supply-chain and physical-attack patterns at a generic level

CAPEC has patchier or no coverage of:
- **Domain-specific protocol attacks** — clinical protocols (DICOM, HL7, FHIR, IHE profiles), ICS / OT protocols (Modbus, OPC, S7, DNP3, IEC 61850), proprietary device protocols. Often no Detailed pattern exists; the closest available is a Standard pattern (CAPEC-100, CAPEC-46) plus CAPEC-272 (Protocol Manipulation, Meta). Domain-of-attack view (CAPEC-3000) has Communications (CAPEC-512) but the specific protocols don't have dedicated patterns.
- **Embedded firmware specifics** beyond generic Hardware (CAPEC-515) coverage.
- **AI/ML attack patterns** — partial; supplement with OWASP LLM Top 10 and OWASP ML Security Top 10 (see `methodologies.md` § ML/AI).

**The honest framing for users**: when CAPEC has no Detailed pattern that matches your specific protocol or device class, **cite the closest Standard or Meta pattern and say so explicitly in the threat row**. That's still better than no CAPEC ID — the closest-fit pattern still points at the right CWE family and the right mitigation class. Don't waste time hunting for a pattern that doesn't exist.

Example threat-row note: *"CAPEC-272 (Protocol Manipulation, Meta) — no protocol-specific pattern exists; cited as closest abstract match. Detailed mitigation derived from CWE-345 (Insufficient Verification of Data Authenticity) and protocol-specific knowledge."*

## How CAPEC slots into the hybrid output

In a hybrid threat model with §2 split into three strata (see `methodologies.md` § "Three strata as default scaffolding"):

- **§2.1 Contextual stratum** — when the escalation threat table is in use (see `SKILL.md` § "Threat enumeration"), every row carries `CAPEC` and `CWE` columns (pick the CAPEC by SDLC stage, then take the CWE from the CAPEC's Related Weaknesses per § "Picking the right CWE" — don't choose it independently). This is where the chain starts. A minimum-viable model uses the six-column table (`ID / Element / STRIDE / Threat / Vector / Score`) and omits `CAPEC` / `CWE` — they come in as an escalation when a TM-BOM is emitted, §2.2 is produced, or the system is regulated / safety-critical.
- **§2.2 Operational stratum** — layers ATT&CK technique ID, kill-chain phase, CVE/CVSS, and detection / handoff notes onto threats already enumerated in §2.1. CAPEC and CWE are upstream — don't duplicate.
- **§3 Mitigation table** — derived security requirements (`SR-###`) cite the CWE the requirement closes; the CWE comes from the §2.1 row's `CWE` column.

Cross-stratum: a CAPEC pattern (in §2.1) bridges a contextual threat to an operational ATT&CK technique (in §2.2). Reference: *"T1 (Spoofing of service identity) — CAPEC-151 / CWE-287 in §2.1 — ATT&CK T1078 (Valid Accounts) in §2.2"*. One row per stratum, IDs chained across.

## Closing the loop with MITRE D3FEND on the defensive side

CAPEC + CWE + ATT&CK is the *offensive* chain — what the attacker does, the weakness they exploit, the technique they use in the wild. **MITRE D3FEND** completes the loop on the *defensive* side: a knowledge graph of countermeasure techniques (each with a `D3-XXX` ID) that's explicitly mapped to ATT&CK techniques. When the operational stratum (§2.2) carries an ATT&CK technique ID for a top threat, the corresponding mitigation in §3 should carry the matching D3FEND defensive technique ID — the same way the threat row carries CWE.

The cross-stratum chain becomes:

```
STRIDE  →  CAPEC  →  CWE  →  ATT&CK  →  D3FEND  →  Mitigation (SR-###)
              ↑offensive↑                  ↑defensive↑
```

Worked extension of the example above:

| Threat | CAPEC | CWE | ATT&CK | D3FEND | Mitigation |
|---|---|---|---|---|---|
| T1 — Spoofing of service identity via reused session token | CAPEC-151 (Identity Spoofing) | CWE-287 (Improper Authentication) | T1078 (Valid Accounts) | D3-MFA (Multi-factor Authentication), D3-CH (Credential Hardening) | SR-001: mTLS + identity pinning to certificate |
| T7 — Buffer overflow in a protocol PDU parser | CAPEC-100 (Overflow Buffers) | CWE-787 (Out-of-bounds Write) | T1203 (Exploitation for Client Execution) | D3-PSEP (Process Segment Execution Prevention), D3-EAL (Exception Handler Pointer Validation), D3-DLIC (Dynamic Library Loading Integrity Check) | SR-014: bounds-checked parser; fuzz suite `protocol_parser_fuzz_test`; DEP/ASLR enforced |
| T12 — Unsigned firmware accepted by update path | CAPEC-441 (Malicious Logic Insertion) | CWE-494 (Download of Code Without Integrity Check) | T1542.001 (Pre-OS Boot: System Firmware) | D3-FBV (File Content Rules), D3-EAL (Boot loader integrity) | SR-022: signed-firmware verification with hardware root of trust |

**When to populate D3FEND.** The same SDLC rule as CAPEC applies: cite D3FEND when the operational stratum (§2.2) is being produced and the threat carries an ATT&CK technique ID. Don't add D3FEND IDs to threats that don't have ATT&CK IDs — D3FEND's value comes from the mapping, not from its own taxonomy. For a minimum-viable threat model with no §2.2, skip D3FEND entirely; the STRIDE → property → mitigation table in `stride-prompts.md` is sufficient.

**Honest about D3FEND coverage.** D3FEND's mappings to ATT&CK are good for enterprise / network / endpoint techniques and patchier for ICS, mobile, and embedded-firmware techniques where ATT&CK itself has lighter coverage. For embedded / ICS / IoT-specific techniques (proprietary-protocol attacks, OTA-update attacks on MCU-class devices), expect the closest-mapped D3FEND technique to be one or two abstraction levels up from the actual control. Cite the closest match and note the gap in the row, the same way CAPEC handles missing Detailed patterns (§ "Honest about CAPEC coverage").

D3FEND knowledge graph: https://d3fend.mitre.org/

**Cross-reference with NIST CSF.** D3FEND techniques map roughly onto the NIST CSF Protect / Detect / Respond / Recover functions (`stride-prompts.md` § "NIST CSF function — Protect / Detect / Respond / Recover"). D3FEND has a "Harden / Detect / Isolate / Deceive / Evict / Restore" classification of its own which is finer-grained than CSF; for regulator-facing artifacts, lead with CSF (it's what reviewers cite) and use D3FEND IDs as the technical anchors below the CSF tag.
