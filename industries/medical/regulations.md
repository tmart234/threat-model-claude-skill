# Medical-device regulations — clause crosswalks to the threat-model artifact

> **Last verified**: 2026-05. The standards and regulations covered here are all under active revision. IEC 81001-5-1 is on Edition 1 (2021); IEC 62304 has been on 2006 + AMD1:2015 for a decade but a major revision is in committee draft. ISO 14971 stands at the 2019 edition; AAMI TIR57 at 2023. The FDA *Cybersecurity in Medical Devices* final guidance dates to 2023 (operationalizing FD&C Act Section 524B, enacted December 2022). MDR (EU 2017/745) and IVDR (EU 2017/746) are in force; MDCG 2019-16 is on Rev. 1 (2020). The HIPAA Security Rule NPRM of December 2024 was still in rulemaking at last check — re-verify status against the OCR site before relying on its strengthened encryption / MFA / vulnerability-scanning / network-segmentation provisions in a submission. Re-confirm edition years and clause numbering against the IEC store, ISO store, AAMI catalog, eur-lex.europa.eu, fda.gov/media, and ecfr.gov before citing in a regulatory deliverable.
> **Sources paraphrased**: IEC 81001-5-1:2021, IEC 62304:2006/AMD1:2015, IEC 62443-4-1:2018, ISO 14971:2019, AAMI TIR57:2023 (all proprietary standards — clause numbers and lifecycle-activity names paraphrased, no direct quotes). US FDA *Cybersecurity in Medical Devices: Quality System Considerations and Content of Premarket Submissions* (2023, US government work — guidance section names paraphrased freely). FD&C Act § 524B as amended by Consolidated Appropriations Act 2023 § 3305 (US public law). HIPAA Security Rule, 45 CFR Part 164 Subpart C, and Breach Notification Rule, 45 CFR Part 164 Subpart D (US government work). HIPAA Security Rule NPRM (89 FR 101218, December 2024 — proposed rule, may have advanced; verify current status). EU MDR (Regulation 2017/745) and IVDR (Regulation 2017/746); MDCG 2019-16 Rev. 1 (2020) *Guidance on Cybersecurity for medical devices*. No substantive direct quotes from any proprietary standard in this file.

> **Related**: ← `industries/medical/README.md` • `domain-notes.md` (§1 context, regulators index, Four Questions ↔ TIR57 workflow) • `risk-rating.md` (ISO 14971 / TIR57 `severity × P1 × P2` numeric mapping; clinical-context CVSS rubric) • `worked-examples.md`. Generic core: `SKILL.md` § "Picking supplements" • `references/methodologies.md` (strategic stratum) • `references/risk-rating.md` (workflow A — base CVSS vector this file's regulatory views compose over) • `references/risk-registry.md` (workflow B — environmental scoring + deployment-time TIR57 `P2` composition) • `references/tm-bom.md` (`data_sensitivity` enum, PHI as a value).

This file is the **regulatory crosswalk** layer of the medical pack. For each in-scope standard or regulation, it answers one question: *what does this regulation expect to find in the threat-model artifact?* That is deliberately narrow. The pack's sibling files own the upstream and downstream context:

- The **safety-risk numeric mapping** (`severity × P1 × P2`, clinical-context CVSS) lives in `risk-rating.md`. This file references it but does not re-derive it.
- The **Four Questions ↔ TIR57 / ISO 14971 joint workflow** lives in `domain-notes.md` § "Four Questions ↔ TIR57". This file references it but does not redraw the table.
- The **§1 context fields** (device class, intended use, invasiveness, etc.) live in `domain-notes.md` § "Medical-device §1 context". This file uses them as inputs to its crosswalks.

This file loads with the rest of the medical pack — same load rule as `domain-notes.md` and `risk-rating.md`. Medical devices are regulated by default; the only question is *which* regulator(s) the artifact is being read against, not whether the clauses apply. Whether a submission is in flight or not changes which table cells are cited most often in §2.3 prose, but does not change whether the crosswalks shape §1 prose, §3 `SR-###` labeling, and the §4 next-review trigger. An internal-only threat-model exercise on a medical device is the *predecessor* to a submission, not an alternative to one — write it so the eventual submission lead can resolve it against this file.

## Regulatory landscape at a glance

| Regulation / standard | Issuing body | Jurisdiction | What it gives the threat model |
|---|---|---|---|
| **FD&C Act § 524B** | US Congress / FDA | US | The statutory baseline that *requires* a cybersecurity plan, SBOM, and post-market vulnerability monitoring for any "cyber device" submission. |
| **FDA premarket cybersecurity (2023 final)** | US FDA CDRH | US | The operational expectation under § 524B — the content blocks a submission must contain. |
| **IEC 81001-5-1:2021** | IEC | International | Security-activities-in-the-product-lifecycle requirements — the medical-device profile of IEC 62443-4-1. |
| **IEC 62443-4-1:2018** | IEC / ISA | International | The IACS secure-product-development foundation 81001-5-1 builds on. |
| **IEC 62304:2006/AMD1:2015** | IEC | International | Software lifecycle and software-safety classification (Class A / B / C); the safety frame security risk control composes with. |
| **ISO 14971:2019** | ISO | International | Device risk management — the common language all the others express risk in. |
| **AAMI TIR57:2023** | AAMI | US (referenced globally) | The cyber-to-safety bridge (`P1 × P2`); how cyber threats become 14971 hazardous situations. |
| **HIPAA Security Rule** (45 CFR 164 Subpart C) | HHS OCR | US | The PHI custody requirements — administrative / physical / technical safeguards. |
| **MDR (EU 2017/745) / IVDR (EU 2017/746)** | European Commission | EU | The General Safety and Performance Requirements (Annex I §17 — software cybersecurity). |
| **MDCG 2019-16 Rev. 1 (2020)** | EU MDCG | EU | The EU operational guidance for cybersecurity — the European parallel to FDA 2023. |

## FDA Section 524B — "cyber device" statutory requirement

Section 524B of the Food, Drug, and Cosmetic Act (added by the Consolidated Appropriations Act, 2023 § 3305) makes cybersecurity a **statutory** condition of premarket clearance for any device meeting the "cyber device" definition: (1) includes software validated, installed, or authorized by the sponsor, (2) has the ability to connect to the internet, and (3) contains technological characteristics that could be vulnerable to cybersecurity threats. The submission must contain a cybersecurity plan covering monitoring, identification, and response of post-market vulnerabilities, demonstrate reasonable assurance that the device is cyber-secure (design and post-market), and include an SBOM. § 524B reaches existing 510(k), De Novo, PMA, and similar pathways — it is not optional.

| § 524B requirement | Threat-model artifact location |
|---|---|
| Cyber-device determination (internet-connectable, software, vulnerable characteristics) | §1 device class + Round 1.5 connectivity / runtime fields + DFD trust zones |
| Cybersecurity plan (post-market monitoring / identification / response) | §3 derived security requirements (`SR-###`) + §4 next-review trigger + changelog |
| SBOM | Out of scope for this skill — link the SBOM from §1; OWASP CycloneDX / SPDX is the canonical companion |
| Reasonable assurance of cyber safety / effectiveness | §3 risk register + the ISO 14971 / TIR57 view in `risk-rating.md` (the regulator-facing "if the attacker wins, does the safety case hold?" reading) |

## FDA premarket cybersecurity guidance (2023 final)

The 2023 final guidance — *Cybersecurity in Medical Devices: Quality System Considerations and Content of Premarket Submissions* — is the operational expectation under § 524B. Its **Secure Product Development Framework (SPDF)** framing replaces the 2018 draft's "tiered" approach. The guidance enumerates the content blocks a premarket submission's cybersecurity section is expected to contain; reviewers read for them by name. The skill produces several of them directly and is the source artifact for several more.

| FDA 2023 content block | Threat-model artifact location |
|---|---|
| Security risk assessment (with the cybersecurity / safety integration) | §2.1 + §3 risk register + the ISO 14971 / TIR57 mapping in `risk-rating.md` |
| Threat model | §2.1.a STRIDE-Per-Element + §2.1.b supplements + §2.1.c LINDDUN / AI where applicable |
| Cybersecurity controls (the SPDF security-design output) | §3 mitigation table + `SR-###` derived requirements |
| Security architecture views (multi-patient, multi-user views; global system view; updateability / patchability view) | DFD (`references/dfd-mermaid.md`) + Round 1.5 environment / ownership notes + sequence / state diagrams (`references/non-dfd-models.md`) when warranted |
| SBOM | Out of scope for the skill — link the SBOM artifact from §1 |
| Vulnerability assessment | §2.2 operational stratum (CAPEC → CWE → ATT&CK chain) + §4 next-review trigger |
| Cybersecurity testing | Out of scope for the skill (penetration / fuzz / hardening tests) — the threat model is the input artifact; cite test reports from §3 derived requirements |
| Labeling for security (user-facing security info, default settings, update procedures) | §3 derived requirements (operator-facing controls) + §1 user-role notes |

When a submission lead asks "where is the threat model in our cybersecurity section?" the answer points back at this artifact — the skill's markdown plus the TM-BOM JSON (when emitted) plus the SBOM (linked from §1). Match the FDA 2023 names verbatim in §1 prose so the reviewer's checklist resolves on first read.

## IEC 81001-5-1:2021

IEC 81001-5-1 is the medical-device profile of IEC 62443-4-1. It is structured as a set of lifecycle-activity clauses; each clause is a process gate the manufacturer's quality system must demonstrate. The threat-model artifact is one output of several of those gates — name the clauses in §1 prose so an 81001-5-1 auditor can resolve them. (For an organization already certified to IEC 62443-4-1, the same evidence usually satisfies both with audit-trail labeling adjustments — see § "IEC 62443-4-1" below.)

Regulatory status by jurisdiction (re-verify before relying on it in a submission): **US** — FDA-recognized as a consensus standard and one of the framework options for the SPDF (the other being JSP2; 81001-5-1 is the international option). **EU** — not formally harmonized, but notified bodies (German ones in particular) reference it in their checklists alongside MDCG 2019-16 and treat it as state-of-the-art, so threat modeling is expected on the strength of 81001-5-1 even where MDCG doesn't explicitly require it. **Japan** — PMDA put 81001-5-1 conformance into the essential principles effective 1 April 2024; every device actively sold in Japan needs documentation in its product file showing conformance to the full standard or to the Annex F subset, regardless of submission gateway (see § "Annex F" below).

| IEC 81001-5-1 clause (lifecycle activity) | Threat-model artifact location |
|---|---|
| Clause 4 — Management (security expertise, configuration of activities) | §1 ownership notes (Round 1.5); §4 changelog identifies the security-trained authors |
| Clause 5.2 — Security requirements (planning / requirements analysis) | §1 system description + §1 personas + early `SR-###` requirements; the DFD scopes them |
| Clause 5.3 — Security by design (secure design, threat modeling; architecture views must include **trust-boundary diagrams and data flows**, not just generic software architecture) | §2.1 (the threat model itself) + the DFD with trust zones (`references/dfd-mermaid.md`) + the architectural-decision register implicit in §1 assumptions (`ASM#`) |
| Clause 5.4 — Secure implementation | Out of scope for the skill (implementation activity); §3 derived requirements drive it |
| Clause 5.5 — Security verification / validation | Out of scope for the skill; §3 derived requirements drive the test plan |
| Clause 5.6 — Secure release | §4 changelog (security-relevant deltas at release); §1 release metadata |
| Clause 6 — Maintenance (security updates, post-market monitoring) | §4 next-review trigger + changelog; CISA / H-ISAC advisory feedback per `domain-notes.md` |
| Clause 7 — Security risk management | §2 + §3 + the ISO 14971 / TIR57 view in `risk-rating.md` |
| Clause 8 — Configuration management | §4 changelog (model version ↔ software version under change control) |
| Clause 9 — Problem resolution (security-incident handling) | §4 next-review trigger; vulnerability-disclosure intake re-enters at §1 |

The "joint with IEC 62304" framing — 62304 carries safety, 81001-5-1 layers security over it — is what aligns the security-risk-management clause (7) with the device's ISO 14971 safety file. The cross-reference happens through `severity × P1 × P2`; see `risk-rating.md`.

### Annex F — transitional / legacy software

Annex F is the path for software released **before** 81001-5-1 took effect that now needs to claim conformance (most commonly: a device already on the market entering a jurisdiction that newly requires 81001-5-1, e.g. Japan after April 2024). Two options: (a) redevelop the lifecycle evidence to meet the full standard, or (b) meet the reduced subset in F.2–F.4. Record the choice — and which subset clauses are satisfied how — in §1 prose, and cite the conformance route in §4 changelog at the release the Annex F claim covers. New development should not invoke Annex F; it is a transitional accommodation, not a permanent reduced bar.

## IEC 62304:2006/AMD1:2015 — software safety classification

IEC 62304 is the *software-side* counterpart to ISO 14971's *device-side* risk management. Its load-bearing concept is the **software safety classification**, declared in §1 of the threat model and gating which other activities are required:

| Software safety class (IEC 62304) | Possible patient consequence of software failure | Threat-model expectation |
|---|---|---|
| **Class A** | No injury / no damage to health is possible | Minimum-viable threat-model table shape (`SKILL.md` § "Threat enumeration"); contextual core only |
| **Class B** | Non-serious injury is possible | Escalation table shape; data-centric or LINDDUN supplement usually warranted; §2.2 operational stratum if PHI is in scope |
| **Class C** | Death or serious injury is possible | Escalation table; STPA supplement (`references/stpa.md`) for the safety-critical control loop; full §2.2 + §2.3; ISO 14971 / TIR57 mapping in `risk-rating.md` required, not optional |

| IEC 62304 process area | Threat-model artifact location |
|---|---|
| §5.1 software development planning | §1 + early `SR-###` |
| §5.2 requirements analysis | §1 personas + §3 derived `SR-###` (security requirements feed the software requirements file) |
| §5.3 architectural design | DFD + Round 1.5 environment notes; the architectural-decision register implicit in `ASM#` |
| §7 software risk management process | §2 + §3 (62304 §7's "potential causes of contributing software hazards" is exactly what STRIDE generates) |
| §8 software configuration management | §4 changelog (model version ↔ software version) |
| §9 software problem resolution | §4 next-review trigger; vulnerability disclosures route back to §1 |

IEC 62304 stops at safety. Security risk management is delegated to IEC 81001-5-1 (which composes back into 62304's §7). When both apply, the threat model is the joint artifact: STRIDE / STPA on the inputs, ISO 14971 risk-language on the outputs.

## ISO 14971:2019

ISO 14971 is the device risk-management standard. Its process is the framing every other regulation in this file expresses risk in. The threat-model artifact composes with the **risk management file** required by 14971; it is *not* the risk management file itself.

| ISO 14971 phase | Threat-model artifact location |
|---|---|
| Risk management planning | §1 prose (the "this is a 14971 / TIR57 joint artifact" paragraph from `domain-notes.md` § "Four Questions ↔ TIR57") |
| Risk analysis (hazard identification, risk estimation) | §1 + §2.1 + STPA hazards `H-#` (`references/stpa.md`) when safety is in play |
| Risk evaluation (against acceptability criteria) | §3 risk register + the `severity × P1 × P2` table in `risk-rating.md` |
| Risk control (option analysis, implementation, residual) | §3 mitigation table + `SR-###` derived requirements |
| Evaluation of overall residual risk acceptability | §3 risk register's residual column; the "what was accepted on whose behalf" paragraph (`references/manifesto.md` § "Silent risk transference") |
| Benefit-risk analysis | Out of scope for the threat model — lives in the device's clinical evaluation; reference it from §3 when the residual judgement turns on benefit-risk |
| Risk management review | §4 Q4 self-assessment + next-review trigger |
| Production and post-production information | §4 next-review trigger (CISA / H-ISAC advisories, vulnerability disclosures, SBOM updates re-enter at §1) |

Numeric `severity × P1 × P2` mapping: `risk-rating.md` § "ISO 14971 / AAMI TIR57 mapping for medical-device submissions". This section deliberately does not re-derive it.

## AAMI TIR57:2023

TIR57 is the cyber-to-safety bridge. Its narrow contribution — `P1 × P2` decomposition of probability of harm — is covered in `risk-rating.md`. Its broader contribution is the **process** that the cybersecurity team runs in parallel with 14971's safety process: a security-risk-management process whose outputs feed 14971's hazardous-situation analysis. The threat-model artifact carries TIR57's process outputs.

| TIR57 process activity | Threat-model artifact location |
|---|---|
| System characterization | §1 (per `domain-notes.md` § "Medical-device §1 context") + DFD |
| Threat modeling | §2.1.a STRIDE + §2.1.b supplements |
| Vulnerability analysis | §2.2 operational stratum (CAPEC → CWE → ATT&CK; CVE feeds when known) |
| Exposure analysis | Round 1.5 environment notes + the `Vector` column (CVSS base) on §2.1 rows + workflow B's `ENV#` register for deployment-time refinements |
| Risk evaluation (cyber → safety) | `severity × P1 × P2` in `risk-rating.md` |
| Risk control | §3 mitigation table + `SR-###` |
| Residual risk evaluation | §3 risk register |
| Production / post-production information | §4 next-review trigger |

The Four Questions ↔ TIR57 / 14971 joint-workflow table (`domain-notes.md` § "Four Questions ↔ TIR57") is the lifecycle view; this section is the activity view of the same process. Both compose; neither is the other.

## HIPAA Security Rule (45 CFR Part 164 Subpart C)

The HIPAA Security Rule applies to **electronic PHI (ePHI)** in covered entities and business associates. The Rule structures protections into three safeguard families. The threat model is *not* the HIPAA documentation — but a covered entity / business associate using this skill on a PHI-handling system can resolve many of the Rule's required and addressable specifications against the artifact. Note that the Security Rule expects a documented **security risk analysis** (45 CFR 164.308(a)(1)(ii)(A)) — the threat model is one input to that analysis; the analysis itself is broader (workforce, facilities, vendors).

| HIPAA safeguard family | Representative specifications | Threat-model artifact location |
|---|---|---|
| **Administrative** (§164.308) | Security management process (risk analysis, risk management, sanctions, info-system review); workforce security; access management; awareness / training; incident response; contingency planning; evaluation; BAAs | §1 ownership / personas; §4 next-review trigger + changelog; references to the broader risk-analysis document |
| **Physical** (§164.310) | Facility access controls; workstation use; workstation security; device / media controls (disposal, re-use, accountability, backup / storage) | §1 environment notes (Round 1.5 physical / operational context); DFD trust zones (the physical zone is in the DFD when it matters); device-disposal threats in §2 |
| **Technical** (§164.312) | Access control (unique user ID, emergency access, automatic logoff, encryption / decryption); audit controls; integrity (mechanism to authenticate ePHI); person / entity authentication; transmission security (integrity, encryption) | §2.1 threats on the relevant DFD elements; §3 mitigations + `SR-###`; CVSS rubric's Identity / Audit / Encryption considerations (`risk-rating.md` § "Clinical-context CVSS scoring") |

| HIPAA-adjacent rule | Threat-model artifact location |
|---|---|
| **Breach Notification Rule** (§164.400) | §4 next-review trigger (a breach re-enters the model at §1); §3 detection / response controls (`Detect` / `Respond` lanes of the layered control stack) |
| **Business Associate Agreements** | §1 ownership column (vendor / BAA-bound third party noted on the relevant trust zone) |
| **HIPAA Security Rule NPRM (Dec 2024)** — proposed | Where the proposed rule advances, expect explicit MFA / encryption-in-transit / vulnerability-scanning / network-segmentation / asset-inventory mandates — most of which already surface as §3 mitigations on PHI-handling DFDs. Re-verify rule status before relying on the NPRM provisions in a submission. |

`data_sensitivity` enum value: `PHI` (cited from `references/tm-bom.md`). When PHI is the dominant data class, the LINDDUN + data-centric supplements load by default per `domain-notes.md` § "Default layer mix".

## MDR (EU 2017/745) and IVDR (EU 2017/746)

MDR and IVDR are the EU's medical-device and in-vitro-diagnostic regulations. They set out **General Safety and Performance Requirements (GSPRs)** in Annex I; § 17 (MDR) / § 16.4 (IVDR) explicitly requires software cybersecurity — minimum IT requirements, state-of-the-art development, network protection, measures against unauthorised access. The threat-model artifact is the evidence that GSPR § 17.2 (MDR) / equivalent IVDR provisions have been addressed.

| MDR / IVDR construct | Threat-model artifact location |
|---|---|
| MDR Annex VIII classification (Class I / IIa / IIb / III) — risk-based device class | §1 device class field (`domain-notes.md` § "Medical-device §1 context"); class drives the depth of the threat-model rigor expected by the notified body |
| IVDR Annex VIII classification (Class A / B / C / D) | §1 device class field |
| MDR Annex I § 17.2 (cybersecurity) | §3 mitigations + `SR-###` derived requirements; the DFD + Round 1.5 environment notes are the "minimum IT requirements" view |
| MDR Annex I § 17.4 (software lifecycle / state of the art) | The IEC 81001-5-1 + IEC 62304 crosswalks above are the state-of-the-art evidence |
| MDR Article 2 definitions (intended purpose) | §1 intended-use field — copy from the device's intended-use statement, do not paraphrase (per `domain-notes.md`) |
| Post-market surveillance (MDR Article 83) / vigilance (Article 87) | §4 next-review trigger |

Notified-body reviewers read for two things: that the GSPR clauses are answered, and that the answers compose with the device's clinical-evaluation file and risk-management file. The skill's threat model is *one* artifact in the technical documentation set; cross-reference others from §1.

## MDCG 2019-16 Rev. 1 (2020) — *Guidance on Cybersecurity for medical devices*

MDCG 2019-16 is the European Commission's operational guidance under MDR / IVDR — the EU parallel to FDA 2023. It articulates the **joint safety + security expectation** that European notified bodies apply when reviewing Annex I § 17 compliance. The document's structure (basic cybersecurity concepts, secure design and manufacturing, V&V, lifetime cybersecurity, documentation, post-market) maps onto the same threat-model artifact as FDA 2023.

| MDCG 2019-16 section | Threat-model artifact location |
|---|---|
| Basic cybersecurity concepts (CIA, IT security risk, safety risk integration) | §1 prose (the joint-artifact paragraph); ISO 14971 / TIR57 mapping in `risk-rating.md` |
| Secure design and manufacturing | DFD + §2.1 threat model + §3 mitigations |
| Verification and validation | Out of scope for the skill; §3 derived `SR-###` drive the V&V plan |
| Lifetime cybersecurity (post-market vigilance) | §4 next-review trigger + changelog |
| Documentation expectations | The threat-model artifact itself; the SBOM (linked from §1); residual-risk register in §3 |
| Annex I threat / mitigation / labeling catalogs | Use as a checklist over §2.1 / §3; cross-reference adopted items by MDCG 2019-16 paragraph in §2.3 prose |

Divergences from FDA 2023 worth noting in §1 prose for any submission targeting both jurisdictions: MDCG 2019-16 references the EU's risk-classification model directly (MDR Annex VIII) where FDA 2023 references the US (Class I / II / III); MDCG's SBOM expectation predates a settled EU format mandate (CycloneDX / SPDX both accepted in practice); EU post-market vigilance cadence is set by MDR Articles 83 / 87 rather than US 21 CFR 803 reporting. The skill output is the same; the cover letter / TD index points to the right side per jurisdiction.

## IEC 62443-4-1:2018

IEC 62443-4-1 is the IACS *secure product development lifecycle* standard. IEC 81001-5-1 is its medical-device profile — same shape, medical-specific clauses. Teams with a 62443-4-1-certified secure-development process satisfy 81001-5-1 with audit-trail labeling adjustments (the threat-model artifact is identical; the lifecycle documentation map differs). When a manufacturer's parent organization has IACS certification (a medical-device-and-industrial-automation vendor, e.g.), reuse the existing 62443-4-1 evidence under 81001-5-1 framing — don't run two parallel processes.

| IEC 62443-4-1 practice | 81001-5-1 equivalent | Threat-model artifact location |
|---|---|---|
| SM (Security Management) | Clause 4 | §1 + §4 |
| SR (Specification of Security Requirements) | Clause 5.2 | §1 + `SR-###` |
| SD (Secure by Design) — includes threat modeling | Clause 5.3 | §2.1 |
| SI (Secure Implementation) | Clause 5.4 | Out of scope for the skill |
| SVV (Security Verification and Validation Testing) | Clause 5.5 | Out of scope for the skill |
| DM (Management of Security-related Issues) | Clause 9 | §4 |
| SUM (Security Update Management) | Clause 6 | §4 + `SR-###` for update controls |
| SG (Security Guidelines) | Clause 6 | §3 labeling-side `SR-###` |

Strategic-stratum citation pattern: `domain-notes.md` § "Regulators and threat-intel sources".

## Joint submission — one threat model, multiple regulators

For a submission spanning multiple jurisdictions, the threat-model artifact is *one* document that several reviewers read against their respective clause checklists. The skill's §1–§4 structure resolves to all of them simultaneously. This table is the regulatory-side counterpart of the Four Questions ↔ TIR57 lifecycle table in `domain-notes.md`.

| Threat-model section | FDA 2023 | IEC 81001-5-1 | IEC 62304 | ISO 14971 | TIR57 | HIPAA | MDR / MDCG 2019-16 |
|---|---|---|---|---|---|---|---|
| **§1 — system / scope** | System overview; security architecture views | Clause 5.2 requirements + Clause 4 management | Software safety class declaration (A / B / C) | Risk-management planning + scope | System characterization | Admin §164.308 risk analysis input; physical §164.310 environment | Annex I § 17 + Article 2 intended purpose; device class |
| **§2.1 — threats** | Threat model + security risk assessment | Clause 5.3 secure-by-design | §7 risk-management process inputs | Hazard identification + risk estimation | Threat modeling + vulnerability + exposure analysis | Technical §164.312 threat surface | Annex I § 17.2 cyber-threat identification |
| **§2.2 / §2.3 — operational / strategic** | Vulnerability assessment | Clause 5.3 secure-by-design | §7 inputs | Risk analysis | Vulnerability / exposure analysis | Audit / integrity / transmission threats | MDCG threat catalog reuse |
| **§3 — mitigations / `SR-###`** | Cybersecurity controls + labeling | Clause 5.2 requirements + Clause 5.6 secure release | §5.2 software requirements; §5.3 architectural design | Risk control + residual risk | Risk control + residual | Technical §164.312 controls; admin §164.308 procedures | Annex I § 17 cyber requirements |
| **§4 — Q4 + next-review trigger** | Post-market plan | Clause 6 maintenance + Clause 8 config mgmt + Clause 9 problem resolution | §8 SCM + §9 problem resolution | Production / post-production | Production / post-production | Breach Notification §164.400; periodic re-evaluation | Article 83 PMS + Article 87 vigilance |
| **SBOM (linked, not embedded)** | Required content block | Clause 4 evidence | §8 SCM input | — | — | — | MDCG 2019-16 expectation |
| **`severity × P1 × P2` view** (`risk-rating.md`) | Risk-management integration | Clause 7 | §7 | Risk estimation + evaluation | The core TIR57 contribution | Indirectly — informs Detect / Respond controls | Annex I § 17 + GSPR risk acceptability |

State this composition explicitly in §1 prose of any multi-jurisdiction submission so the reviewer can see the joint structure on the first page.

## Scope and edge cases

This file loads whenever the medical pack loads — same trigger, no separate gate. Two edge cases worth naming:

- **Not a medical device.** A consumer wellness app deliberately out of FDA / MDR scope per documented exemptions (a general-fitness step counter making no medical claim) doesn't load the pack at all; this file is moot. *Software in a Medical Device* (SiMD) is in scope and does load. If you're unsure whether the system meets the cyber-device or medical-device definition, walk the § 524B determination crosswalk above and the MDR Article 2 references — that determination is itself a §1 prose decision the threat model records.
- **Regulated by a body not covered here.** FDA radiation-emitting product without a medical claim, or a non-US / non-EU jurisdiction (PMDA in Japan, NMPA in China, Health Canada under CMDR, ANVISA in Brazil, TGA in Australia). The pack still loads and this file's structure still applies — substitute the local regulator's clause set into the crosswalks. Several non-US regulators harmonize against IEC 81001-5-1, IEC 62304, and ISO 14971, so most of this file's per-standard sections still resolve cleanly; only the FDA / MDR / HIPAA jurisdiction-specific tables change. **Japan is the strict case**: PMDA's essential principles (effective 1 April 2024) require 81001-5-1 conformance documentation — full standard or Annex F — in the product file for every device actively sold in Japan, independent of the submission pathway. Devices no longer marketed there appear exempt; re-verify before relying on the exemption. For a Japan-bound device, the 81001-5-1 section above is the primary regulator-facing crosswalk, not a substitute for FDA / MDR clauses.

For all other in-scope medical-device threat models, this file shapes §1 prose (the joint-artifact paragraph naming the regulators by clause), §3 mitigation labeling (each `SR-###` resolves against named standard clauses), and §4 next-review-trigger wording (post-market obligations under § 524B + IEC 81001-5-1 clause 6 + MDR Article 83 in one statement). It is the auditor-facing crosswalk that the submission lead resolves against — and the predecessor crosswalk an internal-only exercise should be authored to satisfy.

## Citations

- US Food, Drug, and Cosmetic Act § 524B (added by Consolidated Appropriations Act, 2023, Pub. L. 117-328, § 3305). US Code: 21 USC 360n-2.
- US FDA, *Cybersecurity in Medical Devices: Quality System Considerations and Content of Premarket Submissions* (Final Guidance, September 2023).
- IEC 81001-5-1:2021 — *Health software and health IT systems safety, effectiveness and security — Part 5-1: Security — Activities in the product life cycle*.
- IEC 62443-4-1:2018 — *Security for industrial automation and control systems — Part 4-1: Secure product development lifecycle requirements*.
- IEC 62304:2006/AMD 1:2015 — *Medical device software — software life cycle processes*.
- ISO 14971:2019 — *Medical devices — Application of risk management to medical devices*.
- AAMI TIR57:2023 — *Principles for medical device security — Risk management*.
- US Health Insurance Portability and Accountability Act of 1996 (HIPAA); Security Rule, 45 CFR Part 164 Subpart C; Breach Notification Rule, 45 CFR Part 164 Subpart D. HHS Office for Civil Rights, https://www.hhs.gov/hipaa/.
- US HHS OCR, *HIPAA Security Rule Notice of Proposed Rulemaking*, 89 FR 101218 (December 27, 2024). Re-verify status before relying on NPRM provisions.
- Regulation (EU) 2017/745 (Medical Devices Regulation, MDR). Regulation (EU) 2017/746 (In Vitro Diagnostic Regulation, IVDR). Eur-Lex, https://eur-lex.europa.eu/.
- European Commission Medical Device Coordination Group, *MDCG 2019-16 — Guidance on Cybersecurity for medical devices*, Rev. 1 (July 2020). https://health.ec.europa.eu/medical-devices-sector/new-regulations/guidance_en.
