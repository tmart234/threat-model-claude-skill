# Medical-device vertical pack

This folder is the **medical-device industry pack** for the `threat-modeler` skill. It collects every medical-specific default, regulatory mapping, protocol detail, and worked example in one place, separate from the industry-agnostic methodology in `references/`.

**Two levels of optionality — don't conflate them:**

- **Repo-level (optional):** the pack is self-contained. Deleting `industries/medical/` leaves a working general-purpose threat modeler — nothing in `references/` or `SKILL.md` depends on this folder. The dependency runs one way (this folder references `references/`, never the reverse).
- **Modeling-time (required when applicable):** when the pack *is* present in the skill and the system is in-domain (see triggers below), the pack's §1 context, default layer mix, regulator list, and asset/actor framing are **required** — part of the threat model, not opt-in.

## When the skill loads this

Triggers (any): the system is a medical device, a PACS / RIS / VNA, a DICOM- or HL7-adjacent service, an IoMT clinical environment, or heading for FDA premarket / IEC 81001-5-1 / IEC 62304 / MDR / IVDR / PMDA (Japan) review. When any trigger matches and this pack is present, load it. For non-medical systems the pack never loads.

## Files

| File | What it carries |
|---|---|
| `domain-notes.md` | Medical-device §1 context (fields the pack adds to §1 output); the Four Questions ↔ TIR57 / ISO 14971 joint-workflow mapping; default layer mix and the medical decision-matrix row; patient-as-asset framing; STPA supplement guidance; attack-trees-in-medical-work caution; clinical workflow misuse; IoMT multi-device modeling; regulators and threat-intel sources. **Start here.** |
| `risk-rating.md` | Two layers: (1) clinical-context CVSS rubric (extends workflow A's base vector construction; applies to every row in §2 of a medical threat model), (2) ISO 14971 / AAMI TIR57 `severity × P1 × P2` composition (lives in workflow B's risk registry, since `P2` depends on deployment-time control-loop barriers). FMEA-style scoring note. |
| `regulations.md` | Per-regulation clause crosswalks to the threat-model artifact (FDA § 524B, FDA premarket cyber 2023, IEC 81001-5-1, IEC 62443-4-1, IEC 62304, ISO 14971, AAMI TIR57, HIPAA Security Rule, MDR / IVDR, MDCG 2019-16); the joint-submission table. Loads with the rest of the pack — medical devices are regulated by default, the submission status only changes *which* table cells get cited most. |
| `av-alignment.md` | How the threat model aligns with the FDA 2023 Security Architecture Views (AV) deliverable that lives in the secure-design doc. The Multi-Patient Harm §2.1 threat lens; naming the DFD as the Global System View; the `AV-ref` traceability column; the SRA ↔ TM ↔ AV control-parity Q4 check; the six FDA update triggers as the default `next_review_trigger` set. Explicit non-goals: the per-comm-path Information Details table, full Updateability View, and per-state call-flows stay in the design doc. |
| `worked-examples.md` | End-to-end medical worked examples: the small clinical PACS DFD; per-element STRIDE threats; the data-centric pass on a DICOM study; the medication-administration sequence diagram; the smart infusion-pump state machine. |

## How this folder is a template for other industries

This pack is the worked example referenced by the repo `README.md` § "Adapting to other industries". To build another vertical (automotive, aerospace, finance, energy / utilities, rail, defense, pharma manufacturing, etc.), create `industries/<industry>/` mirroring this structure:

- A **§1 context block** — the structured fields a regulator or domain reviewer expects in the system description (device-class equivalent, intended use, operational envelope, criticality tier, user roles). Surface them as part of §1 output when the pack loads.
- **Default layer mix** — which strata and methodologies (STRIDE, LINDDUN, STPA, data-centric) load by default for this domain, plus the domain's decision-matrix row.
- **Domain-specific STRIDE / CAPEC notes** — protocols and abuse patterns the generic prompts don't surface (DICOM C-STORE for medical; CAN bus / UDS for automotive; Modbus / DNP3 for ICS; ISO 20022 for payments).
- **Regulatory and sector list** — the standards, regulators, and ISACs the threat model must compose with.
- **Asset / actor framing** — the domain's "patient-as-asset" equivalent (driver and bystander for automotive; grid stability for utilities; market integrity for finance).
- **Worked examples** — at least one end-to-end model in the domain.

Then point `SKILL.md` § "Picking supplements" and § "References" at the new folder so the skill loads it on the right triggers. No core skill or `references/` changes are required — the contextual / operational / strategic scaffolding is industry-agnostic by design.
