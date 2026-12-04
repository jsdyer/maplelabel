#!/usr/bin/env python3
"""Refresh CFIA's public list of federally registered meat establishments."""
import argparse
import csv
from datetime import datetime, timezone
import io
import json
from pathlib import Path
import re
import tempfile
import unicodedata
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
URL = "https://apps.inspection.canada.ca/webapps/MeatList/Home/GetAllOperators"
SOURCE = "https://apps.inspection.canada.ca/webapps/MeatList/?lang=en"


def earlier_listings(previous, records):
    """Keep old links readable when a number drops out of the current file."""
    current = {r["slug"] for r in records}
    prior = [dict(r, last_seen=previous["retrieved"]) for r in previous.get("records", [])]
    return [r for r in previous.get("earlier", []) + prior if r["slug"] not in current]


def refresh(path=None):
    if path:
        raw = Path(path).read_bytes()
    else:
        request = urllib.request.Request(URL, headers={"User-Agent": "CoolCode.ca public meat establishment lookup"})
        with urllib.request.urlopen(request, timeout=90) as response:
            raw = response.read()
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    required = {"EST_NUM1", "NAME1", "ADB_NAME1", "LOC_CITY1", "LOC_PROV1", "LASTUPDT1"}
    if not required.issubset(reader.fieldnames or []):
        raise ValueError("CFIA CSV is missing required columns; previous snapshot was kept")
    records = []
    for row in reader:
        number = row["EST_NUM1"].strip().upper()
        if not number:
            continue
        slug = unicodedata.normalize("NFKD", number).encode("ascii", "ignore").decode().lower()
        slug = re.sub(r"[^a-z0-9]+", "-", slug).strip("-")
        if not slug:
            raise ValueError(f"Cannot create a safe route for establishment {number!r}")
        records.append({"number": number, "slug": slug, "licensee": row["NAME1"].strip(), "operator": row["ADB_NAME1"].strip(), "city": row["LOC_CITY1"].strip(), "province": row["LOC_PROV1"].strip(), "address": row.get("LOC_ADD11", "").strip(), "source_updated": row["LASTUPDT1"].strip()[:10]})
    if len({record['slug'] for record in records}) != len({record['number'] for record in records}):
        raise ValueError("Two different establishment numbers would use the same route")
    if len(records) < 500:
        raise ValueError("CFIA CSV is unexpectedly small; previous snapshot was kept")
    target = ROOT / "web/data/establishments.json"
    payload = {"source": SOURCE, "retrieved": datetime.now(timezone.utc).date().isoformat(), "records": records}
    previous = json.loads(target.read_text(encoding="utf-8")) if target.exists() else {}
    payload["earlier"] = earlier_listings(previous, records)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=target.parent, delete=False) as handle:
        json.dump(payload, handle, ensure_ascii=False, separators=(",", ":"))
        temporary = Path(handle.name)
    temporary.chmod(0o644)
    temporary.replace(target)
    print(f"Saved {len(records)} CFIA establishment records")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", help="Use a downloaded CFIA CSV")
    refresh(parser.parse_args().file)
