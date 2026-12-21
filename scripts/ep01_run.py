"""Run Episode 1: every design on every question and phrasing, one JSON line per answer. Resumable: answers already in
the output file are skipped.

    uv run python scripts/ep01_run.py --out results/ep01/pilot --questions pilot --phrasings 1
    uv run python scripts/ep01_run.py --out results/ep01/full
"""
from __future__ import annotations

import argparse
import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from ledger import designs, store  # noqa: E402
from ledger.questions import BY_ID, PILOT, QUESTIONS  # noqa: E402
from ledger.score import citations, retrieval, verdict  # noqa: E402

LOCK = threading.Lock()


def provision_texts() -> tuple[dict[str, str], dict[str, str]]:
    with store.connect() as conn:
        rows = conn.execute("SELECT pid, text, regulator FROM provisions").fetchall()
    return {p: t for p, t, _ in rows}, {p: r for p, _, r in rows}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--questions", default="all", help="all, pilot, or ids separated by commas")
    ap.add_argument("--phrasings", type=int, default=2)
    ap.add_argument("--designs", default=",".join(designs.DESIGNS))
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()

    qs = QUESTIONS if a.questions == "all" else [BY_ID[q] for q in (PILOT if a.questions == "pilot" else a.questions.split(","))]
    out = ROOT / a.out
    out.mkdir(parents=True, exist_ok=True)
    path = out / "answers.jsonl"
    done = set()
    if path.exists():
        for line in path.read_text().splitlines():
            r = json.loads(line)
            done.add((r["design"], r["qid"], r["phrasing"]))
    texts, reg_of = provision_texts()
    jobs = [(d, q, i) for i in range(a.phrasings) for q in qs for d in a.designs.split(",") if (d, q.qid, i) not in done]
    print(f"{len(jobs)} answers to write ({len(done)} already in {path})", flush=True)

    def one(job):
        d, q, i = job
        question = q.phrasings[i]
        t0 = time.time()
        try:
            res = designs.RUN[d](question)
        except Exception as exc:  # recorded, not fatal: the summary counts failures
            rec = {"design": d, "qid": q.qid, "phrasing": i, "kind": q.kind, "question": question,
                   "error": f"{type(exc).__name__}: {exc}", "seconds": round(time.time() - t0, 1)}
        else:
            rec = {"design": d, "qid": q.qid, "phrasing": i, "kind": q.kind, "question": question,
                   "answer": res.answer, "seen": res.seen, "trace": res.trace,
                   "verdict": verdict(q, res.answer), "retrieval": retrieval(q, res.seen),
                   "citations": citations(res.answer, res.seen, texts, reg_of, q) if d in ("cite_or_decline", "built") else None,
                   "seconds": round(time.time() - t0, 1)}
        with LOCK:
            with path.open("a") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        label = rec.get("verdict", {}).get("label", "ERROR")
        print(f"{d:16} {q.qid:4} p{i}  {label:16} {rec['seconds']:6.1f}s", flush=True)

    with ThreadPoolExecutor(a.workers) as pool:
        list(pool.map(one, jobs))


if __name__ == "__main__":
    main()
