#!/usr/bin/env python3
"""scripts/fetch_source_doc.py

Fetch the OSSF "Projects" Google Doc as plain text and store a snapshot
under .cache/source-doc/. This is a *helper for curators*: it produces a
stable local working copy of the source inventory; it does NOT auto-create
records (Principle: human-curated seeding).

Usage:
    python scripts/fetch_source_doc.py [--doc-id <id>]
"""

from __future__ import annotations

import argparse
import datetime as dt
import sys
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DOC_ID = "1OxjsWHO2v8SfzG4KkqyJEAy8yn1GA1yjgN7QCm6q85Q"  # OpenSSF Security Architecture meeting notes (project list)
CACHE_DIR = REPO_ROOT / ".cache" / "source-doc"


def fetch(doc_id: str) -> bytes:
    url = f"https://docs.google.com/document/d/{doc_id}/export?format=txt"
    req = urllib.request.Request(url, headers={"User-Agent": "ossf-architecture-curator/0.1"})
    with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310
        return resp.read()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--doc-id",
        default=DEFAULT_DOC_ID,
        help=f"Google Doc ID (default: OSSF projects doc {DEFAULT_DOC_ID})",
    )
    args = parser.parse_args()

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    today = dt.date.today().isoformat()
    out_path = CACHE_DIR / f"projects-{today}.txt"

    try:
        content = fetch(args.doc_id)
    except Exception as exc:  # noqa: BLE001 — surface any fetch failure
        print(f"[fetch] ERROR: could not fetch doc {args.doc_id}: {exc}", file=sys.stderr)
        print(
            "[fetch] If the doc requires authentication, open it in a browser and "
            "paste the contents into the output file manually:",
            file=sys.stderr,
        )
        print(f"[fetch]   {out_path}", file=sys.stderr)
        return 1

    out_path.write_bytes(content)
    size = len(content)
    print(f"[fetch] saved {size} bytes to {out_path.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
