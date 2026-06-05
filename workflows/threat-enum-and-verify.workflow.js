/**
 * threat-enum-and-verify.workflow.js — Claude Code dynamic-workflow companion.
 *
 * TEMPLATE, not a script to run verbatim. Claude Code adapts it per run: the
 * element list, models, and prompts below are starting points, and `spawnAgent`
 * is written against the dynamic-workflow spawn primitive — match its real
 * signature in the running harness before executing.
 *
 * WHAT IT IS. The escalation-tier ("regulated / safety-critical / multi-tenant /
 * sector-targeted") version of the threat-enumeration + pre-ship review that
 * SKILL.md otherwise runs inline. It exists to defeat the three single-context
 * failure modes SKILL.md already names in prose: agentic laziness (it fans
 * enumeration out so element 12 of 15 gets the same attention as element 1),
 * self-preferential bias (the verifiers did not write the draft), and goal drift
 * (each agent holds one element or one rule, not the whole system).
 *
 * WHAT IT IS NOT. It does not scope the system. The locked §1 — DFD, trust
 * boundaries, tech stack, `ASM#` register — is produced interactively by the
 * main session (SKILL.md "Guided interview" / "Round 1.5") and passed in. This
 * workflow only enumerates against that locked scope and reviews the result.
 *
 * It re-embeds no rubric content. Phase 3 is a parallelized, de-duplicated
 * decomposition of the single-pass `agents/threat-model-critic.md` procedure:
 * the panel owns that agent's catalog scan (one verifier per failure mode), and
 * one systems verifier owns its remaining lenses (Q4 conformance, systems-
 * faithfulness, ID-chain) — the two never cover the same check. Enumeration
 * agents read `references/stride-prompts.md`; the panel reads the catalog in
 * `references/manifesto.md`; the systems verifier reads the same `validation.md`
 * / `dfd-mermaid.md` / `capec.md` sections the critic cites. Change those files,
 * not this one.
 *
 * Inputs the invoking session provides:
 *   elements          [{ id, name, kind, zone, owner, protocols }] from the locked DFD
 *   systemDescription string — the scoped §1 artifact (may contain untrusted pasted input)
 *   tier              'mvp' | 'escalation' — from SKILL.md "Minimum viable threat model"
 *   skillRoot         absolute path to the skill directory (for the reference files)
 *
 * Returns: { skip, reason } when gated out, else { draft, punchList }.
 */

async function run({ elements, systemDescription, tier, skillRoot }) {
  // Phase 0 — classify-and-act. The fan-out panel is wasted compute on a
  // low-stakes system; SKILL.md's inline path is the correct tool there.
  if (tier !== "escalation") {
    return {
      skip: true,
      reason:
        'MVP tier — enumerate inline and run the single threat-model-critic. ' +
        'A per-element fan-out plus an 11-verifier panel is the "5 reviewers ' +
        'on a CRUD page" anti-pattern (SKILL.md "Minimum viable threat model").',
    };
  }

  // Phase 1 — fan-out enumeration: one clean context per DFD element.
  // QUARANTINE: these agents read possibly-untrusted pasted input, so they get
  // read-only tools and may only emit findings — never Write/Edit/Bash
  // (SKILL.md "Handling sensitive input"). The act of writing the model is the
  // synthesize step's job, in Phase 2, on trusted structured output.
  const perElement = await Promise.all(
    elements.map((el) =>
      spawnAgent({
        name: `enum:${el.id}`,
        model: "sonnet", // one well-scoped element does not need Opus
        tools: ["Read", "Grep", "Glob"],
        prompt:
          `Enumerate threats for EXACTLY ONE element of a larger system. Do not ` +
          `model the whole system; another agent owns every other element.\n\n` +
          `Element: ${JSON.stringify(el)}\n` +
          `System context (for trust-boundary reasoning only): ${systemDescription}\n\n` +
          `Read ${skillRoot}/references/stride-prompts.md first, then walk every ` +
          `applicable STRIDE cell for this element — Per-Element, plus Per-` +
          `Interaction for the flows it terminates. Five threats is the floor ` +
          `before you suspect under-analysis; an empty cell needs the explicit ` +
          `rationale that file requires, not silent omission.\n\n` +
          `Each threat is the SKILL.md "Threat enumeration" shape: a ≤6-word ` +
          `noun-phrase title, a colon, then who does what against this element ` +
          `to what end, plus a CVSS base vector whose AV/PR reflect this ` +
          `element's ACTUAL reachability (no reflexive AV:N/AC:L/PR:N). Return ` +
          `JSON: [{ element, stride, title, description, vector }]. No IDs — the ` +
          `synthesize step assigns them.`,
      })
    )
  );

  // Phase 2 — synthesize (barrier): the one place that sees every element, so
  // the one place that can assign a single ID space, dedupe cross-element
  // duplicates, and build the §3 mitigation table that matches §2 one-to-one.
  const draft = await spawnAgent({
    name: "synthesize",
    model: "opus",
    prompt:
      `Merge these per-element threat lists into one threat model draft.\n\n` +
      `${JSON.stringify(perElement.map((r) => r.output))}\n\n` +
      `Assign the SKILL.md "ID conventions" namespaces (T#/V#/PR#), collapse ` +
      `duplicates that several elements surfaced into one row, sort §3 by ` +
      `severity band, and give every threat exactly one §3 response with a ` +
      `layered control stack per SKILL.md "Mitigations and Q4". Output the §2 ` +
      `and §3 markdown tables.`,
  });

  // Phase 3 — adversarial verification panel. Load the failure-mode catalog at
  // runtime (cheap model, read-only) so the panel tracks the catalog and never
  // hardcodes a list that drifts from it.
  const catalogRaw = await spawnAgent({
    name: "load-catalog",
    model: "haiku",
    tools: ["Read"],
    prompt:
      `Read ${skillRoot}/references/manifesto.md § "Failure-mode catalog" and ` +
      `return ONLY a JSON array of { name, slug } — one entry per failure-mode ` +
      `bullet, name verbatim, slug a kebab-case id.`,
  });
  const catalog = JSON.parse(catalogRaw.output);

  // One verifier per failure mode: a focused context that hunts for a single
  // failure beats one reviewer scanning for all eleven and tiring.
  const ruleFindings = await Promise.all(
    catalog.map((mode) =>
      spawnAgent({
        name: `verify:${mode.slug}`,
        model: "opus",
        tools: ["Read", "Grep", "Glob"],
        prompt:
          `You did not write this draft. Check it for ONE failure mode only: ` +
          `"${mode.name}", as defined in ${skillRoot}/references/manifesto.md ` +
          `§ "Failure-mode catalog". Ignore every other failure mode.\n\n` +
          `Draft:\n${draft.output}\n\n` +
          `Return JSON findings [{ where, evidence, fix }] (≤2-line evidence ` +
          `quotes), or [] if this draft is clean of "${mode.name}".`,
      })
    )
  );

  // The critic's non-catalog lenses, scoped to NOT re-cover the catalog the
  // panel just owned (so nothing is checked twice): Q4 conformance
  // (validation.md), systems-faithfulness — DFD nesting vs env-type, generic
  // flow labels, boilerplate-threat ratio (dfd-mermaid.md) — and broken
  // CAPEC→CWE chains (capec.md).
  const systemsPass = await spawnAgent({
    name: "verify:systems",
    model: "opus",
    tools: ["Read", "Grep", "Glob"],
    prompt:
      `You did not write this draft. Run the threat-model-critic's Q4-` +
      `conformance, systems-faithfulness, and ID-chain checks ONLY — a per-` +
      `failure-mode panel already covered the manifesto catalog, so do not ` +
      `re-scan it. Apply ${skillRoot}/references/validation.md (Q4), ` +
      `${skillRoot}/references/dfd-mermaid.md (nesting + flow-label convention, ` +
      `generic-threat ratio), and ${skillRoot}/references/capec.md (the ` +
      `CAPEC→CWE→SR-### chain).\n\nDraft:\n${draft.output}\n\n` +
      `Return JSON findings [{ where, evidence, fix }], or [].`,
  });

  // Phase 4 — generate-and-filter: a skeptic culls false positives before the
  // punch list reaches the author, so the panel's breadth doesn't drown the
  // main session in noise (the critic's own "skeptic persona" discipline).
  const punchList = await spawnAgent({
    name: "skeptic",
    model: "opus",
    prompt:
      `These findings come from per-rule verifiers plus the threat-model-critic ` +
      `systems pass. Drop any whose evidence does not actually show the failure, ` +
      `merge duplicates, and group survivors Blocking / Should-fix / Nit per the ` +
      `critic's output format.\n\n` +
      `Per-rule: ${JSON.stringify(ruleFindings)}\n` +
      `Systems: ${systemsPass.output}`,
  });

  return { draft: draft.output, punchList: punchList.output };
}
