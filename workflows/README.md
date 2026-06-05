# Optional Claude Code companion — dynamic workflows

This directory contains an opt-in [dynamic workflow](https://code.claude.com/docs/en/claude-code-on-the-web) that complements the portable `threat-modeler` skill on the Claude Code harness. Like `agents/`, it is **not part of the skill itself** — `SKILL.md` does not depend on it — so deleting this directory leaves the skill fully functional on Claude.ai, the API, or any other harness.

Currently shipped:

- **`threat-enum-and-verify.workflow.js`** — the **escalation-tier** version of threat enumeration plus pre-ship review. It fans STRIDE-Per-Element out across the DFD (one clean context per element), synthesizes the results into a single ID space with a matching §3 table, then runs an adversarial verification panel — one verifier per failure mode in the manifesto catalog — before a skeptic culls false positives. It defeats the three single-context failure modes `SKILL.md` already names in prose: agentic laziness, self-preferential bias, and goal drift.

## Which companion do I run?

The skill ships two Claude Code companions that overlap on purpose — pick by stakes, don't run both:

| System | Enumeration | Pre-ship review |
|---|---|---|
| **MVP tier** (internal tool, no regulator / sector adversary / SOC handoff) | inline, in the main session | `agents/threat-model-critic` — one independent pass |
| **Escalation tier** (regulated / safety-critical / multi-tenant / sector-targeted) | this workflow's Phase 1 fan-out | this workflow's Phase 3 panel — one verifier per failure mode |

The workflow is the *superset*: Phase 3 is a parallelized decomposition of the single-pass `threat-model-critic` procedure — the panel runs the critic's catalog scan as one verifier per failure mode, and a separate systems verifier runs its remaining Q4 / systems-faithfulness / ID-chain lenses (no check runs twice). So on the escalation tier you run the workflow **instead of**, not in addition to, the standalone critic. On the MVP tier the workflow gates itself out (`tier !== 'escalation'` returns `skip`) — running it there is the "five reviewers on a CRUD page" anti-pattern.

## It is a template, not a script

Treat the file as a template Claude adapts per run, not code to execute verbatim. Two things in particular must be matched to the live harness:

- **`spawnAgent`** is written against the dynamic-workflow spawn primitive. Match its real signature (and the `'sonnet'` / `'opus'` / `'haiku'` model aliases) in the running Claude Code before executing.
- **Inputs** (`elements`, `systemDescription`, `tier`, `skillRoot`) come from the **locked §1** the main session produced interactively. The workflow does not scope the system — it enumerates against a scope that already exists.

## Use

After the main session has locked §1 (DFD + trust boundaries + tech stack + `ASM#` register) for an escalation-tier system:

> "Use the threat-enum-and-verify workflow to enumerate and review this model."

Claude Code builds the harness, fans enumeration out per element, and returns a draft plus a Blocking / Should-fix / Nit punch list. The main session acts on the punch list exactly as it would the critic's — edit, push back, or accept and re-emit.

## Why this isn't in `SKILL.md`

Same reason as `agents/`: keeping it out preserves the skill's portability. Dynamic workflows only run on Claude Code, so embedding the harness in `SKILL.md` would couple the portable skill to one platform. `SKILL.md` carries a single pointer to this file (in "Refuse to ship hollow output"); everything platform-specific lives here.
