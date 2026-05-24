#!/usr/bin/env python3
"""CVSS calculator — thin wrapper around the `cvss` PyPI library.

Supports CVSS 3.0, 3.1, and 4.0 vectors. The version is auto-detected from the
vector prefix (`CVSS:3.1/...` -> CVSS3; `CVSS:4.0/...` -> CVSS4). For 3.x,
both base and environmental scores are reported when modified metrics are
present. For 4.0, the published score is reported with its severity band.

Usage:
    cvss-calc.py "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H"
    cvss-calc.py --json "CVSS:3.1/..."
    cvss-calc.py --batch tm-bom.json [--write]
    cvss-calc.py --batch risk-registry.json [--write]
    cvss-calc.py --test

Dependency: `pip install cvss` (MIT, Red Hat-maintained, ~150k weekly downloads).

In batch mode the input file is read; every CVSS vector found under
`extensions["threat-modeler.tmskill/cvss-vector-by-threat"]` (TM-BOM) or in
`rows[].base_vector` / `rows[].environmental_vector` (risk registry) is scored,
and the computed numbers are emitted to stdout. With `--write`, derived fields
are populated in place — TM-BOM `risks[]` and registry `rows[]`.
"""

import argparse
import json
import sys
from pathlib import Path

try:
    from cvss import CVSS3, CVSS4, CVSS2  # noqa: F401
except ImportError:
    sys.stderr.write(
        "The `cvss` library is required: pip install cvss\n"
        "(MIT-licensed, ~150k weekly downloads; see https://pypi.org/project/cvss/)\n"
    )
    sys.exit(2)


def _cvss_class(vector):
    if vector.startswith("CVSS:4.0/"):
        return CVSS4
    if vector.startswith("CVSS:3.0/") or vector.startswith("CVSS:3.1/"):
        return CVSS3
    raise ValueError(f"Unsupported CVSS version in vector: {vector!r}")


def score_vector(vector):
    """Score a vector; return base + environmental (v3.x) or single (v4.0)."""
    cls = _cvss_class(vector)
    v = cls(vector)
    out = {"vector": v.clean_vector()}
    if cls is CVSS3:
        base, _temporal, env = v.scores()
        base_sev, _, env_sev = v.severities()
        out["base_score"] = base
        out["base_severity"] = base_sev.upper()
        out["impact_sub_score"] = round(float(v.isc), 4)
        out["exploitability_sub_score"] = round(float(v.esc), 4)
        if env != base:
            out["environmental_score"] = env
            out["environmental_severity"] = env_sev.upper()
    else:  # CVSS4
        out["base_score"] = v.base_score
        out["base_severity"] = v.severity.upper()
    return out


def tm_bom_enums(base_score, impact_sub_score=None):
    """Map a CVSS base score to OWASP TML `risks[]` enum fields.

    Buckets follow CVSS 3.1 qualitative bands (None/Low/Medium/High/Critical)
    with a `very_high` slot for borderline-critical scores. `score` is the
    schema's 0-25 integer, derived as round(base_score * 2.5). Both bands and
    the formula are restated in `references/risk-rating.md`; keep them in sync.
    """
    if base_score == 0.0:
        level = "very_low"
    elif base_score < 4.0:
        level = "low"
    elif base_score < 7.0:
        level = "medium"
    elif base_score < 8.5:
        level = "high"
    elif base_score < 9.5:
        level = "very_high"
    else:
        level = "critical"

    if impact_sub_score is None:
        impact_map = {
            "very_low": "negligible",
            "low": "minor",
            "medium": "moderate",
            "high": "major",
            "very_high": "major",
            "critical": "severe",
        }
        impact = impact_map[level]
    elif impact_sub_score < 1.0:
        impact = "negligible"
    elif impact_sub_score < 2.5:
        impact = "minor"
    elif impact_sub_score < 4.0:
        impact = "moderate"
    elif impact_sub_score < 5.5:
        impact = "major"
    else:
        impact = "severe"

    likelihood_map = {
        "very_low": "rare",
        "low": "unlikely",
        "medium": "possible",
        "high": "likely",
        "very_high": "likely",
        "critical": "certain",
    }

    return {
        "likelihood": likelihood_map[level],
        "impact": impact,
        "level": level,
        "score": round(base_score * 2.5),
    }


# ---------- Batch mode ----------

TM_BOM_VECTOR_EXT = "threat-modeler.tmskill/cvss-vector-by-threat"


def batch_tm_bom(data):
    ext = data.get("extensions", {})
    vectors = ext.get(TM_BOM_VECTOR_EXT, {})
    return {threat_id: score_vector(v) for threat_id, v in vectors.items()}


def batch_risk_registry(data):
    results = {}
    for row in data.get("rows", []):
        threat_id = row.get("threat_id")
        if not threat_id:
            continue
        entry = {}
        if row.get("base_vector"):
            entry.update(score_vector(row["base_vector"]))
        if row.get("environmental_vector"):
            env_scored = score_vector(row["environmental_vector"])
            entry["environmental_full"] = env_scored
        results[threat_id] = entry
    return results


def apply_to_tm_bom(data, scored):
    risks_by_threat = {}
    for risk in data.get("risks", []):
        for t in risk.get("threats", []):
            risks_by_threat.setdefault(t, []).append(risk)
    for threat_id, scored_entry in scored.items():
        enums = tm_bom_enums(
            scored_entry["base_score"], scored_entry.get("impact_sub_score")
        )
        for risk in risks_by_threat.get(threat_id, []):
            risk.update(enums)


def apply_to_risk_registry(data, scored):
    for row in data.get("rows", []):
        threat_id = row.get("threat_id")
        entry = scored.get(threat_id)
        if not entry:
            continue
        if "base_score" in entry:
            row["base_score"] = entry["base_score"]
            row["base_severity"] = entry["base_severity"]
        env_full = entry.get("environmental_full")
        if env_full:
            row["environmental_score"] = env_full.get(
                "environmental_score", env_full["base_score"]
            )
            row["environmental_severity"] = env_full.get(
                "environmental_severity", env_full["base_severity"]
            )


# ---------- Self-test ----------

KNOWN_VECTORS = [
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H", 9.8, "CRITICAL"),
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H", 10.0, "CRITICAL"),
    ("CVSS:3.1/AV:L/AC:H/PR:H/UI:R/S:U/C:N/I:N/A:L", 1.8, "LOW"),
    ("CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:L/I:L/A:N", 5.4, "MEDIUM"),
    ("CVSS:3.1/AV:A/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H", 8.8, "HIGH"),
    ("CVSS:3.1/AV:P/AC:H/PR:H/UI:R/S:U/C:N/I:N/A:N", 0.0, "NONE"),
    ("CVSS:3.1/AV:L/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H", 8.4, "HIGH"),
    ("CVSS:3.1/AV:N/AC:H/PR:L/UI:R/S:C/C:L/I:L/A:N", 4.4, "MEDIUM"),
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N", 7.5, "HIGH"),
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H", 7.5, "HIGH"),
]


def self_test():
    failures = 0
    for vector, expected_score, expected_severity in KNOWN_VECTORS:
        result = score_vector(vector)
        score = float(result["base_score"])
        ok_score = abs(score - expected_score) < 0.05
        ok_sev = result["base_severity"] == expected_severity
        status = "OK" if (ok_score and ok_sev) else "FAIL"
        if not (ok_score and ok_sev):
            failures += 1
        print(
            f"[{status}] {vector} -> {score} ({result['base_severity']}) "
            f"expected {expected_score} ({expected_severity})"
        )
    env_vec = (
        "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H/"
        "MAV:A/MPR:L/CR:H/IR:H/AR:H"
    )
    result = score_vector(env_vec)
    print(
        f"[env] {env_vec} -> base={result['base_score']} "
        f"env={result.get('environmental_score')}"
    )
    # CVSS 4.0 smoke test
    v4 = "CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N"
    result = score_vector(v4)
    print(f"[v4.0] {v4} -> {result['base_score']} ({result['base_severity']})")
    return failures


# ---------- CLI ----------

def main():
    parser = argparse.ArgumentParser(description="CVSS 3.x / 4.0 calculator")
    parser.add_argument("vector", nargs="?", help="A CVSS vector string")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    parser.add_argument(
        "--batch",
        help="Score every vector in a TM-BOM or risk registry JSON file",
    )
    parser.add_argument(
        "--write",
        action="store_true",
        help="With --batch, write derived fields back into the file",
    )
    parser.add_argument(
        "--test", action="store_true", help="Run self-test against known vectors"
    )
    args = parser.parse_args()

    if args.test:
        sys.exit(1 if self_test() else 0)

    if args.batch:
        path = Path(args.batch)
        data = json.loads(path.read_text())
        if TM_BOM_VECTOR_EXT in data.get("extensions", {}):
            scored = batch_tm_bom(data)
            if args.write:
                apply_to_tm_bom(data, scored)
                path.write_text(json.dumps(data, indent=2) + "\n")
                print(f"Wrote derived fields to {path}", file=sys.stderr)
            print(json.dumps(scored, indent=2, default=str))
        elif "rows" in data:
            scored = batch_risk_registry(data)
            if args.write:
                apply_to_risk_registry(data, scored)
                path.write_text(json.dumps(data, indent=2) + "\n")
                print(f"Wrote derived fields to {path}", file=sys.stderr)
            print(json.dumps(scored, indent=2, default=str))
        else:
            print(
                "Batch input must be a TM-BOM with "
                "extensions['threat-modeler.tmskill/cvss-vector-by-threat'] "
                "or a risk registry with a `rows[]` array.",
                file=sys.stderr,
            )
            sys.exit(2)
        return

    if not args.vector:
        parser.error("Either a vector string, --batch, or --test is required")

    result = score_vector(args.vector)
    if args.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        line = f"{result['base_score']} {result['base_severity']}"
        if "environmental_score" in result:
            line += (
                f"  env={result['environmental_score']} "
                f"({result['environmental_severity']})"
            )
        print(line)


if __name__ == "__main__":
    main()
