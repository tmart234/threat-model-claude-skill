# Risk registry — environmental scoring + residual decisions (workflow B)

> **Last verified**: 2026-05. CVSS 3.1 environmental metrics are defined in the FIRST.org spec; re-confirm against first.org/cvss/v3.1/specification-document before citing modifier values in a deliverable.
> **Sources paraphrased**: CVSS specification §4 (environmental metric group), §7 (formula); NIST SP 800-30 r1 (risk-assessment vocabulary; threat-source taxonomy already used in the TM-BOM `sources` enum); MITRE Threat Modeling Playbook §2.5 (silent transference / silent acceptance anti-patterns); ISO 27005 (residual-risk framing).

> **Related**: ← `SKILL.md` § "Workflow B — Risk registry pass" (the user-invoked trigger and how it differs from the threat-model workflow) • `risk-rating.md` (workflow A — base CVSS rubric, the input to this pass) • `tm-bom.md` (the TM-BOM JSON this pass consumes) • `stride-prompts.md` § "Choosing the right primitive" / § "NIST CSF function" (the implemented-mitigations inventory composes with the CSF tagging) • `validation.md` § "Anti-patterns" (silent transference and silent acceptance).

This file is the **environmental / residual** scoring rubric — what threats are worth in *one specific deployment* of the system the threat model describes. It produces a **separate artifact**, the risk registry, that is **not part of the threat model report or the TM-BOM**. The threat model captures intrinsic risk; the registry captures applied risk.

## When workflow B runs

After the threat model report (§1 / §2 / §3 / §4) is locked and the TM-BOM JSON has been emitted with base CVSS vectors. The user invokes workflow B explicitly:

- *"Score this for our prod environment."*
- *"Generate the risk registry for the FDA submission."*
- *"What's the residual risk after we ship SR-002 / SR-005 / SR-007?"*
- *"Re-score the registry — we just stood up the WAF."*

Workflow B is **re-runnable without modifying the threat model**. The deployment context changes (a control gets shipped, the environment migrates from on-prem to cloud, a regulator-required CR/IR/AR weight changes); re-run the pass against the same TM-BOM and emit a new registry version.

If the threat model itself has not been completed, do not start workflow B. Direct the user back to workflow A first.

## Inputs

1. **The TM-BOM JSON** (workflow A output). Each threat carries a base CVSS vector in `extensions["threat-modeler.tmskill/cvss-vector-by-threat"]` and a computed base score in the corresponding `risks[]` row.
2. **The threat model markdown report** (workflow A output) — for cross-reference to `SR-###` IDs, `ASM#` register, STPA hazards, and the §3 mitigation rows that name each control.
3. **The environmental interview** (this file) — captured fresh per pass.

## The environmental interview — required, not skippable

Environmental scoring without an explicit deployment-context conversation produces fabricated numbers. The interview is **mandatory** before any environmental vector is emitted. Cluster questions; don't fire one at a time.

**Round 1 — Deployment context (`ENV#` register).** Capture the deployment as falsifiable statements, distinct from the design-time `ASM#` register in §1 of the threat model:

- **Deployment topology** — cloud (which provider, which region), on-prem (which network segment, which DMZ posture), hybrid, air-gapped, regulated tenant (HIPAA / FedRAMP / IL-tier). One paragraph.
- **Network exposure refinement per trust zone** — where the *threat model* names a zone as "Internet-facing", does the deployment actually expose it (public DNS, WAF, IP allowlist, mTLS, none)? Where it names a zone as "internal", what segments actually reach it?
- **Authentication front-ends in front of threat surfaces** — corporate SSO requirement before reaching the auth service? Per-tenant IAM? Service-mesh mTLS that mediates every inbound call? Any of these mean an `AV:N + PR:N` threat in the base may carry a modified `MPR:L` or higher in this deployment.
- **Tamper / physical-access posture** — datacenter cage, hospital biomed room, vehicle cabin, end-user pocket. Affects MAV for physical-touch threats.
- **Data-class weighting** — what does this deployment's data set actually contain? PHI / payment-card / source-code / nothing-sensitive? Drives CR/IR/AR.
- **Regulatory posture** — which regulator is reading this registry, and what acceptability bar do they apply? Drives the residual-risk decision threshold but not the modifier values.
- **Coping capacity** — how fast can this operator actually act? Time-to-patch for this fleet, whether anyone is on call, whether the IR runbook has been drilled, whether a rollback path and a reachable update channel exist.

Each captured statement becomes an `ENV#` entry (`ENV1`, `ENV2`, …). Keep them falsifiable and explicit; an undated `ENV#` six months later is indistinguishable from a fabricated one.

**Round 2 — Implemented-control inventory.** Walk the §3 mitigation table from the threat model. For each `SR-###`:

| Field | Values | Meaning |
|---|---|---|
| `implemented` | `yes` / `partial` / `planned` / `no` | What's actually deployed today, not what's intended |
| `maturity` | `verified` / `deployed` / `partial` / `untested` | `verified` = the verification activity named in the SR has run and passed; `deployed` = shipped but not yet verified; `partial` = on some hosts / for some tenants only; `untested` = code exists, no verification |
| `evidence` | One line | Test ID, runbook drill date, audit-finding ref, monitoring screenshot, etc. |
| `gaps` | One line | If `partial` or `planned`, what's missing — environment, tenant, edge case |

This inventory drives the **modified base metrics** (MAV / MAC / MPR / MUI / MS / MC / MI / MA). A high-maturity Protect control on the entry path reduces MAV / MPR / MUI; a high-maturity Detect or Recover control reduces MC / MI / MA. Maturity below `deployed` does not move modifiers — *intended* controls don't reduce residual risk.

Coping capacity moves no modifier either — it invalidates control stacks leaning on Detect / Respond / Recover. Where `ENV#` says the operator cannot patch inside the exposure window, a Respond-weighted stack is not a residual reduction; re-weight toward Protect or record the gap in `residual_rationale`. This is a distinct failure from low maturity: a drilled, `verified` Respond control still buys nothing on a fleet that takes nine months to accept an update.

**Round 3 — Acceptability criteria.** What residual-score band does each stakeholder accept without further mitigation?

- Engineering team (default): score ≥ 7.0 (`high`) blocks ship.
- Regulator-facing (medical / SCI / FedRAMP): score band + residual rationale required for any row not at `low` / `medium`.
- Insurance / governance: a corporate threshold (e.g. "no `critical` residual without C-level sign-off").

Record the bar in the registry header so the acceptance decisions later in the registry are anchored.

## CVSS environmental modifiers — what each interview answer changes

The CVSS 3.1 environmental group lets you override base metrics for this deployment and weight CIA by data sensitivity. The mapping below is **the only place the LLM does environmental judgment**; everything else is mechanical (script + registry template).

**Modified base metrics — set only when the deployment differs from the threat-model abstraction:**

| Modifier | When to set | Mapping rule |
|---|---|---|
| **MAV** | `ENV#` for network-exposure refinement; high-maturity Protect control on the entry path | Base `AV:N` + private VPC / IP-allowlisted → `MAV:A`. Base `AV:N` + air-gap → `MAV:L` (only if reach truly requires local presence — a jump-box does not count). Base `AV:A` + facility VLAN that doesn't share the threat surface's L2 → `MAV:L` |
| **MAC** | `ENV#` says a precondition the attacker doesn't control is genuinely in play | Rate-limiting that forces a specific timing window → `MAC:H`. Generic WAF rules don't qualify — the attacker still controls when to fire |
| **MPR** | Auth front-end in front of the threat surface that issues credentials the threat model assumed absent | Base `PR:N` + corporate SSO requirement before the API is reachable → `MPR:L`. Base `PR:L` + admin-tier gating before this endpoint (zero-trust / step-up) → `MPR:H` |
| **MUI** | Deployment adds a meaningful click-through gate that base assumed absent | Base `UI:N` + browser security warning the user must dismiss → `MUI:R` only if the click meaningfully gates (most don't, per `risk-rating.md` § "User Interaction"). Habit click-through stays `UI:N` |
| **MS** | Sandbox / container / tenant isolation changes whether exploitation crosses an authority | Base `S:U` + multi-tenant escape becomes feasible in this deployment → `MS:C`. Base `S:C` + container hardening that genuinely prevents host escape → `MS:U` (rare; require a verified runbook drill as evidence) |
| **MC / MI / MA** | High-maturity control that reduces blast radius given the threat fires | Encryption at rest with KMS rotation + verified → `MC:L` or `MC:N` (depending on whether the threat reads from disk or the live process). Application-level integrity check verified per request → `MI:L`. Multi-region failover with verified drills → `MA:L`. Do **not** drop a CIA below the base just because the team "has a backup plan" — verification evidence is required |

**Data-sensitivity weights (CR / IR / AR):**

| Weight | When `H` | When `M` (default) | When `L` |
|---|---|---|---|
| **CR** (Confidentiality Requirement) | This deployment's data is PHI / PCI / regulated PII / source code / secrets | Default | Public or non-sensitive data |
| **IR** (Integrity Requirement) | Tampering changes a record that drives a regulated decision (clinical, financial, safety setpoint) | Default | Logs / metrics where staleness is tolerable |
| **AR** (Availability Requirement) | Loss of service causes patient harm / financial penalty / SLA breach / regulator notification | Default | Best-effort internal tooling |

Set CR / IR / AR per *threat*, not once for the whole system — a threat to the audit log's integrity may carry `IR:H` even on a system whose primary CR is `L`. Register the per-threat values in the registry row.

## Compute via the script

Same discipline as workflow A — never hand-derive scores; `scripts/cvss-calc.py` is the source of truth (the why is in `risk-rating.md` § "Computing band and score"). Once the environmental vector is constructed for every threat, run:

```
$ python3 scripts/cvss-calc.py --batch path/to/risk-registry.json --write
```

The script reads each registry row's `base_vector` and `environmental_vector`, populates `base_score` / `environmental_score` plus severity bands, and writes back in place. Single-vector verification works too — score one vector at a time to sanity-check the modifier reasoning.

## Residual rating + acceptance decision

Each registry row carries five fields beyond the scoring:

| Field | Source |
|---|---|
| `implemented_controls` | Round 2 inventory — the `SR-###` IDs that are `deployed` or `verified` and that this row claims credit for |
| `residual_rationale` | 1–2 sentences explaining why the environmental score is what it is given the implemented controls. Names the modifier shifts and the `ENV#` / `SR-###` IDs that drove them |
| `response` | `Mitigate` / `Eliminate` / `Transfer` / `Accept` — same taxonomy as the threat model's §3, applied to the *residual* (post-mitigation) risk |
| `decision` | For `Accept` rows: rationale, decision-maker (name + role), decided date. For `Transfer` rows: receiving party + concrete control they own. For `Mitigate` rows that are not yet at `verified` maturity: planned-completion date and tracker ID |
| `next_review_trigger` | What event reopens this row — control regression in CI, new deployment topology, regulator update, time-elapsed |

**The silent-transference / silent-acceptance anti-pattern is the same here as in §3 of the threat model.** A registry row that says `Accept` with no decision-maker is indistinguishable from a missed threat. A row that says `Transfer` without naming who is now responsible is a leak. See `validation.md` § "Anti-patterns".

## Emit the risk registry artifact

Two files, both produced by workflow B:

1. **`<system>-risk-registry.md`** — the human-readable registry. Header (deployment context, acceptability bar, link to threat-model report version + commit SHA), one row per threat, `ENV#` register, implemented-control summary, acceptance log. Template: `assets/risk-registry-template.md`.

2. **`<system>-risk-registry.json`** — the machine-readable companion. Same data, registry-schema shape. Schema: `assets/risk-registry.schema.json`. Validate before handing over:

   ```
   $ check-jsonschema --schemafile assets/risk-registry.schema.json <file>.json
   ```

Both files reference the source TM-BOM by filename + content hash so the registry's provenance is auditable. **Never emit a risk registry without the TM-BOM it scored against** — the registry is meaningless without the threat enumeration it sits on top of.

## Worked example

A threat from the demo TM-BOM:

- Threat: `t-1` — session token reuse across the public-internet boundary.
- Base vector: `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:N` → base score 9.1 (CRITICAL).

Workflow B inputs:

- `ENV1`: deployment is AWS prod-east-1, public-internet exposure via CloudFront + ALB.
- `ENV2`: corporate SSO (Okta) is required for browser sessions but **not** for the public API surface the threat targets (the threat is API-token replay against the unauthenticated registration flow).
- `SR-002` (rate-limit + per-IP throttle): `implemented: yes`, `maturity: verified` (k6 load test in CI, dashboard linked).
- `SR-005` (token binding to client cert): `implemented: planned`, `maturity: untested`. Excluded from credit.
- Data class: this surface returns no PHI / PCI; just usernames during registration.

Environmental modifiers derived:

- `MAV:N` (no change — still internet-reachable; SSO doesn't gate this surface).
- `MAC:H` (verified rate-limiting forces a precondition the attacker can't control — the attempt rate caps before token exfiltration is feasible).
- `MPR:N` (no change).
- `MC:L` (only usernames exposed, not the full PII set the threat model abstraction allowed).
- `IR:M` (default), `CR:L` (data class is non-sensitive on this surface), `AR:M` (default).

Environmental vector: `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:N/MAC:H/MC:L/CR:L`.

Score (via `scripts/cvss-calc.py`):

- `base_score: 9.1` (CRITICAL)
- `environmental_score: 6.2` (MEDIUM)

Registry row:

```json
{
  "threat_id": "t-1",
  "base_vector": "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:N",
  "base_score": 9.1,
  "base_severity": "CRITICAL",
  "environmental_vector": "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:N/MAC:H/MC:L/CR:L",
  "environmental_score": 6.2,
  "environmental_severity": "MEDIUM",
  "implemented_controls": ["sr-002"],
  "residual_rationale": "SR-002 verified rate-limit lifts AC to H (precondition not attacker-controlled); MC:L reflects this surface returning only usernames; CR:L reflects deployment data class.",
  "response": "Accept",
  "decision": {
    "rationale": "Residual MEDIUM with verified throttling and no PHI exposure; revisit when SR-005 ships.",
    "decision_maker": "A. Smith, Engineering Director",
    "decided_at": "2026-05-15"
  },
  "next_review_trigger": "SR-005 deployment, or any change that places PHI on this surface"
}
```

The acceptance is auditable: the score moved from CRITICAL → MEDIUM via three named modifiers (`MAC:H` from `SR-002`, `MC:L` and `CR:L` from `ENV3`), each tied to a documented control or `ENV#` statement; the decision-maker is named; the trigger for reopening the decision is concrete.

## Citations

- **FIRST.org** — CVSS 3.1 specification, §4 (environmental metric group), §7 (formula and the modified base / modified impact derivation).
- **MITRE Threat Modeling Playbook** — §2.5 silent transference / silent acceptance anti-patterns; residual-risk handoff discipline.
- **NIST SP 800-30 r1** — risk-assessment vocabulary, threat-source taxonomy (already mirrored in TM-BOM `threats[].sources`).
- **ISO 27005** — residual-risk framing; acceptance criteria as an organizational decision (paraphrase).

Regulated-industry extensions — medical-device ISO 14971 / TIR57 `severity × P1 × P2` composition over the environmental score — live in `industries/medical/risk-rating.md`.
