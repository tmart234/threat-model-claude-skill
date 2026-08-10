# Risk rating — base CVSS 3.1

> **Last verified**: 2026-05. CVSS 3.1 specification (FIRST.org) and the OWASP Risk Rating Methodology both update; re-confirm against first.org/cvss and owasp.org before citing factor lists or version numbers in a deliverable.
> **Sources paraphrased**: CVSS specification (FIRST.org, public — full base-metric definitions and the score formula); OWASP Risk Rating Methodology (CC-BY 4.0); Stellios, Kotzanikolaou & Grigoriadis (Computers & Security 107, 2021) — CVV / pruning math (paraphrase, see methodologies.md for full citation); FMEA conventions (public); Adam Shostack and OWASP critiques of DREAD (paraphrase).

> **Related**: ← `SKILL.md` § "Threat enumeration" (the row format these columns populate) • `risk-registry.md` (workflow B — environmental scoring + deployment interview + acceptance decisions, the separate downstream artifact) • `methodologies.md` (cross-stratum scoring) • `validation.md` (Q4 cross-stratum check) • `stpa.md` (where physical-harm severity lives — not on the threat row). Regulated-industry extensions (e.g. medical-device ISO 14971 / TIR57 mapping and clinical-context CVSS) live in the relevant `industries/<industry>/` pack.

This file is the **base / intrinsic** scoring rubric — what a threat is worth on its own, before any deployment context. Each threat row carries a **full CVSS 3.1 base vector**; the vector is the auditable artifact, and the human-facing table shows the **qualitative severity band** it maps to (Critical / High / Medium / Low), not a decimal. The decimal score is computed deterministically by `scripts/cvss-calc.py` (never hand-derived) and carried only in the machine-readable TM-BOM and in the verified Workflow B pass — see § "Why a band at design time, not a decimal" below. Environmental scoring (deployment context, implemented controls, residual risk, acceptance) is a **separate downstream pass** — see `risk-registry.md`.

## Why a band at design time, not a decimal

A design-time threat is a **hypothesis**, not an observed vulnerability. CVSS was built to score *known* vulnerabilities with observed characteristics; reporting a hypothesis to one decimal place (`9.1`) borrows that instrument's apparent precision without its evidentiary basis. The vector is worth keeping — it forces and records the real reasoning (how the attacker reaches the element, what privilege they need, what breaks). The *decimal* is false precision: it invites teams to sort `8.9` above `8.7` as if that distinction were measured, when both are guesses in the same Critical/High neighborhood.

So at design time (Workflow A, this file):

- **Emit the vector** in every threat row — it's the standard, auditable form of the reasoning.
- **Show the band** (Critical / High / Medium / Low) in the human-facing `Severity` column, marked *(provisional)* — these are unvalidated hypotheses until code review / testing / red-teaming confirms them.
- **Carry the decimal only in the machine-readable TM-BOM** (the OWASP TML schema *requires* numeric `risks[]` fields — that's a tooling contract, not a human claim) and in **Workflow B**, where the score reflects a specific, control-inventoried deployment and has earned its precision.

The band is the defensible granularity for a hypothesis. The decimal earns its place only once the threat is verified and contextualized.

## Two outputs, two layers — what lives where

| Layer | Belongs in | Contains |
|---|---|---|
| **Base / intrinsic** (this file) | Threat model report (markdown) + TM-BOM JSON | CVSS 3.1 base vector per threat; **severity band** in the markdown table; computed decimal score only in the TM-BOM `risks[]` enums derived from the vector |
| **Environmental / residual** (`risk-registry.md`) | Risk registry artifact (separate file, markdown + JSON) | CVSS 3.1 environmental vector per threat; environmental score; residual rating; implemented-control inventory; acceptance decision |

**The threat model report and TM-BOM never carry environmental scoring.** They describe the system as-designed; the registry describes one specific deployment. The split exists because the same threat model is scored differently for different deployments (cloud-managed vs. on-prem vs. air-gapped), and re-scoring shouldn't require re-doing the threat model.

## CVSS 3.1 base vector — the eight required metrics

Each §2 threat row carries one vector string of the form:

```
CVSS:3.1/AV:_/AC:_/PR:_/UI:_/S:_/C:_/I:_/A:_
```

Pick each metric once per row; the script reads the string and emits the severity band (and, for the TM-BOM, the decimal score). The §3 sort uses the band — no separate ranking heuristic to apply.

**Attack Vector (`AV`) — how the attacker reaches the element**

| Value | Meaning | Typical example |
|---|---|---|
| `N` | **Network** — reachable across an L3 boundary (Internet or routed VPN) | Public REST endpoint; cross-VPC service mesh; internet-exposed MQTT broker |
| `A` | **Adjacent** — reachable from the same L2 segment / Bluetooth Classic / facility-wide Wi-Fi | On-segment ARP spoofing; rogue AP within facility coverage; CAN bus on the same vehicle |
| `L` | **Local** — requires a shell / process on the host or short-range RF (BLE LE, NFC, inductive ≈ 10 ft) | Privilege escalation from an authenticated session; exploit via BLE in physical proximity |
| `P` | **Physical** — requires bodily contact with the device | Debug-port probe; chip-off; USB plugin requiring case-open |

Wireless-range distinction: short-range BLE / NFC / Zigbee → `L`, facility-wide Wi-Fi / Bluetooth Classic → `A`.

**Attack Complexity (`AC`) — conditions beyond the attacker's control**

| Value | Meaning |
|---|---|
| `L` | Low — repeatable; the attacker can carry out the attack at will |
| `H` | High — requires preconditions the attacker doesn't control (race window, specific target configuration, victim interaction beyond a click, defender misstep) |

`AC:H` is the *exception*, not the default. If the attacker can run the attack on demand, it's `AC:L` even when the attack is technically sophisticated. Don't credit obscurity of proprietary protocols, hard-coded keys, or undocumented service commands as `AC:H`.

**Privileges Required (`PR`) — what credentials/role the attacker needs *before* the attack**

| Value | Meaning |
|---|---|
| `N` | None — anonymous attacker |
| `L` | Low — any authenticated user (regular tenant, logged-in user, normal device user) |
| `H` | High — administrator / service account / privileged role |

**User Interaction (`UI`) — does a victim have to do something?**

| Value | Meaning |
|---|---|
| `N` | None — the attack succeeds without victim action |
| `R` | Required — a victim must do something (click, open, plug in) that *meaningfully gates* the attack. A habituated click-through prompt that users dismiss reflexively does not gate; score `UI:N` and treat the prompt as a missing control. |

**Scope (`S`) — does the impact cross a security authority?**

| Value | Meaning |
|---|---|
| `U` | Unchanged — the vulnerable and impacted components are in the same security authority (same trust zone, same process, same OS isolation domain) |
| `C` | Changed — exploitation reaches a component governed by a *different* security authority (cross-tenant escape, container-to-host, hypervisor escape, browser sandbox → host) |

**Confidentiality / Integrity / Availability (`C` / `I` / `A`)** — for each property, score the worst-case impact on the *impacted* component:

| Value | Meaning |
|---|---|
| `N` | None — no impact on this property |
| `L` | Low — partial / limited / reversible impact (small data subset, integrity-impacting but recoverable, intermittent service degradation) |
| `H` | High — total / serious / irrecoverable impact (full dataset disclosed, integrity broken in a way that requires re-keying or data recovery, full service outage) |

A threat with `C:N/I:N/A:N` isn't a threat — at least one CIA metric must be non-`N`. Repudiation threats violate `I` (audit-trail integrity); Spoofing almost always includes `I`; DoS is `A`.

**Safety hazards** (physical harm to people, equipment, or the environment) are *not* captured in the CIA metrics. They live in the STPA section as `H-#` IDs with their own severity scale (`references/stpa.md`). Cross-reference the hazard ID in the threat row's `Element` cell when a threat triggers a hazard, e.g. *"Auth Service (P1) → H-2"*. For regulated safety-critical industries, the composition of the cyber row with the hazard severity into a regulator-facing safety-case view is industry-specific — for medical devices, the ISO 14971 / AAMI TIR57 `severity × P1 × P2` mapping is in `industries/medical/risk-rating.md`.

## Computing band and score — `scripts/cvss-calc.py`

Don't derive bands or scores by hand. `scripts/cvss-calc.py` is a thin wrapper around the [`cvss`](https://pypi.org/project/cvss/) PyPI library (MIT-licensed, Red Hat-maintained); it auto-detects vector version and supports CVSS 3.0, 3.1, and 4.0. Install once: `pip install -r scripts/requirements.txt`. LLM arithmetic on the formula is unreliable and unauditable — call the script.

**Single vector** (during enumeration). The script prints `<decimal> <BAND>`; for the §2 markdown table take the **band** (the right-hand word), not the decimal:

```
$ python3 scripts/cvss-calc.py "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H"
9.8 CRITICAL
```

→ the `Severity` cell reads `Critical *(provisional)*`. The decimal `9.8` is for the TM-BOM only.

**Batch over a TM-BOM** (after enumeration is done):

```
$ python3 scripts/cvss-calc.py --batch path/to/tm-bom.json --write
```

`--batch` reads CVSS vectors from `extensions["threat-modeler.tmskill/cvss-vector-by-threat"]`, scores each, and (with `--write`) populates the `risks[].likelihood / impact / level / score` fields the OWASP TML schema requires. The mapping from CVSS score to those enums is in § "Translation to TM-BOM `risks[]` enums" below.

For self-verification: `python3 scripts/cvss-calc.py --test` checks the wrapper against 10 published FIRST.org reference vectors plus a CVSS 4.0 smoke test.

CVSS 4.0 vectors are accepted by the same CLI — useful when an industry pack scores in 4.0 (the medical pack's Supplemental metrics — Safety, Automatable, Recovery, Provider Urgency — are 4.0-specific).

## §3 sort heuristic — which threats triage first

Sort §3 mitigation rows by **severity band, descending** (Critical → High → Medium → Low). Within a band, don't manufacture a decimal-precision ordering the hypotheses can't support — order by the tiebreaks below. Tiebreaks:

1. **STPA hazard linkage** — threats that reference an `H-#` from the STPA section sort above non-safety threats in the same band.
2. **Amplifiers and compound pairs** — a threat whose main effect is to raise the likelihood or impact of *other* threats (log tampering that removes the detection path, a rate-limit bypass, config disclosure that makes an exploit reliable) scores low alone and sorts to the bottom, which inverts its real priority. Sort it at the band of the highest threat it amplifies and name that `T#` in §3 prose. Likewise, where two threats are dangerous only together (an auth bypass reachable during failover), sort the pair at the combined band, not each at its own.
3. **Reviewer judgment** — record any further tiebreak rationale in §3 prose so the order is auditable. (The TM-BOM's decimal score is available as a within-band tiebreak when a team genuinely needs a total order, but treat it as a weak signal, not a measurement.)

Cost of fix is factored *after* the technical sort (a top-base-score threat with a $50k fix and a mid-score threat with a 1-line fix often both get done — see § "A note on prioritization" below).

## Translation to TM-BOM `risks[]` enums

The OWASP TML schema (`tm-bom.md`) requires `risks[]` rows with the enums `likelihood`, `impact`, `level`, and the 0–25 integer `score`. These are **derived from the base CVSS score** at TM-BOM emission — no separate hand-judgment. `scripts/cvss-calc.py --batch ... --write` populates them automatically.

**Mapping from CVSS base score and impact sub-score:**

| CVSS base | `level` | CVSS impact sub-score | `impact` |
|---|---|---|---|
| 0.0 | `very_low` | < 1.0 | `negligible` |
| 0.1–3.9 | `low` | 1.0–2.5 | `minor` |
| 4.0–6.9 | `medium` | 2.5–4.0 | `moderate` |
| 7.0–8.4 | `high` | 4.0–5.5 | `major` |
| 8.5–9.4 | `very_high` | ≥ 5.5 | `severe` |
| 9.5–10.0 | `critical` | | |

`likelihood` follows `level` (avoiding a second-axis derivation that has to be reconciled): `very_low` → `rare`, `low` → `unlikely`, `medium` → `possible`, `high` / `very_high` → `likely`, `critical` → `certain`. `score` (0–25) is `round(base_score × 2.5)`.

The exact thresholds are in `scripts/cvss-calc.py` § `tm_bom_enums`. Adjust both the table and the script together; the script is the source of truth at emission time.

### Worked example

A flow-centric threat: anonymous network-reachable session-token replay against the auth service.

- Vector: `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:N`
- Script: `python3 scripts/cvss-calc.py "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:N"` → `9.1 CRITICAL`
- **§2 `Severity` cell**: `Critical *(provisional)*` — the band, not `9.1`.
- TM-BOM enums (from `--batch ... --write`, machine artifact only): `level: very_high` (9.1 falls in 8.5–9.4), `score: 23` (round(9.1 × 2.5)), `impact: major` (impact sub-score ≈ 5.18, under the 5.5 cutoff for `severe`), `likelihood: likely`

Re-run the script — copy-paste the JSON output instead of doing arithmetic.

```json
{
  "symbolic_name": "t-1",
  "likelihood": "likely",
  "impact": "major",
  "score": 23,
  "level": "very_high"
}
```

A second example, a control-loop threat cross-referenced to STPA `H-2` (Catastrophic):

- Vector: `CVSS:3.1/AV:A/AC:L/PR:N/UI:N/S:C/C:N/I:H/A:H`
- Don't guess — run the script. The hazard cross-reference (`H-2`) modifies *sorting* in §3 (rule 1 above), not the base score itself. Patient-harm framing lands in workflow B's environmental pass or in the medical-pack ISO 14971 / TIR57 view, not in the row's intrinsic vector.

## Safety severity — STPA, not the threat row

Physical-harm severity isn't encoded on the threat row. The STPA section (`references/stpa.md`) carries the system's losses → hazards → constraints chain with severity at the hazard level. When a threat triggers a hazard, the threat row references the `H-#` in its `Element` column; the safety case is read by composing the threat's exposure (the base vector) with the hazard's severity, not by adding a severity column to every row.

This separation is exactly what running STPA *and* STRIDE buys you: STPA produces hazards independent of attacker intent (a sensor failure causes the same hazard a tampering attack does), and the cyber row records only the cyber half. For regulated safety-critical industries, the composition of the cyber row with the hazard severity into a regulator-facing safety-case view is industry-specific — for medical devices, the ISO 14971 / AAMI TIR57 `severity × P1 × P2` mapping is in `industries/medical/risk-rating.md`.

## When to use OWASP Risk Rating Methodology instead

If the user wants a more structured numeric model — typically for regulatory submissions, FMEA-style analysis, or alignment with an existing risk register that isn't CVSS-shaped — use OWASP Risk Rating Methodology (OWASP-RR).

OWASP-RR scores threat agent factors (skill, motive, opportunity, size), vulnerability factors (ease of discovery, ease of exploit, awareness, intrusion detection), technical impact factors (loss of confidentiality, integrity, availability, accountability), and business impact factors (financial damage, reputation, non-compliance, privacy violation). Each on a 0–9 scale. Average to get likelihood and impact, combine for risk.

Reference: https://owasp.org/www-community/OWASP_Risk_Rating_Methodology

For regulated submissions, FMEA-style scoring (severity × occurrence × detection) is often expected by quality / regulatory teams. If that's the constraint, mirror the FMEA scale rather than inventing a parallel scoring scheme. Industry-specific extensions (e.g. medical-device FMEA / ISO 14971 specifics) live in the relevant `industries/<industry>/` pack.

## CVSS-based attack-path risk (cyber-physical IoT)

Use this **only** when the threat being rated is a composed *path* across several devices in one physical space (multi-device IoMT room, plant-floor cabinet, robotics cell, smart building zone) and the composition is what makes it dangerous — no single hop scores high under per-element rating, so the row-level base score under-rates the chain. This is a path-scoring supplement, not a third numeric option for ordinary single-element threats; for those, stick with the row-level base vector (or OWASP-RR if the team needs the extended factor list).

Each hop carries a CVSS base score on the standard 0.0–10.0 scale (or a CVV — Cyber-physical Vulnerability Vector — extending CVSS with physical-interaction parameters per Stellios et al. 2021). The path's per-hop scores are normalized to the unit interval (`s_i = CVSS_i / 10`) and the **path score is the product of per-hop normalized scores**: `S_path = ∏ (CVSS_i / 10)`. Lower products mean less feasible composed paths.

**Default pruning threshold**: drop any path whose product falls below `0.05` *before* expanding the next hop. This is the value Stellios et al. demonstrate keeps the working set small enough for human review on room-scale graphs (single-digit / low-tens of paths rather than thousands). Adjust upward (e.g. `0.10`) when the analyst wants only the most-feasible chains, or downward (e.g. `0.01`) when the system has high consequence and the team is willing to review more paths. **State the threshold explicitly in §1 prose** so the artifact is auditable — e.g. "Path-risk pruning threshold: `S_path ≥ 0.05` (Stellios default)."

**Worked example — three-hop cyber-physical path** (rogue BLE peripheral → Wi-Fi AP → safety-critical controller):

| Hop | Surface | CVSS | Normalized |
|---|---|---|---|
| H1 | P3 — rogue BLE peripheral DoSing the 2.4 GHz band shared with the AP | 6.5 | 0.65 |
| H2 | P2 — degraded AP retransmits expose the controller's mTLS-less management VLAN | 7.5 | 0.75 |
| H3 | P1 — exposed serial console on the controller accepts unauthenticated commands | 8.8 | 0.88 |

`S_path = 0.65 × 0.75 × 0.88 ≈ 0.43`. Above the `0.05` default threshold by an order of magnitude — keep the path and triage it.

A second candidate path that scores `0.65 × 0.30 × 0.20 ≈ 0.039` falls below the default threshold and is dropped before further expansion (any deeper hops can only make the product smaller, since each `s_i ≤ 1`). The pruning argument is exactly that: the product is monotone-non-increasing in path length, so a sub-threshold prefix never produces a super-threshold extension.

The per-element OWASP-RR table still lists the individual flaws; the path-risk table lists the composed attack chains and is what gets triaged. Construction technique: `methodologies.md` § "Risk-prioritized cyber-physical attack paths".

## Why DREAD is discouraged

DREAD (Damage, Reproducibility, Exploitability, Affected users, Discoverability) was a common scoring model. Both OWASP and Shostack note that DREAD scores tend to be wildly inconsistent between raters — the per-factor definitions are too subjective, and averaging subjective numbers doesn't make them objective. The CVSS 3.1 base vector above is at least anchored to observable design properties of the system and computed by a published formula.

If a stakeholder insists on DREAD, deliver it but flag the limitation in the model.

## A note on prioritization

Risk rating is for triage, not for replacing engineering judgment. The Manifesto-aligned approach: "ranking should be based on the mathematical product of an identified threat's likelihood and its impact" but in practice "include the work to fix a problem" in the prioritization. A top-of-sort threat with a $50k fix and a mid-sort threat with a 1-line fix should usually both get done.

Don't let scoring become the goal. The goal is fixing things.
