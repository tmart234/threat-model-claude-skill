# Optional Claude Code companion — agents

This directory contains opt-in subagents that complement the portable `threat-modeler` skill on the Claude Code harness. They are **not part of the skill itself** — `SKILL.md` does not depend on them — so deleting this directory leaves the skill fully functional on Claude.ai, the API, or any other harness.

Currently shipped:

- **`threat-model-critic.md`** — an independent pre-ship reviewer that scans a draft from a **quality lens** (`references/validation.md` — failure-mode catalog + Q4 checks), a **systems lens** (DFD trust-boundary nesting vs env-type, flow labels vs the protocol+operation convention in `references/dfd-mermaid.md`, and a generic-threat / boilerplate detector that flags drafts where the technology stack wasn't actually researched), and — when the draft ships a model-evidence graph — a **provenance lens** (`references/model-graph.md`: report/graph drift, threats with no evidence or no target, broken response→test chains, contradictions, and inference recorded as though it were a source). Returns a punch list grouped Blocking / Should-fix / Nits. Read-only by construction (no Edit / Write / Bash) so it cannot quietly rewrite the draft. The point is to get a second pair of eyes that *didn't* write the draft — author-reviews-author is the weakest possible review.

## Install

Claude Code loads agents from `~/.claude/agents/` (user-scoped) or `.claude/agents/` (project-scoped).

```sh
# user-scoped
cp agents/threat-model-critic.md ~/.claude/agents/

# project-scoped
mkdir -p .claude/agents && cp agents/threat-model-critic.md .claude/agents/
```

## Use

After producing a draft threat model, ask the main session to delegate the review pass:

> "Use the threat-model-critic agent to review the draft at `<path>`."

Claude Code will invoke the agent via the Task tool. The agent reads the draft, the review catalogs, and the model-evidence graph if the draft names one, then returns a single markdown punch list. The main session can then act on the findings (edit the draft, push back on individual findings, or accept them and re-emit).

You can also invoke the critic on a finished threat model the team has been carrying for a while — it works on any markdown that follows the Four Question Framework, not just drafts this skill produced.

## Why this isn't in `SKILL.md`

`SKILL.md` already tells Claude to scan its own draft against the manifesto failure-mode catalog before shipping. The problem with that instruction is well-known: review-by-author is biased. The model that wrote a padded asset list is the least likely model to flag it. A separate agent invocation with cleared context, restricted to read-only tools, gets a more honest critique.

Keeping the critic out of `SKILL.md` preserves the skill's portability — users on Claude.ai or the API still get the self-review pass from `SKILL.md`, and Claude Code users additionally get the independent critic.
