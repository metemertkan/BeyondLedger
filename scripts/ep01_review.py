"""Send my reading of each answer to Langfuse as scores on the answer's trace: `reviewer` (my label) and
`reviewer_agrees` (whether code's label matched). Reads results/ep01/<run>/review.jsonl, one line per answer I read:
{"design", "qid", "phrasing", "label", "note"}. Answers without a line are ones where I agreed with code: they get
`reviewer` = code's label. Idempotent: score ids are fixed per trace.

    uv run python scripts/ep01_review.py pilot
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from ledger.tracing import client, load_env  # noqa: E402

if __name__ == "__main__":
    load_env()
    run = ROOT / "results" / "ep01" / sys.argv[1]
    answers = [json.loads(l) for l in (run / "answers.jsonl").read_text().splitlines() if l.strip()]
    review = {}
    if (run / "review.jsonl").exists():
        for l in (run / "review.jsonl").read_text().splitlines():
            if l.strip():
                r = json.loads(l)
                review[(r["design"], r["qid"], r["phrasing"])] = r
    lf = client()
    sent = changed = 0
    for a in answers:
        tid = a.get("langfuse_trace_id")
        if not tid:
            continue
        mine = review.get((a["design"], a["qid"], a["phrasing"]))
        label = mine["label"] if mine else a["verdict"]["label"]
        note = mine.get("note") if mine else None
        lf.create_score(name="reviewer", value=label, data_type="CATEGORICAL", trace_id=tid, score_id=f"reviewer-{tid}",
                        comment=note)
        lf.create_score(name="reviewer_agrees", value=label == a["verdict"]["label"], data_type="BOOLEAN",
                        trace_id=tid, score_id=f"reviewer-agrees-{tid}")
        sent += 1
        changed += label != a["verdict"]["label"]
    lf.flush()
    print(f"sent {sent} reviewer scores; {changed} differ from code's label")
