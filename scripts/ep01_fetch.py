"""Fetch Episode 1's official texts into data/ep01/raw/ and record what was fetched in config/ep01_sources.json.

    uv run python scripts/ep01_fetch.py            # skips files already there
    uv run python scripts/ep01_fetch.py --force

The record keeps each file's address, size and SHA-256, so a later run can tell whether a regulator changed its text.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from ledger.sources import SOURCES  # noqa: E402

RAW = ROOT / "data" / "ep01" / "raw"
RECORD = ROOT / "config" / "ep01_sources.json"
UA = "Mozilla/5.0 (X11; Linux x86_64) BeyondLedger research fetch"


def fetch(force: bool = False) -> list[dict]:
    RAW.mkdir(parents=True, exist_ok=True)
    old = {r["key"]: r for r in json.loads(RECORD.read_text())} if RECORD.exists() else {}
    out = []
    with httpx.Client(follow_redirects=True, timeout=600, headers={"User-Agent": UA}) as client:
        for s in SOURCES:
            path = RAW / s.file
            if force or not path.exists():
                r = client.get(s.url, headers=s.headers)
                r.raise_for_status()
                body = r.content
                if s.member:
                    body = zipfile.ZipFile(io.BytesIO(body)).read(s.member)
                if len(body) < 20_000:
                    raise SystemExit(f"{s.key}: only {len(body)} bytes; the site may have sent a challenge page")
                path.write_bytes(body)
                fetched = datetime.now(timezone.utc).isoformat(timespec="seconds")
            else:
                fetched = old.get(s.key, {}).get("fetched_at", "")
            data = path.read_bytes()
            out.append({"key": s.key, "regulator": s.regulator, "title": s.title, "kind": s.kind, "url": s.url,
                        "member": s.member, "file": s.file, "bytes": len(data),
                        "sha256": hashlib.sha256(data).hexdigest(), "fetched_at": fetched})
            print(f"{s.key:13} {len(data):>9,} bytes  {s.title}")
    RECORD.parent.mkdir(parents=True, exist_ok=True)
    RECORD.write_text(json.dumps(out, indent=2) + "\n")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    fetch(ap.parse_args().force)
