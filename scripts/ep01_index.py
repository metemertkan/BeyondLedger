"""Parse Episode 1's texts and (re)build the index in bl1-pg: provisions and Act 1's chunks, each embedded with bge-m3.

    uv run python scripts/ep01_index.py
"""
from __future__ import annotations

import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ledger import store  # noqa: E402
from ledger.texts import chunks, load_all  # noqa: E402

if __name__ == "__main__":
    t0 = time.time()
    provs = load_all()
    ch = chunks(provs)
    print("provisions:", dict(Counter(p.source for p in provs)), "chunks:", dict(Counter(c.source for c in ch)))
    store.build(provs, ch)
    print(f"indexed {len(provs)} provisions and {len(ch)} chunks in {time.time() - t0:.0f} s")
