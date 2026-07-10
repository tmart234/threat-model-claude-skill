# Risk Registry: <System Name> — <Deployment Name>

**Registry version**: 1.0.0
**Scored on**: <YYYY-MM-DD>
**Author(s)**:
**Reviewer(s)**:
**Status**: Draft / Internal / Reviewed / Approved

**Source threat model** — bind this registry to a specific TM-BOM so re-scoring is auditable:
- **Threat model report**: <relative path / URL / version>
- **TM-BOM JSON**: <relative path / URL>
- **TM-BOM content hash**: <sha256 of the TM-BOM file at scoring time>
- **Model version**: <`version` field from the TM-BOM>

**Acceptability bar** — the score / severity threshold above which a row requires further mitigation or explicit acceptance:
- Engineering default: residual score ≥ 7.0 (`HIGH`) requires Mitigate or named Accept.
- Regulator-facing bar (if applicable): <FDA / ISO 27005 / FedRAMP / sector-specific threshold>
- Corporate / governance bar (if applicable): <e.g. "no CRITICAL residual without C-level sign-off">

> Workflow B (`references/risk-registry.md`) defines the environmental-scoring procedure this registry is the output of. The companion JSON (`assets/risk-registry.schema.json`) carries the same content for machine consumption.

---

## 1. Deployment context

<1–2 paragraphs describing the deployment topology, regulatory posture, and the data classes actually handled in this deployment. Distinct from the system's design-time scope in §1 of the threat model.>

### Deployment assumptions register (`ENV#`)

> Falsifiable statements about the deployment. Distinct from the threat model's `ASM#` register, which captures design-time assumptions. Each row drives one or more CVSS environmental modifiers.

| ID | Statement | Source / evidence |
|----|-----------|--------------------|
| ENV1 | <e.g. "Deployment is AWS us-east-1 prod tenant; public-internet exposure mediated by CloudFront + WAF."> | <runbook / Terraform module / arch decision record> |
| ENV2 | | |

---

## 2. Implemented-control inventory

> Walked from the threat model's §3 mitigation table. `implemented` = `yes` / `partial` / `planned` / `no`. `maturity` = `verified` (verification activity passed) / `deployed` (shipped, not yet verified) / `partial` / `untested`. Controls below `deployed` maturity do not move CVSS modifiers — *intended* controls don't reduce residual risk.

| SR# | Title (from threat model) | Implemented | Maturity | Evidence | Gaps |
|-----|--------------------------|-------------|----------|----------|------|
| SR-001 | | yes / partial / planned / no | verified / deployed / partial / untested | <test ID / audit / runbook drill / monitoring dashboard> | <if partial or planned, what's missing> |
| SR-002 | | | | | |

---

## 3. Risk registry — one row per threat

> Each row carries base + environmental CVSS vectors, computed scores, the implemented controls that moved the modifiers, residual rationale, and the response. `base_score` / `environmental_score` are populated by `scripts/cvss-calc.py --batch <registry>.json --write` — do not hand-compute.

| Threat ID | Base vector | Base score | Environmental vector | Env score | Implemented SR# | Residual rationale | Response | Decision | Next review trigger |
|-----------|-------------|------------|----------------------|-----------|-----------------|--------------------|----------|----------|---------------------|
| t-1 | CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:N | <auto> | CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:N/MAC:H/MC:L/CR:L | <auto> | sr-002 | Verified rate-limit lifts AC to H; MC:L reflects this surface returning only usernames; CR:L reflects deployment data class. | Accept | Smith (Eng Dir), 2026-05-15 — revisit when SR-005 ships | SR-005 deployment, or any change that places PHI on this surface |
| t-2 | | | | | | | | | |

> **Response** values: `Mitigate` / `Eliminate` / `Transfer` / `Accept` — same taxonomy as the threat model §3, applied to the residual (post-control) risk in this deployment.
>
> **Decision** column shape:
> - `Mitigate` rows that aren't yet `verified` maturity: `<planned-completion date> — <tracker ID>`.
> - `Transfer` rows: `<receiving party>` + `<the concrete control they own>` (silent transference is the failure mode — see `references/validation.md` § "Anti-patterns").
> - `Accept` rows: `<decision-maker name + role>, <decided date>` + 1-line rationale. An undated / unnamed Accept is indistinguishable from a missed threat.

### Accept register — full rationale for every `Accept` response

| Threat ID | Rationale (why not Mitigate / Eliminate / Transfer) | Decision-maker (name / role) | Decided | Residual band | Re-review trigger |
|-----------|------------------------------------------------------|------------------------------|---------|----------------|--------------------|
| t-1 | Residual MEDIUM with verified throttling and no PHI exposure on this surface. | A. Smith, Eng Director | 2026-05-15 | MEDIUM | SR-005 deployment, or any change that places PHI on this surface |

---

## 4. Q4 — Validation

### Self-assessment checklist

- [ ] Registry references a specific TM-BOM file + content hash; re-scoring is reproducible
- [ ] Every `ENV#` is falsifiable and has a source / evidence link
- [ ] Implemented-control inventory walked the *entire* §3 mitigation table (no SR# missing)
- [ ] Every row's `base_vector` is identical to the source TM-BOM
- [ ] Every row's `environmental_vector` either matches the base vector exactly (no modifier set) or carries explicit `M*` / `CR` / `IR` / `AR` overrides
- [ ] Every modifier shift is traceable to an `ENV#` or to an `SR-###` with `maturity ≥ deployed`
- [ ] `base_score` and `environmental_score` were populated by `scripts/cvss-calc.py --batch` — no hand-computed values
- [ ] Every `Accept` row names a decision-maker and a decided date
- [ ] Every `Transfer` row names the receiving party and the control they own
- [ ] Every `Mitigate` row not yet at `verified` maturity carries a planned-completion date and tracker ID
- [ ] Every row has a `next_review_trigger`

### Reviewers

-

### Open questions / to validate

-

### Changelog

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0.0   |      |        | Initial registry against TM-BOM <model_version> |
