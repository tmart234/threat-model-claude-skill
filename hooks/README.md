# Optional Claude Code companion — hooks

This directory contains an opt-in PostToolUse hook that validates threat-model artifacts at write time. It is **not part of the skill itself** — `SKILL.md` does not depend on it — so deleting this directory leaves the skill fully functional on Claude.ai, the API, or any other harness.

## What it does

`validate-threat-artifact.py` runs after every `Write` or `Edit` tool call and inspects the touched file. It short-circuits cheaply on files that aren't threat-model artifacts; the cost on unrelated edits is one `stat` plus a single regex scan of the head.

When the file *is* a threat-model artifact, it runs three classes of check and reports failures to stderr (which Claude Code surfaces as PostToolUse feedback):

| File | Check | What it catches |
|---|---|---|
| `*.md` containing STRIDE / "threat model" / DFD / "Q1 ·" / "trust boundary" / "TM-BOM" | CAPEC-ID plausibility | `CAPEC-9999` and other IDs above the published ceiling (~700) — the most common form of catalog hallucination. |
| `*.md` (same) | CVE-ID year sanity | `CVE-1850-12345` and other implausible years. |
| `*.md` (same) | CVSS-vector ↔ nearby-score consistency | A row that says `CVSS:3.1/AV:N/.../A:H` scores 9.8 but the cell next to it reads 5.0. Computes the score with `scripts/cvss-calc.py` and flags the mismatch with the corrective command. |
| `*.json` matching the OWASP TML schema or the registry schema (by `$schema` or shape) | `check-jsonschema` validation | Invalid TM-BOM / risk-registry JSON that wouldn't survive a pipeline import. |

The hook never blocks (always exits 0); it only surfaces warnings. The intent is to give Claude immediate corrective feedback in the same turn — "this CVSS score doesn't match the vector" — rather than wait for the user to run a validator manually.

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

Drop a deliberately-broken threat model into a temp file and pipe a fake hook payload through the script directly:

```sh
cat > /tmp/test-tm.md <<'EOF'
# Threat model — test
STRIDE-Per-Element on the DFD.
T1 | Auth | CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H | score 5.0
T2 | DB   | CAPEC-9999  | (hallucinated)
T3 | API  | CVE-1850-12345 | (implausible year)
EOF

echo '{"tool_input": {"file_path": "/tmp/test-tm.md"}}' \
  | python3 ~/.claude/skills/threat-modeler/hooks/validate-threat-artifact.py
```

You should see three warnings on stderr: out-of-range CAPEC, implausible CVE year, and (if `cvss` is installed) a CVSS score mismatch.

## Why this isn't bundled into `SKILL.md`

`SKILL.md` tells Claude to verify CAPEC / CWE / CVE IDs against the live catalog and to run `scripts/cvss-calc.py` for scoring. Those instructions are model-level — Claude has to remember and act on them in the moment. A PostToolUse hook is harness-level — it runs deterministically every time, can't be forgotten, and can't be talked around. The two are complementary, not redundant.

Keeping the hook out of `SKILL.md` preserves the skill's portability: users on Claude.ai or the API still get the model-level discipline from `SKILL.md`, and Claude Code users additionally get the deterministic write-time check.
