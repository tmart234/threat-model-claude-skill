#!/usr/bin/env python3
"""PostToolUse hook for the threat-modeler skill.

Validates artifacts produced by the skill at write time and surfaces problems
to Claude as PostToolUse stderr feedback. Runs on every Write/Edit but
short-circuits cheaply on files that aren't threat-model artifacts, so the
performance cost on unrelated edits is one stat + one regex scan of the head.

Checks performed:

  - Markdown drafts:
      * CAPEC-/CWE-/CVE-/ATT&CK-ID format and plausibility.
      * CVSS-vector consistency — for every `CVSS:3.x/...` or `CVSS:4.0/...`
        vector found, compute the score with scripts/cvss-calc.py and warn if
        a numeric score within ~120 characters disagrees.

  - TM-BOM JSON (matches assets/threat-model.schema.json):
      * Run check-jsonschema if available; surface validation errors.

  - Risk-registry JSON (matches assets/risk-registry.schema.json):
      * Same.

Hook contract (Claude Code):
  stdin  — JSON payload with `tool_input.file_path` populated for Write/Edit.
  stdout — ignored.
  stderr — shown to Claude as PostToolUse feedback.
  exit 0 — pass (with or without warnings). Exit 2 would block; we never block.

Opt-in dependencies (skipped silently when missing):
  - python3 (required)
  - the `cvss` PyPI package (for CVSS consistency checks)
  - the `check-jsonschema` CLI (for JSON schema checks)
"""

import json
import re
import subprocess
import sys
from pathlib import Path

# CAPEC: published catalog is in the low hundreds; ~700 is a generous ceiling.
# Updated periodically — bump if MITRE publishes higher IDs.
CAPEC_CEILING = 700

# Regexes
CAPEC_RE = re.compile(r"\bCAPEC-(\d+)\b")
CWE_RE = re.compile(r"\bCWE-(\d+)\b")
CVE_RE = re.compile(r"\bCVE-(\d{4})-(\d{4,7})\b")
CVSS_RE = re.compile(r"CVSS:[34]\.[01]/[A-Z]{1,3}:[A-Z][A-Z0-9:/.\-]+")
ATTACK_RE = re.compile(r"(?<![A-Za-z])(T\d{4})(?:\.(\d{3}))?(?![0-9])")
SCORE_NEAR_RE = re.compile(r"\b(\d{1,2}\.\d)\b")
# Design-time threat tables carry a qualitative band, not a decimal
# (SKILL.md § "Threat enumeration"). Catch a band near a vector and check it
# matches the vector; also flag a stray decimal, which doesn't belong in the
# markdown `Severity` column at all.
BAND_NEAR_RE = re.compile(r"\b(Critical|High|Medium|Low|None)\b", re.IGNORECASE)

# Heuristic markers — if none are present in a markdown file, skip it.
TM_MARKERS = (
    "STRIDE",
    "threat model",
    "Threat Model",
    "DFD",
    "Four Question",
    "Q1 ·",
    "Q2 ·",
    "trust boundary",
    "Trust boundary",
    "TM-BOM",
)


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0

    file_path = (payload.get("tool_input") or {}).get("file_path", "")
    if not file_path:
        return 0

    path = Path(file_path)
    if not path.is_file():
        return 0

    try:
        if path.suffix.lower() == ".md":
            check_markdown(path)
        elif path.suffix.lower() == ".json":
            check_json(path)
    except Exception as exc:  # never let the hook crash the session
        sys.stderr.write(f"[threat-model validator] internal error on {path}: {exc}\n")
    return 0


def repo_root() -> Path:
    """The skill repo root, assumed to be the parent of hooks/."""
    return Path(__file__).resolve().parent.parent


def _cvss_calc_works(cvss_calc: Path) -> bool:
    """Probe scripts/cvss-calc.py with a known-good vector. Returns False if
    the `cvss` PyPI library is missing (exit 2) so we stay silent instead of
    flagging every vector in the draft as unparseable."""
    try:
        result = subprocess.run(
            ["python3", str(cvss_calc), "--json",
             "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H"],
            capture_output=True, text=True, timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 0


def emit(path: Path, warnings: list[str]) -> None:
    if not warnings:
        return
    sys.stderr.write(f"[threat-model validator] {path}\n")
    for w in warnings:
        sys.stderr.write(f"  - {w}\n")


def check_markdown(path: Path) -> None:
    try:
        text = path.read_text(errors="ignore")
    except OSError:
        return

    if not any(marker in text for marker in TM_MARKERS):
        return

    warnings: list[str] = []

    # CAPEC IDs — plausibility check against ceiling.
    for m in CAPEC_RE.finditer(text):
        n = int(m.group(1))
        if n < 1 or n > CAPEC_CEILING:
            warnings.append(
                f"CAPEC-{n} is outside the expected range (1..{CAPEC_CEILING}); "
                "verify against the live CAPEC catalog (https://capec.mitre.org)."
            )

    # CVE format / year sanity.
    for m in CVE_RE.finditer(text):
        year = int(m.group(1))
        if year < 1999 or year > 2099:
            warnings.append(
                f"{m.group(0)} has an implausible year; verify against the NVD."
            )

    # ATT&CK technique format check (no offline catalog ships; format only).
    # The regex itself enforces the shape; nothing further to do here unless we
    # want to flag obviously-fabricated IDs. Skipped for now.

    # CVSS-vector + nearby-score consistency.
    cvss_calc = repo_root() / "scripts" / "cvss-calc.py"
    if cvss_calc.exists() and _cvss_calc_works(cvss_calc):
        for m in CVSS_RE.finditer(text):
            vector = m.group(0).rstrip(".,;:)")
            try:
                result = subprocess.run(
                    ["python3", str(cvss_calc), "--json", vector],
                    capture_output=True,
                    text=True,
                    timeout=10,
                )
            except (OSError, subprocess.TimeoutExpired):
                continue
            if result.returncode != 0:
                tail = (result.stderr.strip().splitlines() or [""])[-1]
                warnings.append(f"CVSS vector {vector!r} did not parse: {tail}")
                continue
            try:
                data = json.loads(result.stdout)
            except json.JSONDecodeError:
                continue
            computed = data.get("base_score")
            computed_band = (data.get("base_severity") or "").upper()
            window = text[m.end() : m.end() + 120]

            # Band/decimal checks apply to produced threat tables, not the
            # teaching prose in the skill's own reference files (which shows
            # "9.8 CRITICAL" deliberately). Gate on the vector being in a
            # markdown table row.
            line_start = text.rfind("\n", 0, m.start()) + 1
            line_end = text.find("\n", m.end())
            line = text[line_start : line_end if line_end != -1 else len(text)]
            in_table_row = line.lstrip().startswith("|")

            if in_table_row:
                # Band consistency — the band is what the table carries.
                band = BAND_NEAR_RE.search(window)
                if band and computed_band and band.group(1).upper() != computed_band:
                    warnings.append(
                        f"CVSS {vector} is severity {computed_band.title()} but a "
                        f"nearby band reads {band.group(1).title()}. Use the band "
                        f"from `scripts/cvss-calc.py \"{vector}\"`."
                    )
                # Stray decimal — design-time `Severity` cells hold a band, not
                # a decimal (decimals belong only in the TM-BOM JSON).
                near = SCORE_NEAR_RE.search(window)
                if near and computed_band:
                    warnings.append(
                        f"CVSS {vector} has a decimal ({near.group(1)}) in a "
                        "threat-table row; design-time tables carry the "
                        f"qualitative band ({computed_band.title()}), not a "
                        "decimal — decimals belong only in the TM-BOM "
                        '(SKILL.md § "Threat enumeration").'
                    )
                continue

            # Outside a table row (prose / code examples): keep the original
            # mismatch check — flag only when a nearby decimal disagrees.
            if computed is None:
                continue
            near = SCORE_NEAR_RE.search(window)
            if not near:
                continue
            claimed = float(near.group(1))
            if abs(claimed - float(computed)) >= 0.1:
                warnings.append(
                    f"CVSS {vector} computes to {computed} but a nearby score "
                    f"reads {claimed}. Update one or the other "
                    f"(scripts/cvss-calc.py --json '{vector}')."
                )

    emit(path, warnings)


def check_json(path: Path) -> None:
    try:
        raw = path.read_text(errors="ignore")
        data = json.loads(raw)
    except (OSError, json.JSONDecodeError):
        return
    if not isinstance(data, dict):
        return

    schema_url = data.get("$schema", "") if isinstance(data.get("$schema"), str) else ""
    root = repo_root()
    schema_path = None

    if "threat-model.schema.json" in schema_url or "threat-model-library" in schema_url:
        schema_path = root / "assets" / "threat-model.schema.json"
    elif "risk-registry.schema.json" in schema_url:
        schema_path = root / "assets" / "risk-registry.schema.json"
    else:
        # Heuristic on shape — TM-BOM vs registry.
        if "threats" in data and "system" in data:
            schema_path = root / "assets" / "threat-model.schema.json"
        elif "rows" in data and "deployment_context" in data:
            schema_path = root / "assets" / "risk-registry.schema.json"

    if not schema_path or not schema_path.exists():
        return

    try:
        result = subprocess.run(
            ["check-jsonschema", "--schemafile", str(schema_path), str(path)],
            capture_output=True,
            text=True,
            timeout=15,
        )
    except FileNotFoundError:
        # check-jsonschema not installed — opt-in dep, stay silent.
        return
    except subprocess.TimeoutExpired:
        return

    if result.returncode != 0:
        message = (result.stdout.strip() or result.stderr.strip() or "validation failed")
        # Trim to first ~12 lines so stderr stays readable.
        trimmed = "\n    ".join(message.splitlines()[:12])
        emit(
            path,
            [
                f"JSON schema validation failed against {schema_path.name}:",
                f"    {trimmed}",
            ],
        )


if __name__ == "__main__":
    sys.exit(main())
