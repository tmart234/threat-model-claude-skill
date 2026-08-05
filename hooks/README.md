# Optional Claude Code companion — hooks

This directory contains an opt-in PostToolUse hook that validates threat-model artifacts at write time. It is **not part of the skill itself** — `SKILL.md` does not depend on it — so deleting this directory leaves the skill fully functional on Claude.ai, the API, or any other harness.

## What it does

`validate-threat-artifact.py` runs after every `Write` or `Edit` tool call and inspects the touched file. It short-circuits cheaply on files that aren't threat-model artifacts; the cost on unrelated edits is one `stat` plus a single regex scan of the head.

When the file *is* a threat-model artifact, it runs four classes of check and reports failures to stderr (which Claude Code surfaces as PostToolUse feedback):

| File | Check | What it catches |
|---|---|---|
| `*.md` containing STRIDE / "threat model" / DFD / "Q1 ·" / "trust boundary" / "TM-BOM" | CAPEC / CWE **membership + title** against the offline catalog index | A cited ID that doesn't exist in the MITRE catalog (`CAPEC-9999`, mistyped CWE), **and** — the big one — a real ID with the *wrong meaning*: `CAPEC-60 (SQL Injection)` when CAPEC-60 is actually "Reusing Session IDs". Offline, deterministic, no network (once the index is built). |
| `*.md` (same) | CVE-ID year sanity | `CVE-1850-12345` and other implausible years. |
| `*.md` (same) | CVSS-vector ↔ nearby-score consistency | A row that says `CVSS:3.1/AV:N/.../A:H` scores 9.8 but the cell next to it reads 5.0. Computes the score with `scripts/cvss-calc.py` and flags the mismatch with the corrective command. |
| `*.json` matching the OWASP TML schema or the registry schema (by `$schema` or shape) | `check-jsonschema` validation | Invalid TM-BOM / risk-registry JSON that wouldn't survive a pipeline import. |
| `*.json` matching the model-evidence graph schema (by `$schema` or shape) | JSON Schema **plus** `scripts/model-graph.py validate` | Dangling endpoints, missing provenance, duplicate IDs, relation/type mismatches, temporal inconsistencies — and the evidence-honesty errors a schema can't express: an observation resting on the assistant's own inference, or a `verified` status with no test behind it. The semantic pass is stdlib-only, so it runs even when `check-jsonschema` isn't installed. |

The hook never blocks (always exits 0); it only surfaces warnings. The intent is to give Claude immediate corrective feedback in the same turn — "this CVSS score doesn't match the vector", "this CAPEC ID names a different pattern" — rather than wait for the user to run a validator manually.

### The offline catalog index (Tier 1)

The CAPEC / CWE check is backed by `assets/security-catalog-index.json` — a compact `id → canonical-title` map (~120 KB) built from the official MITRE CAPEC and CWE XML catalogs by `scripts/build-catalog-index.py`. It includes attack patterns / weaknesses **and** the grouping Categories and Views (CAPEC-1000, CAPEC-513, CWE-1000) so legitimate references to those aren't false-flagged. Abstraction-level annotations the skill writes in parentheses — `CAPEC-150 (Standard)`, `CWE-89 (Base)` — are recognised and skipped by the title check.

This is the **Tier-1** half of catalog verification: offline, deterministic, zero network, and it kills the most common failure (a plausible-looking ID that means something else).

**The index is a generated cache, not shipped in the repo.** It's **lazy-built on first use**: `scripts/verify-refs.py` builds it automatically when missing (one-time network), or build it directly with `scripts/build-catalog-index.py --if-missing`. The hook itself never downloads — it must stay fast and deterministic — so when the index hasn't been built yet, the hook degrades gracefully to the older CAPEC plausibility *ceiling* check (and skips CWE), and its warning points you at the one-time build command. Once built, the cache persists locally and every subsequent check is fully offline.

```sh
scripts/build-catalog-index.py --if-missing   # lazy-build: builds only if not already present
scripts/build-catalog-index.py                 # force a rebuild from the latest CAPEC + CWE
scripts/build-catalog-index.py --capec-xml capec_latest.xml --cwe-xml cwec_v4.20.xml  # from local XML
```

The index records the catalog version and release date it was built from under `meta`; the hook cites that version in its warnings so you can tell which snapshot it checked against. Rebuild (without `--if-missing`) when MITRE publishes a new catalog version.

### Tier 2 — live verification on demand (`scripts/verify-refs.py`)

The hook is intentionally offline and per-write. For an explicit pre-ship pass over a finished artifact — including **live** confirmation against the official sources — use `scripts/verify-refs.py`:

```sh
scripts/verify-refs.py THREAT_MODEL.md            # Tier 1 only (offline; lazy-builds the index on first run)
scripts/verify-refs.py THREAT_MODEL.md --online   # + Tier 2: confirm CAPEC/CWE/CVE/ATT&CK live
cat THREAT_MODEL.md | scripts/verify-refs.py -     # read from stdin
```

Tier 2 confirms CAPEC / CWE against their live MITRE definition pages (flagging deprecated entries), CVE against the NVD REST API, and ATT&CK technique / sub-technique IDs against `attack.mitre.org`. D3FEND has no clean by-ID endpoint, so it is reported as needs-manual-check rather than guessed. The script exits non-zero when any reference fails, so it slots into CI or a pre-ship hook. Stdlib only — no third-party dependencies.

## Install

Claude Code reads hooks from `~/.claude/settings.json` (user) or `.claude/settings.json` (project).

1. Make sure the skill is installed at `~/.claude/skills/threat-modeler/` (so the hook can find `scripts/cvss-calc.py` and `assets/*.schema.json` via its own location).
2. Merge `hooks/settings.snippet.json` into your `~/.claude/settings.json`. The snippet:

   ```json
   {
     "hooks": {
       "PostToolUse": [
         {
           "matcher": "Write|Edit",
           "hooks": [
             {
               "type": "command",
               "command": "python3 ~/.claude/skills/threat-modeler/hooks/validate-threat-artifact.py"
             }
           ]
         }
       ]
     }
   }
   ```

   If you already have a `hooks` block, merge — don't overwrite — and add the matcher inside the existing `PostToolUse` array.

3. (Optional) Install the validation dependencies. The hook degrades silently when these are missing:

   ```sh
   pip install -r scripts/requirements.txt   # for CVSS consistency checks
   pip install check-jsonschema              # for JSON schema validation
   ```

## Testing it

Run the graph analyzer's dependency-free regression suite first:

```sh
python3 scripts/model-graph.py self-test
```

Drop a deliberately-broken threat model into a temp file and pipe a fake hook payload through the script directly:

```sh
cat > /tmp/test-tm.md <<'EOF'
# Threat model — test
STRIDE-Per-Element on the DFD.
T1 | Auth | CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H | score 5.0
T2 | Session | CAPEC-60 (SQL Injection)  | (real ID, wrong meaning)
T3 | DB   | CAPEC-9999  | (hallucinated ID)
T4 | API  | CVE-1850-12345 | (implausible year)
EOF

echo '{"tool_input": {"file_path": "/tmp/test-tm.md"}}' \
  | python3 ~/.claude/skills/threat-modeler/hooks/validate-threat-artifact.py
```

You should see warnings on stderr: a CAPEC title mismatch (CAPEC-60 is "Reusing Session IDs", not SQL Injection), a CAPEC not found in the catalog (`CAPEC-9999`), an implausible CVE year, and (if `cvss` is installed) a CVSS score mismatch. (If the catalog index hasn't been built yet, the CAPEC/CWE membership+title checks degrade to the plausibility ceiling and the hook tells you to run `scripts/build-catalog-index.py --if-missing` — build it once to see the full title-mismatch warning.)

## Why this isn't bundled into `SKILL.md`

`SKILL.md` tells Claude to verify CAPEC / CWE / CVE IDs against the live catalog and to run `scripts/cvss-calc.py` for scoring. Those instructions are model-level — Claude has to remember and act on them in the moment. A PostToolUse hook is harness-level — it runs deterministically every time, can't be forgotten, and can't be talked around. The two are complementary, not redundant.

Keeping the hook out of `SKILL.md` preserves the skill's portability: users on Claude.ai or the API still get the model-level discipline from `SKILL.md`, and Claude Code users additionally get the deterministic write-time check.
