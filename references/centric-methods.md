# Centric methods — choosing the entry point

> **Last verified**: 2026-05. The entry-point taxonomy is stable across the Shostack 2014 / Manifesto 2020 frame; re-confirm with the Threat Modeling Manifesto site before citing the "Multiple representations" pattern verbatim.
> **Sources paraphrased**: Adam Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014) — Chapter 2 framing of asset / attacker / software focus and the asset-centric / attacker-centric critiques (paraphrase only; substantive direct quotes require Wiley/Shostack attribution); Threat Modeling Manifesto 2020 (CC-BY 4.0); NIST SP 800-154 Draft 2016 (US public domain — see data-centric.md for full attribution); Tatam, Shanmugam, Azam & Kannoorpatti, *A review of threat modelling approaches for APT-style attacks*, Heliyon 7 (2021, CC-BY 4.0) — for the attacker-centric APT-style toolkit; MITRE ATT&CK incl. Groups index (CC-BY-4.0); Pols, *The Unified Kill Chain* (2017, public — paraphrase).

> **Related**: ← `SKILL.md` • `methodologies.md` (categorization-lens choices: STRIDE / LINDDUN / PASTA / **STPA** …) • `data-centric.md` (data-centric workflow deep-dive) • `stpa.md` (safety+security joint hazard analysis — runs as a supplement to flow-centric + STRIDE, not an entry point) • `stride-prompts.md` (STRIDE-as-generation prompts).

This file is the **canonical home** for the entry-point taxonomy and the generation-vs-characterization distinction. SKILL.md and `methodologies.md` reference this; don't duplicate.

> All models are wrong; some are useful. Threat modeling methods are abstractions of reality; what differs between them is the entry point.

This file is about the **entry point** to threat generation — the question of "what do I look at first to enumerate threats?" — not about which methodology (STRIDE / LINDDUN / PASTA) you apply once you're enumerating. Those are separate decisions:

```
ENTRY POINT (centric method)        +    LENS (categorization)
──────────────────────────────             ────────────────────
asset-centric                              STRIDE
data-centric (NIST SP 800-154)             LINDDUN
flow-centric                               CAPEC
process-centric                            ATT&CK
user-needs-centric                         kill chain
attacker-centric                           CWE
code-centric                               CVSS
```

For example, "STRIDE-Per-Element" is really *flow-centric generation + STRIDE characterization*. STRIDE is doing the prompt work; the DFD is doing the coverage work. Confusing the two leads people to think STRIDE alone is a complete approach. It isn't — STRIDE is a categorization lens that needs an entry point to be applied against.

> **Note on STPA.** STPA is *not* an entry point in this taxonomy — it's a safety+security joint hazard analysis that produces hazard scenarios (a superset of threats), not threats per se. It runs as a **supplement** alongside flow-centric + STRIDE (cross-references threats and adds non-adversarial safety failures STRIDE misses), never as a replacement: STPA centres on the control loop and under-covers the cyber surface (telemetry, OTA, admin UI, audit) where STRIDE is needed. Regulators that ask for a joint safety+security artifact (FDA / IEC 62304 / IEC 81001-5-1 / IEC 61508 / ISO 26262) accept cross-referenced threats + hazard scenarios as the integration form. It belongs with the methodology choices in `methodologies.md`, not here. Use it for safety-critical systems where physical harm is the worst case (medical infusion pumps, ventilators, ICS, automotive, robotics). See `stpa.md` § "How STPA fits".

### Mapping to Shostack's three approaches

Shostack's *Threat Modeling: Designing for Security* (Ch. 2) frames structured threat modeling as a choice between three approaches: **focusing on assets, focusing on attackers, or focusing on software** — and recommends focusing on software. His "focus on software" maps onto a cluster of entry points in the more granular taxonomy used here: flow-centric, process-centric, and user-needs-centric all model the software (or system) directly via DFDs, workflow descriptions, or user stories. This skill's default — flow-centric generation with STRIDE-Per-Element — is squarely inside Shostack's "focus on software" recommendation.

User-needs-centric, code-centric, and data-centric entries below are extensions beyond Shostack's three categories — they capture modes of work (abuse-case inversion, implementation review, and data-lifecycle modeling per NIST SP 800-154) that have become more visible in the threat-modeling community since 2014.

## Generation vs. characterization

A subtle but important distinction:

- **Generative methods** *produce* threats. The DFD + asset list + user stories are generative — they create the surface area you enumerate against.
- **Characterization layers** *organize* threats. STRIDE, CAPEC, CWE, ATT&CK, CVSS all categorize threats once you have them.

STRIDE is unusual in that it can be used both ways: as a per-element prompt (generative — "what could go wrong at this element across these six axes?") and as a post-hoc bucket ("this finding is a Tampering issue"). Be explicit about which way you're using it. This skill defaults to using STRIDE generatively (as per-element prompts) inside a flow-centric or asset-centric entry point.

## What a threat model produces

Output of a threat model is **a set of hypothesized attack scenarios, not confirmed vulnerabilities**. A threat is something an attacker might attempt; a vulnerability is a confirmed weakness on this specific system; a risk is what materializes when a threat exploits a vulnerability. Threat modeling produces hypotheses about what *could* go wrong, which then need validation (typically code review, testing, or operations) to determine whether the vulnerability actually exists in the implementation.

This is why code-centric review is a validation layer, not a generation method (see below) — and it's why threat models go stale: the system's implementation drifts and the hypotheses need re-checking.

## The entry points

### Asset-centric

**Start by**: enumerating "crown jewel" assets and working backwards. For each asset, ask "how could this be compromised?" and walk STRIDE.

**Strengths**:
- FAIR-style thinking (impact-anchored, ties naturally to business risk).
- Maps cleanly to DFD elements — assets are usually processes or data stores.
- Pairs naturally with STRIDE-Per-Element.

**Weaknesses**:
- Coverage is bounded by the asset inventory, and people are notoriously bad at asset inventory. Forgotten assets = forgotten threats.
- Tends to under-weight assets that aren't crown jewels but are reachable stepping stones (the dev VM, the build server, the metrics endpoint).

**Use when**: the system has a small number of obvious high-value assets (regulated-data store, signing key, safety-critical control loop). Less useful when "everything is sensitive."

**Shostack's critique** (Ch. 2): "There's no direct line from assets to threats, and no prescriptive set of steps. Essentially, effort put into enumerating assets is effort you're not spending finding or fixing threats." Asset enumeration tends to bog down in arguments about what *counts* as an asset (he distinguishes "things attackers want," "things you want to protect," and "stepping stones," which mostly overlap). The output of all that work is a list of things to look for in your software model — at which point you might as well have started with the software model. Asset thinking is most useful for *prioritizing* threats once you've found them, not for finding them in the first place.

### Data-centric (NIST SP 800-154)

**Start by**: pick one piece of data (e.g. "a customer record", "a refresh token", "a firmware image"). Enumerate every **authorized location** the data can exist in across its lifecycle — **storage / transmission / execution / input / output** — then walk attack vectors per location. Defined in NIST SP 800-154 (Draft, *Guide to Data-Centric System Threat Modeling*, 2016).

**One-line distinction**: flow-centric draws the system and walks elements; data-centric picks the data and walks its lifecycle.

**Strengths**: forces narrow, explicit security-objective scope (drop objectives that don't apply, e.g. PHI = C+I, not A); catches lifecycle-only locations the DFD doesn't render (process memory, core dumps, debug logs); aligns with data-typed regulatory framings (HIPAA / GDPR / PCI / ITAR / FDA).

**Weaknesses**: bounded by chosen data scope (multi-class systems → multiple passes); misses system-level threats unrelated to the chosen data; one data class per pass — see `data-centric.md` for the misapplication callout.

**Use when**: a specific data type dominates (PHI, signing keys, tokens); regulatory framing is data-typed; "everything is sensitive" makes asset-centric flounder. Often the *primary* contextual entry point for regulated, data-typed work.

**Distinction from asset-centric**: asset-centric enumerates broadly across kinds of things ("what crown jewels exist?"); data-centric drills the lifecycle of one thing ("for *this* data, where can it be?"). They overlap but the entry move is different.

**Deep dive**: workflow (the four NIST steps, three modes for acquiring the data scope, per-data-class scoping rule, STRIDE-against-locations caveat, hybrid bridge to flow-centric, and worked example) is in `data-centric.md`.

### Flow-centric

**Start by**: enumerating data — what data exists, where it lives, where it goes — then ask "how does the data move?" Draw the processes and connections that handle each flow, then enumerate threats per element with STRIDE.

**Strengths**:
- Pairs with STRIDE-Per-Interaction, which is the most thorough STRIDE variant.
- Wide coverage — every flow gets attention.
- Forces you to surface trust boundaries (every boundary crossing is interesting).

**Weaknesses**:
- Doesn't capture emergent behavior — flows don't tell you what happens when two unrelated processes both have a race condition with the same store.
- Flattens time to a single flow. "What happens after the attacker is in" is hard to express.

**Use when**: this is the default entry point for most engineering-team threat modeling. It's what OWASP teaches and what this skill defaults to.

### Process-centric

**Start by**: enumerating operational workflows — incident response, deployment, on-call escalation, key rotation, account provisioning, support handoffs — and asking "how would an attacker exploit each step?"

**Strengths**:
- Threats are temporal, not structural. Captures attacks that depend on *when* something happens (a window during deploy, a race during rotation, a gap during handoff).
- Surfaces operational and human-factors threats that flow-centric misses entirely.

**Weaknesses**:
- Depends on having process documentation — or someone with deep operational knowledge — that's accurate. Many orgs don't.
- Easy to miss processes that exist but aren't named.

**Use when**: the system has significant operational surface (regular deploys, on-call rotations, key/credential rotations, manual approval steps). Pair with flow-centric, don't substitute.

### User-needs-centric (abuse-case inversion)

**Start by**: take a user story or a stated user need, then apply an inversion lens — for each "user can do X", ask "what if a different user / unauthorized user / malicious user does X?" and "what if this user does X to a target they shouldn't?". Generate threats from the abuse of intended functionality.

**Strengths**:
- Highly specific threat language ("a user can view another user's drafts" is more useful than "broken access control").
- Feature-complete — easier to avoid missing a feature, since every user story gets inverted.
- Surfaces business-logic flaws that STRIDE-Per-Element will not catch.

**Weaknesses**:
- Often lacks asset context — when inverting "user can export a report", you sometimes don't know what data the report actually contains. Needs flow-centric or asset-centric context layered in.
- Coverage depends on the user-story inventory being current.

**Use when**: the system has rich business logic, multiple user roles, or workflow complexity. Especially valuable for clinical software, multi-tenant SaaS, and anything with delegation or approval flows.

### Attacker-centric (persona non grata, attack trees, intel-driven APT modeling)

**Start by**: characterize the attacker's capabilities (e.g. APT28, an insider, a script kiddie). From their TTPs, enumerate possible attacks against your system.

**Strengths**:
- Sophisticated, intel-driven. Useful for layered detection design.
- Surfaces attacks specific to a known adversary's capabilities.

**Weaknesses**:
- Requires the adversary to be known, prioritized, and capability-assessed (ATT&CK groups, threat intel feeds). Most teams don't have this.
- Tends to overweight the named adversary and miss everyone else.
- Models the *attacker's* perspective rather than your system's threat surface.

**Use when**: your environment is one with named, characterized adversaries — government / classified work, nation-state-target finance, defense contractors, healthcare during active APT campaigns, energy / ICS where state actors are credible. For attack trees specifically (a common attacker-centric tool) — when to reach for one, and the position on attack trees in medical-device work — see `methodologies.md` § Attack trees.

**Shostack's critique** (Ch. 2): even with detailed attacker personas, "attacker lists or even personas are not enough structure for most people to figure out what those people will do. Engineers may subconsciously project their own biases or approaches into what an attacker might do." Talking about human attackers can be useful for making threats feel concrete to non-security stakeholders ("a spy might do X") — but that's a *communication* benefit, not a methodological one, and it can backfire if it leads to "no one would ever do that" dismissals. Shostack recommends against attacker-centric modeling as the primary approach.

**When you do reach for it anyway — the intel-driven toolkit (Tatam et al., 2021).** When the system *is* a credible APT target and sector CTI gives you named adversaries to work with, attacker-centric is the right framing and the §1 personas table is the spine. Do it with the modern toolkit rather than free-text adversary descriptions:

- **Bind personas to ATT&CK Groups (`G####`).** Every named-adversary persona carries one or more canonical `G####` IDs (APT29 = `G0016`, FIN7 = `G0046`, Volt Typhoon = `G1017`, etc.). Persona-to-group is many-to-one — a single `external-targeted-apt` persona can carry multiple `G####` IDs; don't fragment personas per alias. The ATT&CK Groups index lists ~150+ groups with hundreds of aliases — let the source ISAC / national CERT / vendor CTI feed pick the canonical `G####` rather than naming aliases ad hoc. This is the binding that makes "sector is targeted" an evidenced statement: each `G####` page lists the techniques the group has actually used, and those techniques feed directly into the operational stratum (§2.2) without re-enumeration.
- **Calibrate via TLP:CLEAR / TLP:GREEN memos (TLP 2.0).** Public sector ISAC memos (H-ISAC for medical, FS-ISAC for finance, E-ISAC for energy, MS-ISAC for state/local, Auto-ISAC, etc.) and national CERT advisories (CISA, NCSC-UK, BSI, ACSC, JPCERT) are the calibration source for *which* `G####` groups currently target the sector. Pin the persona-to-group list to current memos, not to historical examples.
- **Model multi-stage, non-linear attacks with the Unified Kill Chain (Pols, 2017).** APT operations are not single forward passes through the Lockheed Martin 7-stage chain. Pols's 18-phase Unified Kill Chain synthesizes the Cyber Kill Chain with ATT&CK, adds internal-network phases (pivoting, discovery, privilege escalation, lateral movement, persistence), and is explicitly designed for **multi-stage, non-linear** attacks. Prefer it over the 7-stage chain for APT-style modeling; keep the 7-stage chain for executive summaries.
- **Accept backtracking as a first-class behavior.** Tatam et al. (2021) emphasize a finding the 7-stage chain obscures: APT operators **pivot back to prior stages when blocked** (re-reconnaissance after a failed exploit, switching delivery vector after detection, re-weaponizing for a different target inside the perimeter). Map a single threat to *multiple* stages when warranted, and use a threat tree (§2.1.d) over a linear stage-list when the attack has plausible alternate branches. The Unified Kill Chain accommodates this directly; the 7-stage chain does not.
- **CVSS exploitability subvectors still encode capability.** Skill / access / authentication-required are already in the CVV — re-running the prune on a single attack tree with different CVV thresholds gives you per-persona views without fragmenting the tree per attacker (see `methodologies.md` § Attack trees, "Adversary → CVSS mapping").

Bottom line on attacker-centric vs Shostack's critique: don't default to attacker-centric *as the primary entry point* (Shostack is right that engineers project), but when the system warrants it, run flow-centric + STRIDE as the spine *and* run an attacker-centric pass with the toolkit above. The two layers cross-reference: STRIDE finds the surface, the named adversary tells you which surface they actually hit.

### Code-centric (validation only)

**Start by**: read the actual implementation. Use code review (or LLM-assisted review) to extract assumptions and find facts the model didn't capture.

**Crucial framing**: code-centric is a **validation layer, not a generative method**. It's not "model-based" — it's implementation-based. It produces ground truth, which means it can confirm or *invalidate* assumptions made by any of the model-based methods above. If the model says "the database is on a private network" and the code reveals a hardcoded public connection string, the model was wrong.

**Strengths**:
- The only approach grounded in what actually exists.
- Maps best to CWEs (since CWE is a code-level taxonomy).
- Can reveal things nobody documented — undisclosed assets, unwritten processes, latent abuse cases.

**Weaknesses**:
- Bottom-up. Produces findings, not a coherent narrative. You'll know "function `parse_packet()` doesn't validate length" but not "this is the worst threat to the system."
- Needs a model-layer lens (one of the methods above) to give findings their full context.

**Use when**: validating an existing model, or when the model is suspiciously clean and you want to challenge it. Don't use code-centric *as* the threat model.

## Output characterization layers (these are not entry points)

A common confusion: people sometimes treat CAPEC, CWE, ATT&CK, CVSS, and even STRIDE as if they were entry-point methods. They're not. They're characterization / categorization layers applied to outputs:

- **STRIDE** — design-level threat categories (Spoofing/Tampering/...).
- **CAPEC** — design-level attack pattern catalog.
- **CWE** — code-level weakness taxonomy.
- **ATT&CK** — post-deployment / detection-layer adversary technique catalog.
- **CVSS** — vulnerability severity scoring.
- **Cyber Kill Chain** — adversary lifecycle stages.

You pick a centric method to *generate* threats and then optionally use one of these to *organize, communicate, or score* them. ATT&CK, in particular, is most useful for operational work (detection coverage, threat hunting, IR planning) — it's not the right primary lens for design-time modeling, even though it's sometimes positioned that way.

## What about supply chain and deployment threats?

These get treated as if they need their own methodology. They don't — they're inputs to the methods above that people just forget to enumerate.

- An Artifactory server is **an asset** — threat model it asset-centric.
- A CI/CD pipeline is **a process** — threat model it process-centric.
- A signed-firmware distribution flow is **a flow** — threat model it flow-centric.
- A "build engineer can promote a release" capability is **a user need** — invert it user-needs-centric.

The gap, when it exists, is an inventory problem (you didn't include the build server in your DFD), not a methodological one. The fix is to expand the inventory, not to add a "supply chain threat model" alongside.

## Choosing an entry point

Default for this skill: **flow-centric, with STRIDE-Per-Element as the lens**. It's the one most engineering teams know, OWASP teaches, and that pairs naturally with the DFD output this skill produces.

Supplement with one or more of:

- **Data-centric (NIST SP 800-154)** — when a specific data type dominates (PHI, signing keys, tokens) or when regulatory framing is data-typed (HIPAA / GDPR / PCI / FDA). Often the *primary* entry for regulated, data-typed work where "what threatens this record?" is the real question.
- **Asset-centric** — when you can name a small set of crown jewels. Quick to do alongside flow-centric.
- **User-needs-centric** — when the system has rich business logic. Catches what STRIDE misses.
- **Process-centric** — when operational surface is significant.
- **Code-centric** — at the end, as validation. Always optional but always valuable.

Generally avoid attacker-centric as the primary method outside of nation-state-target contexts. Use it surgically (one attack tree on one high-value target) when it adds value.

The Manifesto's "Multiple representations" pattern means it's *fine* to combine these — and often correct. Just don't produce more documentation than the team will read.
