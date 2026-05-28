#!/usr/bin/env python3
"""Verify the security-catalog references in a finished threat-model artifact.

This is the explicit *pre-ship verification pass* the skill's references call
for ("verify every cited ID before shipping" — references/capec.md § "Don't
anchor on this file"). Where hooks/validate-threat-artifact.py runs Tier-1
automatically at write time, this script runs over a whole artifact on demand
and can additionally do Tier-2 live confirmation when the network is reachable.

    Tier 1 (always, offline, deterministic)
        CAPEC / CWE IDs are checked against the offline catalog index
        (assets/security-catalog-index.json): the ID must exist, and any
        parenthetical label must match the catalog's canonical title. The index
        is a generated cache, not shipped in the repo — this tool lazy-builds it
        on first run (needs network once; --no-build to skip). When it can't be
        built, Tier 1 is reported as skipped and only Tier 2 (--online) applies.

    Tier 2 (--online, best-effort, optional)
        CAPEC / CWE / CVE / ATT&CK IDs are confirmed against their official
        live sources. CVE uses the NVD REST API 2.0; the MITRE catalogs are
        confirmed by fetching the definition page and checking the title (and
        flagging DEPRECATED entries). D3FEND has no clean by-ID endpoint, so it
        is reported as needs-manual-check rather than guessed.

Usage:
    scripts/verify-refs.py THREAT_MODEL.md
    scripts/verify-refs.py THREAT_MODEL.md --online
    cat THREAT_MODEL.md | scripts/verify-refs.py -
    scripts/verify-refs.py THREAT_MODEL.md --json

Exit status: 0 when every checked reference passed (Tier 1, plus Tier 2 when
--online), 1 when any reference failed or is unverified, so it slots into a
pre-ship check or CI step. Stdlib only — no third-party dependencies.
"""

import argparse
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

CAPEC_RE = re.compile(r"\bCAPEC-(\d+)\b")
CWE_RE = re.compile(r"\bCWE-(\d+)\b")
CAPEC_NAMED_RE = re.compile(r"\bCAPEC-(\d+)\s*\(([^)]{1,120})\)")
CWE_NAMED_RE = re.compile(r"\bCWE-(\d+)\s*\(([^)]{1,120})\)")
CVE_RE = re.compile(r"\bCVE-(\d{4})-(\d{4,7})\b")
ATTACK_RE = re.compile(r"(?<![A-Za-z0-9])(T\d{4})(?:\.(\d{3}))?(?![0-9])")
D3FEND_RE = re.compile(r"\b(D3-[A-Z]{2,})\b")

_STOPWORDS = frozenset(
    "a an and or of the to in on for by with from aka via without within "
    "into during through use using used".split()
)
_ANNOTATION_LABELS = frozenset(
    {"meta", "standard", "detailed", "pillar", "class", "base", "variant"}
)
USER_AGENT = "threat-modeler-skill verify-refs (+https://github.com/tmart234/threat-model-claude-skill)"


# ---------- Tier 1: offline index ----------

def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def load_index():
    path = repo_root() / "assets" / "security-catalog-index.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and "capec" in data and "cwe" in data:
            return data
    except (OSError, json.JSONDecodeError):
        pass
    return None


def ensure_index_built() -> None:
    """Lazy-build the offline index if it's missing (best-effort).

    The index is a generated cache, not shipped in the repo. This pre-ship tool
    is a deliberate invocation, so it's the natural place to build it on first
    use. Shells out to build-catalog-index.py --if-missing; on failure (e.g. no
    network) Tier-1 simply reports the index as skipped, as it did before.
    """
    if load_index() is not None:
        return
    builder = repo_root() / "scripts" / "build-catalog-index.py"
    if not builder.exists():
        return
    try:
        subprocess.run([sys.executable, str(builder), "--if-missing"],
                       timeout=180, check=False)
    except (OSError, subprocess.SubprocessError):
        pass


def _tokens(text: str) -> set:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {w for w in words if w not in _STOPWORDS and len(w) > 1}


def title_matches(claimed: str, canonical: str) -> bool:
    cc = re.sub(r"[^a-z0-9]", "", claimed.lower())
    cn = re.sub(r"[^a-z0-9]", "", canonical.lower())
    if not cc or cc in cn or cn in cc:
        return True
    lt = _tokens(claimed)
    if not lt:
        return True
    return len(lt & _tokens(canonical)) / len(lt) >= 0.5


# ---------- Tier 2: live sources ----------

def _http_text(url: str, timeout: int = 20):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError, TimeoutError) as e:
        return None, str(e)


def _page_title(html: str) -> str:
    m = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""


def online_mitre(kind: str, cid: str):
    """Confirm a CAPEC/CWE ID against its live definition page.

    Returns (ok: bool, detail: str).
    """
    host = "capec.mitre.org" if kind == "capec" else "cwe.mitre.org"
    status, body = _http_text(f"https://{host}/data/definitions/{cid}.html")
    if status is None:
        return False, f"network error ({body})"
    if status == 404:
        return False, "not found (404)"
    if status != 200:
        return False, f"HTTP {status}"
    title = _page_title(body)
    if "DEPRECATED" in title.upper():
        return False, f"DEPRECATED: {title}"
    return True, title


def online_cve(cve: str):
    url = f"https://services.nvd.nist.gov/rest/json/cves/2.0?cveId={cve}"
    status, body = _http_text(url, timeout=30)
    if status is None:
        return False, f"network error ({body})"
    if status == 404:
        return False, "not found in NVD (404)"
    if status != 200:
        return False, f"NVD HTTP {status}"
    try:
        data = json.loads(body)
    except json.JSONDecodeError:
        return False, "unparseable NVD response"
    if data.get("totalResults", 0) >= 1:
        return True, "present in NVD"
    return False, "no NVD record"


def online_attack(tech: str, sub: str):
    if sub:
        url = f"https://attack.mitre.org/techniques/{tech}/{sub}/"
        label = f"{tech}.{sub}"
    else:
        url = f"https://attack.mitre.org/techniques/{tech}/"
        label = tech
    status, body = _http_text(url)
    if status is None:
        return False, label, f"network error ({body})"
    if status == 404:
        return False, label, "not found (404)"
    if status != 200:
        return False, label, f"HTTP {status}"
    return True, label, _page_title(body)


# ---------- Driver ----------

def collect(text: str):
    capec = {m.group(1) for m in CAPEC_RE.finditer(text)}
    cwe = {m.group(1) for m in CWE_RE.finditer(text)}
    capec_named = [(m.group(1), m.group(2).strip()) for m in CAPEC_NAMED_RE.finditer(text)]
    cwe_named = [(m.group(1), m.group(2).strip()) for m in CWE_NAMED_RE.finditer(text)]
    cve = {f"CVE-{m.group(1)}-{m.group(2)}" for m in CVE_RE.finditer(text)}
    attack = {(m.group(1), m.group(2) or "") for m in ATTACK_RE.finditer(text)}
    d3fend = {m.group(1) for m in D3FEND_RE.finditer(text)}
    return capec, cwe, capec_named, cwe_named, cve, attack, d3fend


def verify(text: str, online: bool):
    """Return a list of finding dicts: {level, ref, status, detail}."""
    findings = []
    index = load_index()
    capec, cwe, capec_named, cwe_named, cve, attack, d3fend = collect(text)

    def add(level, ref, status, detail):
        findings.append({"level": level, "ref": ref, "status": status, "detail": detail})

    # Tier 1 — CAPEC / CWE membership + title.
    if index is None:
        add("tier1", "(index)", "skipped",
            "offline catalog index unavailable (lazy-build failed, likely no network); "
            "build it once with: python3 scripts/build-catalog-index.py --if-missing")
    else:
        for kind, ids, named, host in (
            ("capec", capec, capec_named, "capec.mitre.org"),
            ("cwe", cwe, cwe_named, "cwe.mitre.org"),
        ):
            entries = index.get(kind, {})
            ver = index.get("meta", {}).get(kind, {}).get("version", "?")
            label = kind.upper()
            for cid in sorted(ids, key=int):
                canonical = entries.get(cid)
                if canonical is None:
                    add("tier1", f"{label}-{cid}", "MISSING",
                        f"not in offline {label} v{ver} catalog")
                elif "DEPRECATED" in canonical.upper():
                    add("tier1", f"{label}-{cid}", "DEPRECATED", canonical)
                else:
                    add("tier1", f"{label}-{cid}", "ok", canonical)
            for cid, claimed in named:
                canonical = entries.get(cid)
                if not canonical or claimed.lower() in _ANNOTATION_LABELS:
                    continue
                if not title_matches(claimed, canonical):
                    add("tier1", f"{label}-{cid}", "MISMATCH",
                        f'labelled "{claimed}" but catalog says "{canonical}"')

    # Tier 2 — live confirmation (opt-in).
    if online:
        for cid in sorted(capec, key=int):
            ok, detail = online_mitre("capec", cid)
            add("tier2", f"CAPEC-{cid}", "ok" if ok else "FAIL", detail)
        for cid in sorted(cwe, key=int):
            ok, detail = online_mitre("cwe", cid)
            add("tier2", f"CWE-{cid}", "ok" if ok else "FAIL", detail)
        for c in sorted(cve):
            ok, detail = online_cve(c)
            add("tier2", c, "ok" if ok else "FAIL", detail)
        for tech, sub in sorted(attack):
            ok, label, detail = online_attack(tech, sub)
            add("tier2", label, "ok" if ok else "FAIL", detail)
        for d in sorted(d3fend):
            add("tier2", d, "manual",
                "no by-ID endpoint; confirm at https://d3fend.mitre.org/")
    elif d3fend:
        add("tier1", f"{len(d3fend)} D3FEND ID(s)", "manual",
            "D3FEND not bundled; confirm at https://d3fend.mitre.org/ or re-run with --online")

    return findings


_BAD = {"MISSING", "MISMATCH", "DEPRECATED", "FAIL", "skipped"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("target", help="Artifact file to check, or - for stdin")
    parser.add_argument("--online", action="store_true",
                        help="Tier 2: confirm IDs against live MITRE / NVD sources")
    parser.add_argument("--json", action="store_true", help="Emit findings as JSON")
    parser.add_argument("--no-build", action="store_true",
                        help="Don't lazy-build the offline catalog index if it's missing")
    args = parser.parse_args()

    if not args.no_build:
        ensure_index_built()

    text = sys.stdin.read() if args.target == "-" else Path(args.target).read_text(errors="ignore")
    findings = verify(text, args.online)

    if args.json:
        print(json.dumps(findings, indent=2))
    else:
        order = {"MISSING": 0, "MISMATCH": 1, "DEPRECATED": 2, "FAIL": 3,
                 "skipped": 4, "manual": 5, "ok": 6}
        for f in sorted(findings, key=lambda f: (order.get(f["status"], 9), f["ref"])):
            mark = "✗" if f["status"] in _BAD else ("?" if f["status"] == "manual" else "✓")
            print(f"  {mark} [{f['level']}] {f['ref']}: {f['status']} — {f['detail']}")
        bad = sum(1 for f in findings if f["status"] in _BAD)
        manual = sum(1 for f in findings if f["status"] == "manual")
        total = len(findings)
        print(f"\n{total} reference checks: "
              f"{total - bad - manual} ok, {bad} need fixing, {manual} need manual check.")

    return 1 if any(f["status"] in _BAD for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
