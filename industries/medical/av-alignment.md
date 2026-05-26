# Architecture Views — alignment from the threat model side

> **Last verified**: 2026-05. The FDA 2023 final guidance — *Cybersecurity in Medical Devices: Quality System Considerations and Content of Premarket Submissions* — Section V.B.2 (Security Architecture) and Appendix 2 (Security Architecture Views) are the load-bearing references. Re-confirm against the current FDA CDRH guidance index before relying on view names or content expectations in a submission.
> **Sources paraphrased**: US FDA 2023 final guidance (US government work, paraphrased freely); FD&C Act § 524B (US public law); MDIC / MITRE *Playbook for Threat Modeling Medical Devices* (predates the 2023 guidance — necessary input, not sufficient for AV deliverables). No substantive direct quotes from proprietary sources.

> **Related**: ← `industries/medical/README.md` • `domain-notes.md` (§1 context, joint TIR57 workflow) • `regulations.md` § "FDA premarket cybersecurity guidance (2023 final)" — the "Security architecture views" row in the FDA-2023 crosswalk is the upstream context for this file • `risk-rating.md` (severity × P1 × P2 composition) • `worked-examples.md`. Generic core: `SKILL.md` § "Producing the threat model" • `references/non-dfd-models.md` (sequence / state diagrams — additional view types when warranted) • `references/dfd-mermaid.md` (the DFD that becomes the Global System View).

## Why this file exists

The FDA 2023 final guidance asks for **Security Architecture Views (AVs)** as a distinct premarket deliverable (§ V.B.2 + Appendix 2). It names four view types — **Global System View**, **Multi-Patient Harm View**, **Updateability / Patchability View**, **Security Use Case View(s)** — each with diagrams, explanatory text, and (in Appendix 2) per-communication-path *Information Details* covering interfaces, protocols, AuthN / AuthZ, crypto, configuration, behavior under unusual conditions, and traceability to the risk assessment and SBOM.

**The AV deliverable is mostly Secure Product Development Framework (SPDF) / Secure Design Documentation territory — not the threat model.** The eight-category per-comm-path Information Details table, the full Updateability / Patchability View, and detailed per-state call-flow diagrams live in the design doc where the protocol versions, cryptographic suites, and key-handling specifics have their canonical home. Duplicating them inside the threat model creates two sources of truth that drift apart between revisions — exactly the kind of cross-artifact mismatch reviewers flag as a deficiency.

The threat model owns a narrower slice. This file names that slice so a medical-device practitioner using the skill knows *what the threat model is doing for AV alignment* without being misled into rebuilding the design doc inside §1–§4. Three rules of thumb:

- The threat model **scopes and enumerates** — what's in the picture, what can go wrong, what response each threat gets. Its diagrams (DFD + sequence / state when warranted) double as the Global System View *frame* for the AV deliverable; the AV deliverable then adds the per-comm-path detail tables on top.
- The threat model **references** the AV deliverable's detail tables rather than recreating them. A `AV-ref` column on §2.1 / §3 rows pointing to the design doc's AV section (e.g. *"AV-3.2 DICOM TLS path"*) is enough for a reviewer to resolve the threat → control → architectural-detail chain across documents.
- The threat model is **the consistency-check site** even when it isn't the source of truth. Q4's job in a medical model includes verifying that controls named in the Security Risk Assessment (SRA), the threat model, and the AVs all agree — see § "Q4 — cross-document control parity" below.

This composes with `regulations.md` § "FDA premarket cybersecurity guidance (2023 final)": the "Security architecture views" row in that crosswalk is *the same artifact* this file addresses, viewed from the regulatory-clause side. This file addresses it from the threat-model-mechanics side.

## Multi-Patient Harm — as a §2.1 threat lens

The Global System View, Updateability View, and Security Use Case View all draw heavily on the design doc. The **Multi-Patient Harm View** is the one AV framing that is genuinely threat-enumeration work and belongs partly in the threat model — it asks how an attack against one element propagates to harm *multiple* patients via shared infrastructure (cloud back-end, fleet OTA, data redistribution, shared configuration). Per-device STRIDE under-covers this lens because each individual device row looks bounded; the multi-patient picture only emerges when the shared upstream surface is treated as an asset class.

Add a Multi-Patient Harm pass to §2.1 when the system has any of: a manufacturer-controlled cloud back-end, a fleet OTA update path, a redistribution server (image / report / log aggregation across HDOs), a shared configuration service, or any element whose compromise affects more than one deployed device. Run the pass alongside flow-centric STRIDE, not as a replacement — most of the propagation paths anchor on §2.1.a STRIDE findings against the shared element and extend outward through the fleet.

Prompt set (use as a §2.1 supplementary pass, table shape per `assets/threat-model-template.md` § 2.1.b):

- **Cloud back-end as fleet pivot.** A compromise of the vendor cloud back-end propagates to *every* device that trusts it for configuration, signed-firmware retrieval, key rotation, or remote-command channels. Threats: forged signed-firmware push to N devices; forged configuration push (alarm thresholds, drug-library limits, calibration constants); credential / key-rotation revocation withheld. Cross-reference to §2.1.a threats on the cloud element.
- **OTA update path as fleet harm vector.** A compromised signing key, a compromised update server, or a downgrade path applied to the fleet harms every device that updates. Threats: signed-firmware key compromise; update-server impersonation; rollback / downgrade to a vulnerable version; partial-fleet split-update (some devices updated, some not, with inconsistent safety behavior). Cross-reference to the device's update flow in the DFD.
- **Redistribution and aggregation services.** Imaging / report / log redistribution across HDOs (PACS-to-PACS, vendor analytics, registry submission) propagate a corruption from one device or one HDO to many. Threats: poisoned image / report / model accepted downstream; cross-tenant leakage at the aggregator; replay across HDOs.
- **Shared configuration service.** A single mis-pushed configuration (drug library, alarm thresholds, AI-model weights, calibration constants) affects every device on that profile. Threats: unauthorized configuration push; integrity bypass on configuration retrieval; configuration-version desynchronization across the fleet.
- **Telemetry / fleet-management plane.** Threats whose direct impact is intelligence on the fleet (which devices, where, on what versions, with what error patterns) and whose downstream impact is targeted multi-patient harm. Cross-reference to §2.1 threats on the telemetry data flow.

Each row in the Multi-Patient Harm pass carries a `Patients affected` qualifier (`one / many / fleet`) so the §3 sort can prioritize fleet-class threats correctly under the clinical-context CVSS rubric (`risk-rating.md`). Severity under ISO 14971 / TIR57 composition is a function of fleet scale; a `fleet`-class threat with low per-patient severity can outweigh a high-severity single-patient threat once the multiplier is applied. Note the qualifier explicitly so workflow B's risk registry (`references/risk-registry.md`) can capture it in the `ENV#` register.

This pass does **not** produce the Multi-Patient Harm View itself — that's a design-doc deliverable that includes architectural countermeasures (per-device key derivation, fleet-update gating, configuration-push approval flows, rollback windows) the threat model lists as `SR-###` derived requirements but doesn't redraw. The pass produces the *threats* the View is responsible for defending against.

## Global System View — naming, not redrawing

The FDA Global System View is end-to-end: every internal and external connection, all trust zones, all data flows the device participates in. **This is what the threat model's top-level DFD already produces** (`references/dfd-mermaid.md`) — same shape, same content. Name the DFD as such in §1 prose of a medical-device threat model so a reviewer can resolve the AV expectation against it:

> *The §1 Data Flow Diagram is the threat model's representation of the Global System View per FDA 2023 § V.B.2. The per-communication-path Information Details (interfaces / protocols / AuthN / AuthZ / crypto / configuration / unusual-condition behavior / traceability) for each labeled flow live in the device's secure-design documentation, AV section [cite document + section] — referenced via the `AV-ref` column on §2.1 and §3 rows below.*

This costs one paragraph and resolves the most common deficiency at first read: reviewers seeing a DFD but not seeing it claimed as the Global System View. The protocol + authentication labels the skill already requires on every flow (`references/dfd-mermaid.md` § "Diagramming checklist") are the threat-model-side signal that the AV's detail table will be populated downstream.

For systems where the threat model also produces sequence / swim-lane / state diagrams (`references/non-dfd-models.md`) — clinical workflows, multi-actor authorization handoffs, infusion-pump state machines — those diagrams are inputs to the AV's Security Use Case View(s) at the design-doc layer. Name them too, in the same §1 prose, so the AV author can resolve them.

## AV traceability — one column out, not eight columns in

The AV's per-communication-path Information Details table belongs in the secure-design doc. The threat model's contribution to traceability is a single optional column on the §2.1 threat table and the §3 mitigation table: **`AV-ref`** — a pointer (document + section number) to the AV row that holds the architectural detail for the path or component the threat acts on.

Example column insertion (the escalation-shape §2.1 row from `assets/threat-model-template.md` with `AV-ref` appended):

| ID | Element | STRIDE | CAPEC | CWE | Persona | Event | Source | Threat | Vector | Score | **AV-ref** |
|----|---------|--------|-------|-----|---------|-------|--------|--------|--------|-------|-----------|
| T7 | DICOM C-STORE flow PACS↔modality | T (Tampering) | CAPEC-272 | CWE-345 | external-anonymous | image-tamper | adversary | **Image tamper in transit**: An on-segment attacker modifies a DICOM dataset in flight to alter pixel data before storage. | CVSS:3.1/AV:A/... | 6.8 | **AV-3.2 DICOM TLS path** |

The `AV-ref` value is the *anchor*, not the content. A reviewer following the link from the threat model arrives at the AV section in the design doc that documents the protocol version, cipher suite, certificate authority, key custody, mutual-authentication mode, and unusual-condition behavior for the DICOM TLS path. The threat model says *this threat is against that path*; the AV says *this is how the path is architected*; the mitigation table says *these controls close the threat against that path*. Three documents, one chain.

When no AV deliverable exists yet (early in the SDLC, or for an internal-only model), populate `AV-ref` as `<design doc pending>` and record an `ASM#` that the AV will be authored before submission — this is the same falsifiable-assumption discipline used elsewhere in §1. An empty `AV-ref` column on a submission-bound model is a finding for the §4 self-assessment.

## Q4 — cross-document control parity

The FDA 2023 guidance and the MedSec Q&A material are emphatic that controls named in the **Security Risk Assessment (SRA)**, the **threat model**, and the **Architecture Views** must agree. Mismatches are a recurring deficiency. The threat model is the right place to catch them — it sits between the SRA's risk inventory and the AV's architectural details, and Q4 is already the artifact-wide consistency pass.

Add this as the fourth medical-model Q4 check (alongside the three Shostack checks in `references/validation.md`):

- [ ] **SRA ↔ TM ↔ AV control parity** — For each control named in §3 mitigation table:
  - It resolves to a risk row in the SRA (same name, or same `T#` / risk symbolic_name).
  - It resolves to an AV section that documents its architectural implementation (same `AV-ref`).
  - The wording of the control matches across the three documents (a control labeled *"TLS 1.3 with mTLS, X.509 from internal CA"* in the threat model does not appear as *"encryption in transit"* in the SRA and *"TLS"* in the AV — these are three different specificities and a reviewer will flag the inconsistency).
  - Conversely: no control appears in the SRA or AV that is missing from the threat model (a silent extra control is a model-reality mismatch in the other direction).

This check has no analogue in the generic Q4 checklist because non-medical models rarely produce all three artifacts as a coordinated package. For medical-device submissions it is the most consequential cross-document review, and it costs little when the `AV-ref` column above is populated.

## Six FDA update triggers — default `next_review_trigger` for medical models

`assets/threat-model-template.md` § "Next review trigger" is intentionally generic. For a medical-device threat model, the default set is the FDA 2023 guidance's six explicit re-evaluation conditions for the Architecture Views — the same conditions that trigger an SRA / TM revisit. Cite them by name in §1 so a reviewer can resolve the trigger list against the guidance:

- [ ] **Design change** — system architecture, trust zones, identity model, or data flows modified.
- [ ] **Connectivity change** — new external connection (cloud back-end added, OTA path enabled, new HDO integration); previously-disabled connectivity activated.
- [ ] **New threats** — new sector advisory (CISA, H-ISAC, vendor PSIRT); new CVE in a load-bearing dependency; new adversary capability disclosed.
- [ ] **New controls** — a security control was added, removed, or materially modified after the model was last reviewed.
- [ ] **Environmental change** — deployment moves to a new operational environment (cloud region, new HDO type, new clinical-workflow integration, regulatory-boundary change).
- [ ] **Modified design assumptions** — an `ASM#` in §1 was revised or invalidated; an assumption about the operator's environment, the network, or a peer system's behavior no longer holds.

Each trigger is also a re-entry into the joint TIR57 / ISO 14971 workflow (`domain-notes.md` § "Four Questions ↔ TIR57") — the loop the threat model lives in, not a separate process. The generic time-elapsed trigger (12 months / quarterly) still applies as a backstop; the six above are the *substantive* triggers a regulator expects to see enumerated.

## What this file deliberately does **not** add

Pragmatism boundary — these belong in the secure-design doc, not the threat model. Listing them so a practitioner knows where to look and a reviewer of *this skill* understands the scope:

- **Per-communication-path Information Details template** (the eight categories: interfaces / ports / protocols + versions; AuthN; AuthZ; cryptography; protocol handoffs; configuration + defaults; unusual-condition behavior; traceability). Lives in the secure-design doc / AV deliverable. The threat model references it via `AV-ref`.
- **Full Updateability / Patchability View** (end-to-end update mechanism documentation across SW and FW, key custody, signing infrastructure, rollback windows, fleet split-update handling). Lives in the secure-design doc. The threat model lists *threats against* the update path in §2.1 and surfaces fleet-update threats via the Multi-Patient Harm pass above.
- **Per-state call-flow diagrams as a required TM deliverable.** Call-flow diagrams remain available in `references/non-dfd-models.md` as a diagram type the skill can produce when one is genuinely useful, but they are not part of the medical-pack default output. The Security Use Case View's full operational-state × clinical-functionality-state matrix is design-doc work.
- **Standard FDA AV deficiency catalogue at full depth.** The most common deficiencies (missing protocol versions, generic crypto language, no traceability column, no Multi-Patient Harm view, no consistency between SRA / TM / AV) are addressed implicitly by the rules above. A deeper deficiency catalogue belongs in submission-management material, not in a threat-modeling skill.

If the threat-model author is *also* authoring the AV deliverable (a combined-document approach FDA allows when both sets of recommendations are met), do the AV work in a separate document or appendix structured around the four view types — don't expand §1–§4 of the threat model to absorb it. Keep the threat model recognizable as a threat model; keep the AV recognizable as the AV.

## Cross-references

- The FDA-2023 "Security architecture views" row in `regulations.md` § "FDA premarket cybersecurity guidance (2023 final)" is the regulatory-clause-side companion to this file. Both load together; both apply to any FDA-bound medical-device model.
- The Multi-Patient Harm pass composes with the cyber-physical attack-path construction in `references/methodologies.md` § "Risk-prioritized cyber-physical attack paths" — that construction handles within-room multi-device propagation (IoMT); this pass handles cross-deployment multi-patient propagation (cloud / OTA / fleet). Use both for systems where both apply.
- The `AV-ref` column composes with the §3 derived `SR-###` requirements: an `SR-###` that closes a threat with `AV-ref = AV-3.2` should cite both the CWE (from §2.1) *and* the AV section (from `AV-ref`) in its verification activity, so the verification result lands against the correct architectural element.
- The MDIC / MITRE *Playbook for Threat Modeling Medical Devices* predates the 2023 final guidance and was authored before AVs were a named premarket deliverable. It remains a necessary input for the threat-model body of work but is **not sufficient** by itself for an AV-bound submission — the Playbook produces the threat model; this file is what aligns it with the AV expectations the guidance added.

## Citations

- US FDA, *Cybersecurity in Medical Devices: Quality System Considerations and Content of Premarket Submissions* (Final Guidance, September 2023) — Section V.B.2 (Security Architecture) and Appendix 2 (Security Architecture Views).
- US Food, Drug, and Cosmetic Act § 524B (added by Consolidated Appropriations Act, 2023, Pub. L. 117-328, § 3305).
- MDIC / MITRE, *Playbook for Threat Modeling Medical Devices* (2021) — predates the 2023 final guidance; necessary input, not sufficient for AV deliverables.
