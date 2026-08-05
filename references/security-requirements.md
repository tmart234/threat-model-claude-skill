# Deriving security requirements

> **Last verified**: 2026-08.
> **Sources paraphrased**: INCOSE *Guide to Writing Requirements* (requirement characteristics, the `shall` obligation, singularity, and the "what, not how" rule) and ISO/IEC/IEEE 29148 (requirement quality attributes and the Inspection / Demonstration / Test / Analysis verification methods). Both are copyrighted works — the rules below are paraphrased application guidance, not reproduced text. Cite the standard directly when a deliverable claims conformance to it.

> **Related**: ← `SKILL.md` (mitigations and Q4) • `capec.md` (CWE trace) • `stride-prompts.md` (control selection) • `validation.md` (Q4 closure) • `model-graph.md` (the `SATISFIES` / `VERIFIED_BY` path these requirements sit on) • `../assets/threat-model-template.md` (output shape)

This file is the canonical home for requirements derived from threat-model responses. It is intentionally organization- and product-agnostic: it does not assume a requirements hierarchy, approved actor list, scoring rubric, lifecycle tool, or document format.

## Scope

Apply these rules to every generated or revised security requirement (`SR-###`). A mitigation describes the selected response and control stack; a requirement states one mandatory, verifiable behavior or constraint that realizes that response. Do not copy a mitigation paragraph into a requirement.

## Required record

Every security requirement carries all of these fields:

| Field | Required content |
|---|---|
| ID | Unique `SR-###`, or the existing model's requirement namespace |
| Requirement | Clean requirement text using `shall` |
| Mitigates | One or more threat IDs; include hazard IDs when applicable |
| Weakness | The verified CWE ID when the threat row has one; never invent one |
| Verification method | One primary method: Inspection, Demonstration, Test, or Analysis |
| Verification activity | Named procedure, suite, review, analysis, drill, or test case and the expected evidence |

If an existing model uses another ID convention, preserve it. Never renumber approved requirements merely to impose `SR-###`.

## Syntax and allocation

Use this form:

```text
The <architectural element> shall <observable action> <object> <condition or constraint>.
```

- At the system boundary, use `The system`.
- For an allocated requirement, use the DFD element, component, service, device, document, or responsible external party that controls the behavior.
- Use the actor and terminology already defined by the system model. Do not invent a more specific actor than the evidence supports.
- Put conditions first when they are central to the pass/fail behavior: `When <condition>, the <element> shall <action>.`
- Express behavior at the element's public or observable boundary. Do not expose private fields, class names, methods, locks, database tables, or incidental code structure.

## Writing rules

### 1. Mandatory language

Use `shall` for the obligation. Do not use `should`, `may`, `might`, `could`, `can`, `will`, or `must` as the requirement modal.

### 2. Atomic behavior

Each requirement states one independently verifiable behavior. Split `and` or `or` when it joins obligations that can fail or be verified separately. Lists of objects and inseparable feature-plus-constraint phrases are not automatically compound. A detection-and-notification pair may remain one requirement when notification is the sole externally observable result of detection.

### 3. What, not incidental implementation

State the security behavior and acceptance boundary, not an internal design recipe. A named protocol, algorithm, key size, hardware property, or standard is permitted when it is a selected risk control, interoperability constraint, regulatory obligation, or approved security baseline. Do not prescribe a technology merely because it is one possible implementation.

### 4. Unambiguous and concise

Remove words that prevent a stable pass/fail interpretation, including `fast`, `adequate`, `sufficient`, `efficient`, `user-friendly`, `robust`, `reasonable`, `appropriate`, `as needed`, `etc.`, and `and/or`. Retain domain terms when qualified engineers would derive the same verification result; define project-specific terms when they materially affect acceptance.

### 5. Conditions and failure behavior

State the trigger, mode, trust boundary, or failure condition when behavior is conditional. Prefer positive, observable outcomes such as `reject`, `inhibit`, `retain`, `record`, `alert`, or `recover` over a bare `shall not allow` statement.

### 6. Quantified limits

Timing, capacity, probability, accuracy, retention, cryptographic strength, and rate requirements include a value and unit or a specific normative source that supplies the acceptance criterion. Do not invent a bound. When the threat model does not establish one, record the missing decision in Q4 and keep the requirement in draft status.

### 7. Traceability and necessity

Every requirement traces forward from at least one threat and back to the selected mitigation. When a verified CWE is present, cite the CWE the requirement closes. For safety-related systems, also cite the linked hazard or safety constraint. Requirements with no threat, hazard, policy, or authoritative obligation are untraced additions and do not belong in the threat-model output.

### 8. Source fidelity

When updating an existing model, reproduce approved IDs and requirement text verbatim unless the user asks for a rewrite. Mark new or inferred requirements as draft. When deriving from code, translate implementation evidence into observable behavior rather than copying symbols, constants, or code constructs.

### 9. Verification is part of the requirement record

Assign the method from the behavior's testability; do not default every row to Test. Name the activity and expected evidence. `Verify this requirement` and `test as appropriate` are not verification activities.

| Method | Use when | Example evidence |
|---|---|---|
| Inspection | Conformance is established by examining a document, configuration, interface definition, label, or physical property without operating the function | Approved configuration review, interface-schema inspection, certificate-profile review |
| Demonstration | Operation and direct observation establish pass/fail without specialized measurement or aggregation | Operator workflow demonstration, recovery runbook drill |
| Test | Controlled execution, instrumentation, or crafted inputs produce a direct pass/fail result | Integration test, penetration test case, protocol-conformance test |
| Analysis | Calculation, modeling, static reasoning, or aggregation is needed to reach the conclusion | Cryptographic-strength analysis, fault-tree analysis, statistical result |

Physical presence and functional fit can be verifiable by Inspection or Demonstration without an arbitrary numeric threshold. Statistical or aggregate claims generally require Analysis rather than a single Test.

### 10. Standards citations

When a requirement derives from a standard or regulation, append one specific trailing citation such as `, per <standard and clause>`. Cite only a source established by the input, industry pack, or verified mapping. Put plausible but unconfirmed citations in Q4 rather than embedding them in requirement text.

## Quality gate

Before emitting an `SR-###`, confirm all seven characteristics pass:

| Characteristic | Pass condition |
|---|---|
| Complete | Actor, behavior, object, applicable condition, and acceptance information are present |
| Verifiable | At least one verification method gives a clear pass/fail result |
| Unambiguous | Independent qualified readers would derive materially equivalent verification criteria |
| Consistent | The requirement does not conflict with the model, another requirement, or an authoritative source |
| Necessary | A threat, hazard, policy, or authoritative obligation establishes the need |
| Unitary | The requirement contains one independently verifiable behavior |
| Design appropriate | Any prescribed mechanism is justified by a selected control or binding constraint |

If any characteristic fails, rewrite before emission. If missing engineering information prevents a complete rewrite, emit a clearly marked draft, state the assumption or gap in Q4, and do not present it as baselined.

## Coverage check

After deriving the set, check applicable security outcomes rather than generating one requirement per category:

- Identity, authentication, authorization, and privilege boundaries
- Data confidentiality, integrity, provenance, retention, and disposal
- Interface validation, trust-boundary enforcement, and secure failure behavior
- Cryptographic key, certificate, secret, and update lifecycle
- Security logging, detection, alerting, response, and recovery
- Availability, resource exhaustion, backup, restore, and degraded modes
- Configuration, secure defaults, maintenance, patching, and decommissioning
- Physical access, debug interfaces, removable media, and supply-chain integrity

Record intentionally excluded applicable areas and their rationale in Q4. Do not add untraced requirements merely to fill the list.

## Examples

```text
SR-001: When an authentication token fails signature or expiry validation, the API gateway shall reject the request before forwarding it across the service trust boundary.
Mitigates: T4 — closes CWE-347.
Verification method: Test.
Verification activity: Execute the API authentication conformance suite with invalid-signature and expired-token fixtures; retain the gateway rejection logs and test report.
```

```text
SR-002: The update controller shall verify the authenticity and integrity of each firmware package before installation.
Mitigates: T9 — closes CWE-494.
Verification method: Test.
Verification activity: Attempt installation with valid, modified, unsigned, and untrusted-signer packages; retain the installation result and audit records.
```

Avoid:

```text
The system should use robust encryption and securely handle invalid updates.
```

It uses the wrong modal, contains ambiguous terms, joins separate behaviors, lacks allocation and conditions, and has no stable verification result.