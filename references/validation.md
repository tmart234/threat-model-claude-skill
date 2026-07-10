# Validating the threat model (Q4)

> **Last verified**: 2026-05. The Shostack-derived checklists are stable; re-confirm against any post-2026 edition of *Threat Modeling: Designing for Security* before substantive citation.
> **Sources paraphrased**: Adam Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014) — Chapter 1 ("Checking Your Work") and Chapter 10 ("Validating That Threats Are Addressed"): three Q4 checks, diagramming checklist, validating-threats checklist, third-party / acquired-code inside-out approach (paraphrase only — substantive direct quotes require Wiley/Shostack attribution); Threat Modeling Manifesto 2020 (CC-BY 4.0) — values, patterns, anti-patterns (see § "The Threat Modeling Manifesto" below).

> **Related**: ← `SKILL.md` (entry point) • `methodologies.md` (hybrid framing) • `dfd-mermaid.md` (diagramming → checklist below) • `stride-prompts.md` (threats checklist below)

The fourth question — "Did we do a good enough job?" — is the most-skipped step. The Manifesto's "Admiration for the problem" anti-pattern lives here: lots of teams enumerate threats and never close the loop on whether the model is right, whether the responses landed, or whether the implementation actually matches the model. This file is dedicated to making Q4 a real activity, not a closing pleasantry.

This file is the **canonical home** of the three closing checklists this skill emits — Diagramming, Threats (hybrid: contextual / operational / strategic / cross-stratum), Validating-threats — and of the Manifesto anti-patterns and the artifact-level **failure-mode catalog** (second half of this file). SKILL.md and `dfd-mermaid.md` reference them; don't duplicate.

The frame and most of the practical wisdom here is paraphrased from Adam Shostack's *Threat Modeling: Designing for Security* (Wiley, 2014), Chapter 1 ("Checking Your Work") and Chapter 10 ("Validating That Threats Are Addressed"), with attribution.

## Three things to check

Shostack frames Q4 as three checks. The skill output should explicitly address each:

1. **Model/reality conformance** — Does the diagram match what was actually built?
2. **Task and process completion** — Has every threat been resolved (mitigated, eliminated, transferred, or explicitly accepted), and have those resolutions become tracked work items?
3. **Bug checking** — As the work proceeds, are the bugs/issues for each threat actually being closed, with mitigations tested?

## Model/reality conformance

The model goes stale fast. If the team did three architecture revamps after the diagram was last drawn, the threats found against the old diagram aren't necessarily relevant to what was built. Worse, threats against the *current* system that didn't exist in the old diagram have never been considered.

Concrete checks:

- Walk the diagram with someone who built the system and ask: *is this complete? is it accurate? does it cover all the security decisions made? could we start the next version with this diagram unchanged?* If everyone says yes, the model is good. If not, update it.
- Anytime threats led to substantial redesign or architectural change, re-check the diagram against the code at check-in time, or against the deployed system at deployment time. Do not assume the planned mitigation was implemented as drawn.
- For deployed/operational systems, "complexities of deployment often lead to on-the-fly changes" (firewall rules turned off in a pinch, IAM roles widened during incident response). If those happened, the threat model probably needs a revamp.

A useful framing for the conformance check: bring the people who made architecture or code changes into a room and have *them* explain what changed and which security features apply. (Heads up: this can devolve into security finding new threats against the new system, which can feel like moving the goalposts. Set expectations upfront.)

## Task and process completion

Every threat in the enumeration must have a recorded response. Skipping this is the signature of "admiration for the problem." For each threat:

- Was a response chosen? (Mitigate / Eliminate / Transfer / Accept — pick one.)
- For "Mitigate" — is there a concrete control, and is that control assigned an owner?
- For "Accept" — is the rationale recorded and the acceptance attributed to a named decision-maker?
- For "Transfer" — does the receiving party know they're now on the hook?
- Is each of these tracked in the team's normal bug/issue tracker?

The bug tracker integration matters. Threats that live only in the threat model document tend to get lost; threats filed as bugs are subject to the team's normal triage, prioritization, and review. **Bugs act as an exit point from threat modeling — they allow the normal machinery to take over and let you say "we're done threat modeling that."**

## Bug checking

As the team gets close to shipping or deploying, run a query for every threat-derived bug and check it. For each:

- Is it closed?
- If closed: is there a test that demonstrates the mitigation works?
- If open: has it been triaged with attention to the gravity of the bug, and either fixed or explicitly moved to the next revision?

A `tmtest` or `threat-model` tag/label on each bug makes this query trivial.

## Reviewed, not just received

The Q4 review check has a weak form and a real form, and they look identical on paper. The weak form: the document was sent to a second person, who read it, found nothing to say, and the checkbox got ticked. The real form: a second person *argued with it* — challenged an assumption, added a threat the author missed, pushed back on a mitigation as infeasible, or said "that's not how the firmware actually boots." Only the second form clears Q4's intent. A model one person wrote and no one contested isn't reviewed; it's circulated.

This is the artifact-level expression of two Manifesto positions (§ "The Threat Modeling Manifesto" below): the **Hero threat modeler** anti-pattern (one person with the special mindset is assumed sufficient) and the **People and collaboration > processes** / **Dialogue > documents** values. A threat model is a model of *disagreement-prone* judgments — where the trust boundary really sits, whether the operator network is actually segmented, whether that worst case is physically possible — and those judgments are wrong more often when only one head produced them.

For a model produced by the assistant from a paste, this matters more, not less: the assistant could not interview anyone, walk the deployment, or run the system, so the parts most likely to be wrong are exactly the parts a team member would catch in thirty seconds. Two concrete moves:

- **Treat the draft as v0.1, not a verdict.** The artifact's job is to get the right people arguing about the right gaps, not to settle the question. The Facilitation stance in `SKILL.md` § "Pick a mode" exists for precisely this — hand the draft back with the high-leverage assumptions and the "who needs to be in the room" callouts named, then let the team do the activity.
- **Record review as an event, not a state.** "Reviewed by J. Okafor (SRE), 2026-05-20 — flagged ASM3 as wrong, added T11" tells the next reader the review happened and bit. "Reviewed: ✓" doesn't.

## What this draft can't settle (and who can)

`SKILL.md` § "Mitigations and Q4" is the canonical home for this required closing block; the §4 template carries the table. The Q4-specific point: ranking by **leverage** (how much the threat picture moves if the guess is false), not by confidence, is what turns the block from a disclaimer into an agenda — the rank-1 row is the first thing to resolve. An empty or perfunctory block is itself a Q4 failure, and so is a block padded with questions the person in the session could have answered — the reviewer's tell is a "Who can answer" column that keeps naming the person who was sitting right there (those get asked before drafting, per `SKILL.md` § "Stop and ask, or state an assumption?").

## Eight Q4 dimensions (MITRE Threat Modeling Playbook §2.6.2)

The three Shostack checks above (model/reality conformance, task/process completion, bug checking) are the *activities* of Q4. The MITRE Threat Modeling Playbook §2.6.2 adds a complementary lens: **eight dimensions of completeness review** to apply across the artifact as a whole. Use these as a final pass over the full document before shipping. They overlap the Shostack checks rather than replacing them.

| Dimension | Question | Where this skill addresses it |
|---|---|---|
| **Completeness** | Has every applicable element / cell / threat / response been populated, with no silent omissions? | "Diagramming" and "Threats" checklists below; `stride-prompts.md` § "Empty STRIDE cells require an explicit rationale" |
| **Clarity** | Can a reader who wasn't in the room understand each entry? Are the terms defined, the abbreviations expanded, the diagrams legible? | `dfd-mermaid.md` § "Don't draw an eye chart"; the "Validating-threats" checklist's plain-language threat sentences |
| **Specificity** | Is each element appropriately specific and at the right level of detail for the intended audience? Protocols named (the actual wire protocol, not "traffic"), versions where they matter (TLS 1.2 vs 1.3), configuration modes (mTLS-required vs optional). | `dfd-mermaid.md` § "Diagramming checklist" ("every data flow is labeled with the actual protocol and authentication"); § "Failure-mode catalog" (below) ("Generic mitigations", "STRIDE label without a concrete attack") |
| **Traceability** | Can each threat trace back to a DFD element / asset / data class, and forward to a mitigation row, a derived requirement (`SR-###`), and a tracked bug? | `SKILL.md` § "Producing the threat model" ID conventions (`AS#` / `T#` / `V#` / `PR#` / `SR-###` / `ASM#`); § "Failure-mode catalog" (below) ("Mitigation table that doesn't match the threat table") |
| **Consistency** | Do the diagrams, threat tables, mitigation table, and prose tell the same story? Do strata cross-reference instead of contradicting? Does the §1 assumption register match what §2 / §3 lean on? | `SKILL.md` § "DFD" rule 3 ("Reconcile the DFD against §1 before threat enumeration"); the "Cross-stratum" subsection of the Threats checklist below |
| **Roles and responsibilities** | Is it explicit *who* owns each control, each `Accept`, each `Transfer`? For multi-party systems (vendor / customer / integrator; vendor / deployer / end-user), is the ownership boundary named on every threat that crosses it? | `SKILL.md` § "Mitigations and Q4" ("Avoid silent transference and silent acceptance"); § "Anti-patterns" (below) → "Silent risk transference / silent risk acceptance"; every `Transfer` row names the receiving party + threats covered + concrete control; every `Accept` row records `{rationale, decision_maker, decided_at}` |
| **Assumptions** | Is every assumption the model leans on captured in the §1 assumptions register (`ASM#`), in falsifiable form, and re-checked when the model is revised? | § "Document assumptions as you go" below; `SKILL.md` ID conventions (`ASM#` register placed early in §1) |
| **Rationales** | For every choice that could have gone another way — `Accept` vs `Mitigate`, which supplementary methodologies to load (LINDDUN, STPA, PASTA, attack tree), scope inclusion / exclusion, residual-risk acceptance — is the rationale recorded so the next reviewer can audit the decision? | The three Shostack checks above; `Accept`-row rationale field; `methodologies.md` supplement-selection guidance; §1 scope-out section |

The skill's three closing checklists below are *operational instances* of these eight dimensions — not a replacement. The Specificity and Roles-and-responsibilities dimensions in particular tend to fail silently in real artifacts (they don't block the document from looking complete), so promote them to first-class review items in the closing pass.

## The closing checklists

Drop these into the threat-model document itself with check-marks. The Diagramming and Validating-threats checklists are adapted from Shostack Chapter 1's end-of-chapter checklists; the Threats checklist is extended to cover this skill's hybrid output (three strata + cross-stratum).

### Diagramming checklist

- [ ] We can tell a story about how the system works without changing the diagram.
- [ ] We can tell that story without using the words "sometimes" or "also" — anywhere those came up, we broke the case into separate flows or added detail.
- [ ] We can look at the diagram and see exactly where the software will make a security decision.
- [ ] Every element is inside exactly one zone subgraph — no floating elements (`dfd-mermaid.md` § "Trust boundaries — what to include").
- [ ] Every trust boundary is rendered as a dashed-border subgraph using the canonical `classDef tb` + `class ... tb` pattern (`dfd-mermaid.md` § "Rendering trust boundaries as dashed subgraphs").
- [ ] Sub-trust-boundaries are nested subgraphs where they exist — controller dual-OS, account/VPC/subnet, host/VM/container, device/secure-element (`dfd-mermaid.md` § "Nested subgraphs for sub-trust boundaries").
- [ ] Every `AS#` from §1 appears in the DFD as a tagged element label, and every §1 trust boundary is drawn (DFD ↔ §1 reconciliation rule from SKILL.md § "DFD").
- [ ] Methodology framing (Purdue, AD Tier, cloud account/VPC, mobile sandbox) is named in §1 prose, not repeated on every subgraph label.
- [ ] The diagram shows all trust boundaries: every UID/account boundary, every application role, every network interface, every place different principals interact.
- [ ] Every subgraph is labeled `<owner> | <env-type> | <trust>` per `dfd-mermaid.md` § "Subgraph labeling convention" — env-type without redundant prefixes (`Purdue L2`, not `OT/ICS (Purdue L2)`); compression-rule key applied where owner/env-type repeats.
- [ ] The per-environment trust-boundary patterns from `references/environments.md` have been checked for every environment type in scope (cloud / on-prem enterprise / embedded / OT/ICS / mobile) — boundaries that apply but aren't drawn are explicitly justified.
- [ ] Every data flow is labeled with the actual protocol and authentication (e.g. "gRPC over mTLS", "HTTPS + bearer token", "Modbus/TCP", "BLE GATT") — generic labels like "data" mean threats will be missed.
- [ ] The diagram reflects the current or planned reality — not an aspirational version.
- [ ] We can see where all the data goes and who uses it (no data sinks — every written piece of data has a reader).
- [ ] We see the processes that move data from one data store to another (data can't move itself).

### Threats checklists

The hybrid layout's three strata are scaffolding, not a coverage quota — only check the strata you actually populated. Omitted strata get no checklist; they're absent because they had no content for this system, not because they were skipped.

**Contextual stratum (§2.1) — if produced**
- [ ] Each STRIDE category walked at each applicable element *and* at each data flow specifically (flows get overlooked — belt-and-suspenders).
- [ ] If a supplementary entry-point pass is included (data-centric / asset-centric / user-needs-centric / process-centric / code-centric), it covers what flow-centric STRIDE under-covers for this system.
- [ ] If PII/PHI is in scope, LINDDUN pass run.
- [ ] If ML components are present, AI/ML-specific threats considered.

**Operational stratum (§2.2) — if produced**
- [ ] Top threats mapped to ATT&CK technique IDs.
- [ ] If a STRIDE → CAPEC → CWE → mitigation chain is included, CAPEC patterns carry an explicit abstraction level and the CWE(s) the pattern exploits are named.
- [ ] Where no Detailed CAPEC pattern exists for a domain-specific protocol (DICOM, HL7, ICS), the closest Standard or Meta pattern is cited *and the row says so explicitly* (per `capec.md` § "Honest about CAPEC coverage").
- [ ] Kill-chain / CVSS references added where they aid handoff to SOC / IR / engineering.

**Strategic stratum (§2.3) — if produced**
- [ ] Sector ISAC / threat-intel context cited where relevant.
- [ ] Regulatory framing captured (FDA / IEC / HIPAA / GDPR / PCI / EU AI Act — whichever apply).
- [ ] Named-adversary context included if the sector has one.

**Cross-stratum**
- [ ] Every threat cell is formatted `**Title**: description.` — a ≤6-word noun-phrase title, then a 1–2 sentence concrete description, so a developer / systems engineer / QE reviewer can triage the row at a glance (`SKILL.md` § "Threat enumeration"; § "Failure-mode catalog" (below) → "Threat cell that isn't a title-plus-description").
- [ ] Every threat row carries `CAPEC`, `CWE`, and a full CVSS 3.1 (or 4.0) `Vector` — no missing metrics. Vector metric values come from the enums in `references/risk-rating.md` § "CVSS 3.1 base vector". The `Severity` column carries the qualitative band (`Critical / High / Medium / Low`, marked *(provisional)*) from `scripts/cvss-calc.py`, not a hand-derived decimal — design-time risk is ordinal (`references/risk-rating.md` § "Why a band at design time, not a decimal"); the decimal `score` is populated only in the TM-BOM by `--batch <tm-bom>.json --write`.
- [ ] The vector reflects the actual reach to the element — `AV` / `PR` / `AC` are not all `N / N / L` by default (see § "Failure-mode catalog" (below) → "Exposure inflation").
- [ ] Threats are *cross-referenced* across strata that are present, not duplicated.
- [ ] All threats share one ID space; the §3 prioritized list sorts on the same enums.
- [ ] No section that's present is empty or stubbed — populated, or omitted entirely.
- [ ] **The generation-pass ledger in §4 is complete** — every `Gen` row in SKILL.md § "Picking supplements" (plus STPA and the industry pack) has a *ran / skipped-because* entry, and each *ran* entry cites the §2 subsection where the pass's findings landed (§ "Failure-mode catalog" (below) → "Silent supplement skip").
- [ ] **Sampled threat rows pass the substitution test** — substituting another system's name into the description breaks the row; each row hinges on a §1-named protocol, runtime, data class, or zone owner (§ "Failure-mode catalog" (below) → "Boilerplate / quota-filler threats").
- [ ] **Empty STRIDE applicability cells carry an explicit rationale, not silent omission.** For every check-marked cell in the STRIDE applicability table that has no threat, the threat table records a no-threat row with rationale (`stride-prompts.md` § "Empty STRIDE cells require an explicit rationale"). Silent blanks are indistinguishable from "we forgot to walk this cell".
- [ ] The **"What this draft can't settle (and who can)"** closing block is present and populated — 3–5 high-leverage unknowns ranked by *how much the threat picture changes if they're wrong* (not by confidence), each naming the threats / requirements that flip and who can answer it, and *none* of them an answerable-here question that should have been asked before drafting (`SKILL.md` § "Mitigations and Q4", § "Stop and ask, or state an assumption?"; § "What this draft can't settle (and who can)" above). An empty or perfunctory block is a Q4 failure.
- [ ] The model was **reviewed, not just received** — a second person argued with it (challenged an assumption, added a threat, pushed back on a mitigation), and the review is recorded as an event ("who, when, what changed"), not a bare checkbox (§ "Reviewed, not just received" above).

### Validating-threats checklist

- [ ] We have written down or filed a bug for each threat.
- [ ] There is a proposed/planned/implemented way to address each threat.
- [ ] We have a test case per threat (or per mitigation).
- [ ] The software has passed the test.

## Penetration testing — complement, not substitute

Pen testing is sometimes pitched as the validation activity for security. It isn't, by itself, the validation activity for *threat modeling*.

**You can't pen-test your way to a secure design.** Pen testing tells you what's broken now; threat modeling tells you what should and shouldn't exist. The two complement each other: pen testers can use the threat model as a roadmap, and pen test findings can drive threat-model updates.

Two flavors of pen testing matter for Q4:

- **Black-box pen testing** — testers are given only the running software. They have to do reconnaissance to figure out the attack surface. Expensive and slow, and largely tests assumptions about how hard it is to discover the system.
- **Glass-box pen testing** — testers are given the threat model, the design, and the code. They can target the threats the model identified and report back on which ones are actually exploitable in the real implementation. Much higher value per dollar.

If the team is using pen testers as part of validation, give them the threat model. Then, **be explicit about scope**. If the test report comes back with "found nothing but XSS and SQL injection" and the team is unhappy because they wanted architecture-level findings, the failure was scope alignment, not testing.

## Validating threats addressed in third-party / acquired code

Most modern systems include code the team didn't write. Threat-modeling acquired code is harder because internal documentation, architecture diagrams, and source may be missing. Shostack's Chapter 10 sketches an inside-out approach. For each acquired component:

- Enumerate **accounts and processes** the component creates or runs as.
- Enumerate **listening ports** and inter-process communication endpoints.
- Enumerate **administrative interfaces** — including documented ones, account-recovery paths, and service personnel accounts (backdoors for "if you forget your password" are unfortunately common).
- Enumerate **technical dependencies and platform changes** — OS changes (for appliances/VMs), firewall rule changes, permission changes, auto-updater behavior, unpatched vulnerabilities at install time.

Tools that help on Linux: `ps`, `netstat`, `find -newer`. On Windows: Sysinternals' Autoruns walks the many ways to start a program at boot. The result is enough information to construct a software model and run threat enumeration against it. Components that come with their own threat model and operational security guide are worth significantly more than those that don't — flag this when it comes up in a buy/build decision.

## Document assumptions as you go (not all upfront)

A subtle but important practice. The common advice is "document all assumptions" — but this leads to teams trying to enumerate every possible assumption upfront, which is unbounded and quickly turns into pedantry ("we assume the laws of physics will continue to hold"). Better practice:

- During threat modeling, when someone says "I assume that…" — write it down right then.
- Phrase the assumption falsifiably: "the load balancer terminates TLS before traffic reaches the app server" is testable; "the network is secure" is not.
- For each assumption, ask: *could it ever not be true? what can break if it's false, incomplete, or an overgeneralization?*
- Hand the assumption list to whoever does testing — assumptions become test cases.

The output of this is a focused, useful list of assumptions tied to specific threat-modeling moments, instead of an exhaustive document nobody reads.

## When to re-validate

Q4 isn't done at ship time. Re-validate when any of:

- A new feature or major component lands.
- An architectural change affects trust boundaries, identity, or data flow.
- A security incident reveals a gap the model didn't anticipate.
- The deployment environment changes (cloud migration, new tenancy model, regulatory boundary change).
- Periodically on a calendar trigger (annually for stable systems, more often for fast-moving ones).

Record the next-review trigger in the document so the team has an answer to "when do we re-look at this?"

## Updating an existing model

When the user pastes an existing threat model rather than a system description, treat their document as input, not a blank slate. Run a Q4 model/reality conformance check first (above), then preserve and extend:

- **Preserve existing IDs.** Renumber only on a genuine collision; mark new entries clearly (`T17 [new]`, `SR-014 [new]`) so a reviewer can diff old against new.
- **Match their ID-prefix conventions.** If they use `A1` for assets and `RR-001` for requirements, keep those — the convention ties to their tracker and serves the team. Don't impose this skill's `AS#` / `SR-###` namespace on an existing document.

**Branch on the existing structure; never silently restructure.** The user's layout is usually load-bearing — it ties to a tracker, a regulator template, or a team convention. Restructuring silently destroys that linkage and creates a diff no one can review.

- **Uses the Four Question Framework but not the three-stratum §2.1 / §2.2 / §2.3 split** (most common): preserve their §2 structure; add new threats inline in their existing tables. Add `§2.x` subsections only if the user explicitly asks for the operational / strategic stratum. State once: *"Keeping your existing §2 structure; new threats appended below."*
- **Doesn't use the Four Question Framework at all** (vendor template, Microsoft TMT export, Polarion table): match their structure; add entries in the same shape. If a Q4 self-assessment is hard to find, append one in their style and say so.
- **Already uses the three-stratum hybrid**: extend it in place.

If converting to this skill's hybrid layout would genuinely be cleaner, *offer* it explicitly ("want me to keep your §1/§2/§3/§4, or convert to the hybrid layout?") — don't impose it. The user's existing structure wins by default.

---

# The Threat Modeling Manifesto — values, anti-patterns, failure-mode catalog

The Threat Modeling Manifesto (2020, threatmodelingmanifesto.org, CC-BY 4.0) defines values, principles, patterns, and anti-patterns for the practice. It's methodology-agnostic — it doesn't tell you to use STRIDE — but its values shape how this skill produces output, and its anti-patterns are the practitioner-level counterpart of the artifact-level failure-mode catalog below. Its four key questions are Shostack's Four Question Framework (`SKILL.md`).

## Values and principles (paraphrased)

The Manifesto values (items on the left over items on the right): a **culture of finding and fixing design issues** > checkbox compliance; **people and collaboration** > processes, methodologies, and tools; **a journey of understanding** > a security/privacy snapshot; **doing threat modeling** > talking about it; **continuous refinement** > a single delivery. Its principles add: analyze early and frequently, align with the org's development practices, make outcomes valuable to stakeholders — and, load-bearing for this skill, *dialogue establishes shared understanding; documents record it*. The produced artifact is a record meant to seed dialogue, not a substitute for it: this drives the Facilitation stance (`SKILL.md` § "Pick a mode"), the ask-first stopping rule, the mandatory "What this draft can't settle (and who can)" closing block, and the "reviewed, not just received" check above.

## Patterns (do these)

Definitions from the Manifesto, with the skill-output gloss in parentheses:

- **Systematic approach** — be thorough and reproducible by applying knowledge in a structured way. (STRIDE-Per-Element gives the reproducibility.)
- **Informed creativity** — leave room for craft, not just process. (Once STRIDE is exhausted, brainstorm misuse cases, abuse stories, supply-chain angles.)
- **Varied viewpoints** — diverse SMEs and cross-functional collaboration. (The Facilitation stance — `SKILL.md` § "Pick a mode" — operationalizes this: hand the draft back with the "who needs to be in the room for this" callouts named, rather than presenting a finished verdict from a single viewpoint.)
- **Useful toolkit** — tools that increase productivity and enable repeatability.
- **Theory into practice** — use field-tested techniques tailored to local context. (Prefer mitigations that map to real engineering work the team does.)
- **Multiple representations** — multiple imperfect views beat one perfect view. (DFDs — `dfd-mermaid.md` — plus, where the system warrants them, sequence / swim-lane and state diagrams — `non-dfd-models.md`: three diagram families, one cross-referenced threat table.)

## Anti-patterns (avoid these)

Definitions from the Manifesto, with the skill-output gloss:

- **Hero threat modeler** — assuming only one person with a special mindset can do this. (Use plain language; assume the development team will read this.)
- **Admiration for the problem** — analyzing endlessly without producing solutions. (Every threat gets a response: Mitigate / Eliminate / Transfer / Accept.)
- **Tendency to overfocus** — too much attention on one adversary, asset, or technique. (Cover the whole DFD before drilling down.)
- **Perfect representation** — refusing to ship until the model is "perfect"; multiple imperfect views beat one perfect view. (Ship a useful approximation; iterate.)
- **Silent risk transference / silent risk acceptance** (skill-specific extension; central anti-pattern of the MITRE Threat Modeling Playbook §2.5). Closing out a threat in a way that leaves the residual risk *with someone else* — or with no one — without naming the someone, the threat, or the rationale. Three forms in real artifacts:
  1. **Vendor → operator silent transference.** A vendor threat model resolves a threat with a sentence like *"this device must be installed on a secure network"* or *"the system assumes a hardened deployment environment"*, without naming which threats the deployer is now responsible for, what "secure" or "hardened" means concretely, or what controls the deployer must implement. The threat hasn't been mitigated; it's been handed to the HDO / customer / integrator without their knowledge or consent. From the deployer's side, this is indistinguishable from a missed threat.
  2. **Silent acceptance.** A threat is marked `Accept` (or quietly closed) with no rationale, no decision-maker, no record of what was accepted on whose behalf, and no residual-risk language. A reviewer reading the model can't distinguish "we considered this and decided to live with it" from "we forgot about this".
  3. **Assumed-secure-environment defense.** The threat model leans on "the operator's network is secure" or "the user follows the manual" as a defensive assumption without modeling the case where the assumption is wrong, and without flagging the assumption as a transferred control.

  **Fix:** every Transfer response names *who* the risk is transferred to, *what* control they are now responsible for, and *which* threats are covered (cite the `T#` IDs). Every Accept response names *what* is accepted, *why* (cost, infeasibility, lower-priority-than-a-conflicting-loss), and *who* signed off (`{rationale, decision_maker, decided_at}` per `SKILL.md` § "Mitigations and Q4"). Defensive assumptions about another party's environment go in the §1 assumptions register (`ASM#`) with explicit residual-risk language, not in the mitigation column. The principle: **a threat is closed only if the next reviewer can name the party responsible for the residual risk and the rationale**. If they can't, the closure is silent and the work isn't done.

## Failure-mode catalog — what bad output looks like

The Manifesto's anti-patterns above describe *practitioner* failure modes. What follows is the artifact-level analogue: failure modes that show up in the *output* of a threat model, regardless of what the practitioner did. Treat these as things to refuse to produce — when you notice them in your draft, fix them before shipping. None of these are theoretical; each has been observed in real threat-model deliverables.

- **Padded asset list.** Every internal table is in §1's asset list; "company reputation," "customer trust," "the business" appear as `AS#`. **Fix:** keep §1 to the things attackers actually want to compromise, plus the things whose loss would *change* the team's response. If removing an asset wouldn't change a single threat or mitigation, it's padding.
- **Single-threat-per-element.** Every DFD element gets exactly one row in the threat table — usually the most-obvious STRIDE category for that shape. **Fix:** walk every applicable STRIDE cell at every applicable element. Five threats per diagram element is the rule-of-thumb floor; fewer suggests the element wasn't analyzed (`stride-prompts.md` § "Enumeration tactics").
- **Generic mitigations.** "Apply RBAC", "use encryption", "implement input validation", "follow least privilege". These describe a control *class*, not a *control*. **Fix:** name the actual mechanism, the actual control surface, the actual party who implements it. *"Tenant scope enforced in middleware on every authenticated route, with a per-route automated test that asserts a request from tenant A cannot read tenant B's data, owned by the API team"* is a mitigation. *"Apply RBAC"* is a placeholder for one. When the control is cryptographic, name the suite (TLS 1.3 / mTLS, AES-256-GCM, Ed25519, HKDF, Argon2id) — see `stride-prompts.md` § "Choosing the right primitive".
- **Single-control rows on high-impact threats.** A `Mitigate` row on a threat that crosses a trust boundary with `C,I,A` impact has one control in the cell, as if defense were one fence to climb. **Fix:** target a layered stack of 2–6 controls per Mitigate row, ordered **Protect first** with at least one Detect path and one Respond / Recover path on high-impact threats. Prefer built-in mitigations from the in-scope technology over custom code. See `SKILL.md` § "Mitigations and Q4".
- **Threat cell that isn't a title-plus-description.** Three shapes, all the same failure: (a) the cell is just the STRIDE category; (b) an unstructured sentence with no leading title; (c) a three-plus-sentence paragraph that buries the point. **Fix:** every threat cell is `**Title**: description.` — a ≤6-word noun-phrase title, a colon, then a 1–2 sentence concrete scenario (who, against which element, by what means, to what end). See `SKILL.md` § "Threat enumeration".
- **Asymmetric coverage by trust level.** The model has 30 threats against the public-internet boundary and 0 against the operator-console boundary, even though the operator console can do everything the public-internet attacker would want to do. **Fix:** if the model implicitly trusts a class of operator, say so as an assumption (`ASM#`) and acknowledge the residual risk; don't silently omit operator-side threats.
- **Mitigation table that doesn't match the threat table.** §2 has 14 threats; §3 has 6 mitigation rows; the other 8 threats have no response listed at all. **Fix:** every threat in §2 has a row in §3, even when the row is just `Accept` with rationale. This is the most common form of "admiration for the problem".
- **Aspirational DFD.** The DFD shows the planned architecture (the WAF, the bastion host, the KMS isolation on next quarter's roadmap), not what's actually deployed. **Fix:** model the real system. If the team intends to change it, file the change as a finding (`SR-###`).
- **Trust-boundary-everywhere DFD.** Every box is its own subgraph; the diagram becomes a network diagram with extra steps. **Fix:** boundaries are where *trust* changes. Two services running under the same identity, on the same VPC, owned by the same team are not on opposite sides of a trust boundary.
- **No response for "Accept" / silent transference to the operator.** The artifact-level tells of the silent-acceptance and silent-transference anti-patterns above: an `Accept` row with no rationale or decision-maker, or a mitigation column that reads *"deploy on a secure network"*. **Fix:** see § "Anti-patterns" → "Silent risk transference / silent risk acceptance".
- **CAPEC / CWE / ATT&CK without the chain.** §2.2 lists CAPEC, CWE, and ATT&CK IDs in separate columns with no connective tissue — no derived requirement closes the CWE, no mitigation cites the CAPEC. **Fix:** if §2.2 is produced, every row's CAPEC → CWE → mitigation chain should land in a `SR-###` that closes the CWE. Otherwise the operational stratum is decorative (`capec.md` § "The chain that makes CAPEC worth citing").
- **Boilerplate / quota-filler threats.** Threat rows that read correctly with any other system's name substituted in — the tell that the technology stack in §1 was never researched. The most common source is the five-threats-per-element rule of thumb applied as a quota: rows manufactured to hit the number instead of an honest no-threat row. These are false positives dressed as coverage — they dilute the §3 sort, burn triage time, and train the team to ignore the model. **Fix:** re-enumerate against the actual protocols / runtimes / data classes / zone owners named in §1; each row should hinge on something only this system has. Where honest analysis yields fewer than five threats, record no-threat rows with rationale instead (`stride-prompts.md` § "Enumeration tactics"; § "Empty STRIDE cells require an explicit rationale").
- **Silent supplement skip.** A generation pass whose trigger plausibly fires for this system (rich business logic and no user-needs pass; PHI in scope and no LINDDUN pass; ML components and no AI/ML list; plausible physical harm and no STPA) is absent with no recorded decision. From the reader's side this is indistinguishable from "the trigger was evaluated and didn't fire" — the pass-level form of the silent-blank-cell problem. **Fix:** every `Gen` row in the SKILL.md § "Picking supplements" table (plus STPA and the industry pack) gets a one-line *ran / skipped-because* entry in §4's generation-pass ledger, so a skipped pass is a challengeable decision, not a hole.
- **Exposure inflation — `AV:N / AC:L / PR:N` on every row.** Every threat is scored as if it were anonymously internet-reachable and trivially repeatable, regardless of whether the element actually is; the §3 sort collapses. **Fix:** `AV` reflects the actual reach to the element, `PR` the role the attacker must already hold, and `AC:H` is the *exception* (`risk-rating.md` § "CVSS 3.1 base vector"). When every row's vector reads `AV:N / AC:L / PR:N`, that's a smell — re-check against the DFD's actual reachability.

If you find yourself producing any of these in a draft, fix the draft before shipping — a threat model with these failure modes is worse than no threat model, because it gives the team the false impression that their threats have been considered.

## "All models are wrong, some are useful"

The MITRE Threat Modeling Playbook closes by citing George Box's aphorism: *"All models are wrong, some are useful."* The threat model is a deliberate simplification of the system — the point is *useful* simplification: keep the abstractions that surface design decisions (trust boundaries, data flows, threats), drop the ones that don't. This is the same pragmatism `SKILL.md` invokes as shipping a useful approximation over polishing, and that the Manifesto encodes as the **Perfect representation** anti-pattern: a v1 with known gaps, an explicit `ASM#` register, and a re-review trigger is more useful than a never-shipped v∞.

## Manifesto citation

Authors: Zoe Braiterman, Adam Shostack, Jonathan Marcil, Stephen de Vries, Irene Michlin, Kim Wuyts, Robert Hurlbut, Brook S.E. Schoenfield, Fraser Scott, Matthew Coles, Chris Romeo, Alyssa Miller, Izar Tarandach, Avi Douglen, Marc French. If quoting, attribute to "Threat Modeling Manifesto" with the URL https://www.threatmodelingmanifesto.org/ (CC-BY 4.0 — paraphrasing is permitted; substantive direct quotes need attribution).
