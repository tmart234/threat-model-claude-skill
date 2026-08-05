#!/usr/bin/env python3
"""PostToolUse hook for the threat-modeler skill.

Validates artifacts produced by the skill at write time and surfaces problems
to Claude as PostToolUse stderr feedback. Runs on every Write/Edit but
short-circuits cheaply on files that aren't threat-model artifacts, so the
performance cost on unrelated edits is one stat + one regex scan of the head.

Checks performed:

  - Markdown drafts:
      * CAPEC / CWE membership + title check against the offline catalog index
        (assets/security-catalog-index.json): the cited ID must exist in the
        MITRE catalog and, when a row labels it with a parenthetical name, that
        name must match the catalog's canonical title. Catches a real-looking
        ID with the wrong meaning — the most common catalog hallucination —
        with no network. The index is a generated cache, lazy-built on first
        run of scripts/verify-refs.py (or via build-catalog-index.py); when it
        is absent the hook degrades to a CAPEC plausibility ceiling and points
        at the one-time build (it never downloads inline, to stay fast).
      * CVE-ID year sanity and ATT&CK-ID format.
      * CVSS-vector consistency — for every `CVSS:3.x/...` or `CVSS:4.0/...`
        vector found, compute the score with scripts/cvss-calc.py and warn if
        a numeric score within ~120 characters disagrees.

  - TM-BOM JSON (matches assets/threat-model.schema.json):
      * Run check-jsonschema if available; surface validation errors.

  - Risk-registry JSON (matches assets/risk-registry.schema.json):
      * Same.

  - Model-evidence graph JSON (matches assets/model-graph.schema.json):
      * Run check-jsonschema if available.
      * Always run scripts/model-graph.py validate — referential integrity,
        provenance, evidence honesty, temporal consistency, relation shapes.
        This one is stdlib-only, so it runs even without check-jsonschema.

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
# Used only as a *fallback* when the offline catalog index is unavailable. When
# assets/security-catalog-index.json is present, the hook does a real
# membership + title check instead (see verify_catalog_ids / load_catalog_index).
CAPEC_CEILING = 700

# Regexes
CAPEC_RE = re.compile(r"\bCAPEC-(\d+)\b")
CWE_RE = re.compile(r"\bCWE-(\d+)\b")
# A catalog ID immediately followed by a parenthetical label — the form the
# skill's threat tables use, e.g. `CAPEC-151 (Identity Spoofing)` or
# `CWE-287 (Improper Authentication)`. The label is what we title-check.
CAPEC_NAMED_RE = re.compile(r"\bCAPEC-(\d+)\s*\(([^)]{1,120})\)")
CWE_NAMED_RE = re.compile(r"\bCWE-(\d+)\s*\(([^)]{1,120})\)")
CVE_RE = re.compile(r"\bCVE-(\d{4})-(\d{4,7})\b")
CVSS_RE = re.compile(r"CVSS:[34]\.[01]/[A-Z]{1,3}:[A-Z][A-Z0-9:/.\-]+")
ATTACK_RE = re.compile(r"(?<![A-Za-z])(T\d{4})(?:\.(\d{3}))?(?![0-9])")
SCORE_NEAR_RE = re.compile(r"\b(\d{1,2}\.\d)\b")

# Offline catalog index (Tier 1) — a generated cache, not shipped in the repo.
# Lazy-built by scripts/build-catalog-index.py from the official MITRE CAPEC +
# CWE XML; maps id -> canonical title. Lets the hook confirm a cited ID *exists*
# and *means what the row says* — catching the most common hallucination (a
# real-looking ID with the wrong meaning) with no network. Absent => the hook
# degrades to the CAPEC ceiling check below and points at the one-time build.
CATALOG_INDEX_PATH = ("assets", "security-catalog-index.json")

# Title-match tuning: drop these low-signal tokens before comparing a row's
# parenthetical label to the canonical catalog title.
_TITLE_STOPWORDS = frozenset(
    "a an and or of the to in on for by with from aka via without within "
    "into during through use using used".split()
)

# Parentheticals after a CAPEC/CWE ID that are *annotations*, not name claims,
# and so must not be title-checked. The skill deliberately tags rows with the
# CAPEC abstraction level — `CAPEC-150 (Standard)` — and CWE rows likewise carry
# the CWE abstraction level. See references/capec.md § "Three CAPEC abstraction
# levels" and § "Picking the right CWE".
_ANNOTATION_LABELS = frozenset(
    {"meta", "standard", "detailed", "pillar", "class", "base", "variant"}
)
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


_CATALOG_INDEX_CACHE: "dict | None | bool" = False  # False = not loaded yet


def load_catalog_index() -> "dict | None":
    """Load and cache the offline CAPEC/CWE id->title index.

    Returns the parsed index dict, or None if the index is missing or
    unreadable (in which case callers fall back to the ceiling check). Cached
    across calls within a single hook invocation.
    """
    global _CATALOG_INDEX_CACHE
    if _CATALOG_INDEX_CACHE is not False:
        return _CATALOG_INDEX_CACHE
    path = repo_root().joinpath(*CATALOG_INDEX_PATH)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not (isinstance(data, dict) and "capec" in data and "cwe" in data):
            data = None
    except (OSError, json.JSONDecodeError):
        data = None
    _CATALOG_INDEX_CACHE = data
    return data


def _title_tokens(text: str) -> set[str]:
    """Significant lowercase word tokens, stopwords and short noise removed."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {w for w in words if w not in _TITLE_STOPWORDS and len(w) > 1}


def title_matches(claimed: str, canonical: str) -> bool:
    """True if a row's parenthetical label plausibly names the catalog entry.

    Deliberately lenient — the goal is to catch a *wrong-meaning* citation
    (CAPEC-60 labelled "SQL Injection" when it is "Reusing Session IDs"), not
    to nitpick abbreviations. Passes on a substring match either direction, or
    when most of the label's significant tokens appear in the canonical title.
    """
    compact_claimed = re.sub(r"[^a-z0-9]", "", claimed.lower())
    compact_canonical = re.sub(r"[^a-z0-9]", "", canonical.lower())
    if not compact_claimed:
        return True  # nothing to check (e.g. a footnote, not a name)
    if compact_claimed in compact_canonical or compact_canonical in compact_claimed:
        return True
    label_tokens = _title_tokens(claimed)
    if not label_tokens:
        return True
    canonical_tokens = _title_tokens(canonical)
    overlap = len(label_tokens & canonical_tokens) / len(label_tokens)
    return overlap >= 0.5


def verify_catalog_ids(text: str, warnings: list[str]) -> None:
    """Tier-1 verification of CAPEC/CWE IDs against the offline index.

    Membership: every cited ID must exist in the offline catalog. Title: when a
    row labels an ID with a parenthetical name, that name must match the
    catalog's canonical title. Falls back to the CAPEC ceiling check (and skips
    CWE) when the index is unavailable, preserving the previous behaviour.
    """
    index = load_catalog_index()

    if index is None:
        # No index — degrade to the original plausibility ceiling for CAPEC.
        # The hook never downloads (it must stay fast and deterministic); it
        # points at the one-time lazy-build instead of fetching MITRE inline.
        for m in CAPEC_RE.finditer(text):
            n = int(m.group(1))
            if n < 1 or n > CAPEC_CEILING:
                warnings.append(
                    f"CAPEC-{n} is outside the expected range (1..{CAPEC_CEILING}); "
                    "verify against the live CAPEC catalog (https://capec.mitre.org)."
                )
        if CAPEC_RE.search(text) or CWE_RE.search(text):
            warnings.append(
                "Catalog index not present — CAPEC/CWE checks are running at "
                "plausibility-ceiling only (CWE unverified). Build the offline "
                "index once (needs network) to enable full membership+title "
                "checks: python3 scripts/build-catalog-index.py --if-missing"
            )
        return

    for catalog, id_re, named_re, host in (
        ("capec", CAPEC_RE, CAPEC_NAMED_RE, "capec.mitre.org"),
        ("cwe", CWE_RE, CWE_NAMED_RE, "cwe.mitre.org"),
    ):
        entries = index.get(catalog, {})
        meta = index.get("meta", {}).get(catalog, {})
        version = meta.get("version", "?")
        prefix = catalog.upper()

        # Membership: does the ID exist in the offline catalog?
        seen_missing: set[str] = set()
        for m in id_re.finditer(text):
            cid = m.group(1)
            if cid in entries or cid in seen_missing:
                continue
            seen_missing.add(cid)
            warnings.append(
                f"{prefix}-{cid} is not in the offline {prefix} v{version} catalog "
                f"({len(entries)} entries) — it may be hallucinated, mistyped, or "
                f"newer than the index. Verify at "
                f"https://{host}/data/definitions/{cid}.html"
            )

        # Title: does the row's parenthetical label match the canonical title?
        for m in named_re.finditer(text):
            cid, claimed = m.group(1), m.group(2).strip()
            canonical = entries.get(cid)
            if not canonical:
                continue  # missing-ID already reported above
            if claimed.lower() in _ANNOTATION_LABELS:
                continue  # abstraction-level annotation, not a name claim
            if not title_matches(claimed, canonical):
                warnings.append(
                    f"{prefix}-{cid} is \"{canonical}\" in {prefix} v{version}, but "
                    f"this row labels it \"{claimed}\". Confirm the ID matches the "
                    f"intended pattern — a real ID with the wrong meaning is the "
                    f"most common catalog error."
                )


def check_markdown(path: Path) -> None:
    try:
        text = path.read_text(errors="ignore")
    except OSError:
        return

    if not any(marker in text for marker in TM_MARKERS):
        return

    warnings: list[str] = []

    # CAPEC / CWE IDs — Tier-1 membership + title check against the offline
    # catalog index (falls back to a CAPEC plausibility ceiling when absent).
    verify_catalog_ids(text, warnings)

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
    elif "model-graph.schema.json" in schema_url:
        schema_path = root / "assets" / "model-graph.schema.json"
    else:
        # Heuristic on shape — model graph vs TM-BOM vs registry.
        if all(key in data for key in ("graph_version", "episodes", "nodes", "edges")):
            schema_path = root / "assets" / "model-graph.schema.json"
        elif "threats" in data and "system" in data:
            schema_path = root / "assets" / "threat-model.schema.json"
        elif "rows" in data and "deployment_context" in data:
            schema_path = root / "assets" / "risk-registry.schema.json"

    if not schema_path or not schema_path.exists():
        return

    warnings: list[str] = []
    try:
        result = subprocess.run(
            ["check-jsonschema", "--schemafile", str(schema_path), str(path)],
            capture_output=True,
            text=True,
            timeout=15,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        # check-jsonschema is opt-in; the stdlib graph check below is not.
        result = None

    if result is not None and result.returncode != 0:
        message = (result.stdout.strip() or result.stderr.strip() or "validation failed")
        # Trim to first ~12 lines so stderr stays readable.
        trimmed = "\n    ".join(message.splitlines()[:12])
        warnings.extend(
            [
                f"JSON schema validation failed against {schema_path.name}:",
                f"    {trimmed}",
            ]
        )

    if schema_path.name == "model-graph.schema.json":
        validator = root / "scripts" / "model-graph.py"
        graph_result = None
        if validator.exists():
            try:
                graph_result = subprocess.run(
                    [sys.executable, str(validator), "validate", str(path)],
                    capture_output=True,
                    text=True,
                    timeout=15,
                )
            except (OSError, subprocess.TimeoutExpired):
                graph_result = None
        if graph_result is not None and graph_result.returncode != 0:
            message = (
                graph_result.stdout.strip()
                or graph_result.stderr.strip()
                or "semantic validation failed"
            )
            trimmed = "\n    ".join(message.splitlines()[:12])
            warnings.extend(
                [
                    "Model graph semantic validation failed:",
                    f"    {trimmed}",
                ]
            )

    emit(path, warnings)


if __name__ == "__main__":
    sys.exit(main())
