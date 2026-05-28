#!/usr/bin/env python3
"""Build the CAPEC + CWE catalog index used by the write-time hook and verify-refs.

This is the *generator* for `assets/security-catalog-index.json` — the Tier-1
(offline, deterministic) half of catalog-reference verification. It downloads
(or reads from disk) the official MITRE CAPEC and CWE XML catalogs and emits a
compact `id -> canonical-title` map for each. The map upgrades the hook from a
plausibility *ceiling* check (CAPEC-9999 is implausible) to a real *membership +
title* check (CAPEC-60 exists, and its canonical title is "Reusing Session IDs"
— does the row that cites it say the same thing?).

The index is a **generated cache, not shipped in the repo** — it's lazy-built on
first use (`scripts/verify-refs.py` builds it automatically when missing, or run
the one-liner below), so the ~120 KB snapshot isn't carried in every install and
can't go stale silently. The build needs network once; absent it, the hook and
verify-refs degrade to the CAPEC plausibility ceiling and mark CWE unverified.

    # Build the index if it isn't already present (lazy-build; no-op if present)
    scripts/build-catalog-index.py --if-missing

    # Force a rebuild from the latest MITRE catalogs (e.g. on a new release)
    scripts/build-catalog-index.py

    # Or build from local XML you already have
    scripts/build-catalog-index.py \
        --capec-xml capec_latest.xml \
        --cwe-xml cwec_v4.20.xml

    # Write somewhere other than assets/security-catalog-index.json
    scripts/build-catalog-index.py --out /tmp/index.json

Both catalogs are public domain (MITRE CAPEC, MITRE CWE). The index records
their published version and date in `meta` so the hook can tell you which
catalog snapshot it is checking against and the README can flag staleness.

Stdlib only — no third-party dependencies, matching the skill's offline-first,
opt-in-deps philosophy. Categories and Views are included alongside the primary
Attack_Pattern / Weakness entries so that legitimate references to grouping
nodes (CAPEC-1000 "Mechanisms of Attack", CAPEC-513 "Software", CWE-1000
"Research Concepts") are recognised as real IDs rather than flagged.
"""

import argparse
import io
import json
import sys
import urllib.error
import urllib.request
import zipfile
from datetime import date, timezone, datetime
from pathlib import Path
from xml.etree import ElementTree as ET

CAPEC_URL = "https://capec.mitre.org/data/xml/capec_latest.xml"
CWE_URL = "https://cwe.mitre.org/data/xml/cwec_latest.xml.zip"

# Element local-names that carry an `ID` + `Name` and are worth indexing.
CAPEC_TAGS = {"Attack_Pattern", "Category", "View"}
CWE_TAGS = {"Weakness", "Category", "View"}
CAPEC_CATALOG_TAG = "Attack_Pattern_Catalog"
CWE_CATALOG_TAG = "Weakness_Catalog"

USER_AGENT = "threat-modeler-skill catalog-index builder (+https://github.com/tmart234/threat-model-claude-skill)"


def _local(tag: str) -> str:
    """Strip the XML namespace from a tag: '{ns}Weakness' -> 'Weakness'."""
    return tag.rsplit("}", 1)[-1]


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return resp.read()


def load_capec_xml(args) -> bytes:
    if args.capec_xml:
        return Path(args.capec_xml).read_bytes()
    sys.stderr.write(f"Downloading CAPEC catalog from {CAPEC_URL} ...\n")
    return fetch(CAPEC_URL)


def load_cwe_xml(args) -> bytes:
    if args.cwe_xml:
        return Path(args.cwe_xml).read_bytes()
    sys.stderr.write(f"Downloading CWE catalog from {CWE_URL} ...\n")
    raw = fetch(CWE_URL)
    # The CWE "latest" download is a zip containing a single cwec_v*.xml.
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        name = next(n for n in zf.namelist() if n.endswith(".xml"))
        return zf.read(name)


def parse_catalog(xml_bytes: bytes, entry_tags: set, catalog_tag: str):
    """Return (entries: {id_str: title}, version: str, released: str).

    Walks the catalog once with iterparse so the 18 MB CWE file stays cheap.
    """
    entries: dict[str, str] = {}
    version = ""
    released = ""
    for event, elem in ET.iterparse(io.BytesIO(xml_bytes), events=("start", "end")):
        local = _local(elem.tag)
        if event == "start" and local == catalog_tag:
            version = elem.get("Version", "")
            released = elem.get("Date", "")
            continue
        if event != "end":
            continue
        if local in entry_tags:
            cid = elem.get("ID")
            name = elem.get("Name")
            if cid and name:
                entries[cid] = name.strip()
            elem.clear()
    return entries, version, released


def build(args) -> dict:
    capec_entries, capec_ver, capec_date = parse_catalog(
        load_capec_xml(args), CAPEC_TAGS, CAPEC_CATALOG_TAG
    )
    cwe_entries, cwe_ver, cwe_date = parse_catalog(
        load_cwe_xml(args), CWE_TAGS, CWE_CATALOG_TAG
    )

    if not capec_entries or not cwe_entries:
        raise SystemExit(
            "Refusing to write an index with an empty catalog "
            f"(CAPEC: {len(capec_entries)}, CWE: {len(cwe_entries)})."
        )

    # Sort numerically so the generated file diffs cleanly when regenerated.
    def numeric(d):
        return {k: d[k] for k in sorted(d, key=int)}

    return {
        "meta": {
            "description": (
                "Offline id->canonical-title index for MITRE CAPEC and CWE, "
                "used by hooks/validate-threat-artifact.py for write-time "
                "membership + title verification (Tier 1). Regenerate with "
                "scripts/build-catalog-index.py."
            ),
            "generated": datetime.now(timezone.utc).date().isoformat(),
            "source": "MITRE CAPEC (public domain), MITRE CWE (public domain)",
            "capec": {
                "version": capec_ver,
                "released": capec_date,
                "url": CAPEC_URL,
                "count": len(capec_entries),
            },
            "cwe": {
                "version": cwe_ver,
                "released": cwe_date,
                "url": CWE_URL,
                "count": len(cwe_entries),
            },
        },
        "capec": numeric(capec_entries),
        "cwe": numeric(cwe_entries),
    }


def default_index_path() -> Path:
    return Path(__file__).resolve().parent.parent / "assets" / "security-catalog-index.json"


def valid_index_at(path: Path) -> bool:
    """True if `path` holds a parseable index with both catalogs populated."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    return isinstance(data, dict) and bool(data.get("capec")) and bool(data.get("cwe"))


def ensure_index(out: Path | None = None, *, quiet: bool = False) -> "Path | None":
    """Lazy-build: return a valid index path, building it once if it's missing.

    Returns the path on success, or None when the index was absent and the
    build failed (e.g. no network) — so callers (verify-refs, the hook) can
    degrade gracefully to the plausibility ceiling instead of erroring.
    """
    out = out or default_index_path()
    if valid_index_at(out):
        return out
    if not quiet:
        sys.stderr.write(
            f"Catalog index not present at {out}; building once (needs network)...\n"
        )
    try:
        index = build(argparse.Namespace(capec_xml=None, cwe_xml=None, out=str(out)))
        out.write_text(json.dumps(index, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        return out
    except (urllib.error.URLError, urllib.error.HTTPError, OSError,
            ET.ParseError, SystemExit) as exc:
        if not quiet:
            sys.stderr.write(
                f"Catalog index build failed ({exc}); offline CAPEC/CWE title "
                "checks unavailable until it can be built.\n"
            )
        return None


def main() -> int:
    default_out = default_index_path()

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--capec-xml", help="Local CAPEC XML (else download latest)")
    parser.add_argument("--cwe-xml", help="Local CWE XML, unzipped (else download latest)")
    parser.add_argument("--out", default=str(default_out), help=f"Output path (default: {default_out})")
    parser.add_argument("--if-missing", action="store_true",
                        help="Lazy-build: build only if the output isn't already a valid index; no-op if present")
    args = parser.parse_args()

    out = Path(args.out)
    if args.if_missing and valid_index_at(out):
        sys.stderr.write(f"{out} already present and valid; nothing to do (--if-missing).\n")
        return 0

    index = build(args)
    out.write_text(json.dumps(index, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    m = index["meta"]
    size_kb = out.stat().st_size / 1024
    sys.stderr.write(
        f"Wrote {out} ({size_kb:.0f} KB)\n"
        f"  CAPEC v{m['capec']['version']} ({m['capec']['released']}): "
        f"{m['capec']['count']} entries\n"
        f"  CWE   v{m['cwe']['version']} ({m['cwe']['released']}): "
        f"{m['cwe']['count']} entries\n"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
