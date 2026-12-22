"""Run Episode 1 as Langfuse experiments: one experiment run per design over the dataset's items. Every answer is also
written to <out>/answers.jsonl (the repo's record, with its Langfuse trace id). Resumable: items already in the file
are skipped, and a resumed run joins the same experiment (same run name on the same dataset).

    uv run python scripts/ep01_run.py --run pilot --questions pilot --phrasings 1
    uv run python scripts/ep01_run.py --run full
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from ledger.tracing import client, enabled, load_env  # noqa: E402

load_env()
from ledger import designs, evals, store  # noqa: E402
from ledger.llm import CHAT_MODEL, EMBED_MODEL  # noqa: E402
from ledger.questions import BY_ID, PILOT, QUESTIONS  # noqa: E402
from ledger.score import citations, retrieval, verdict  # noqa: E402

LOCK = threading.Lock()


def provision_texts() -> tuple[dict[str, str], dict[str, str]]:
    with store.connect() as conn:
        rows = conn.execute("SELECT pid, text, regulator FROM provisions").fetchall()
    return {p: t for p, t, _ in rows}, {p: r for p, _, r in rows}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, help="run label: results go to results/ep01/<run>/")
    ap.add_argument("--questions", default="all", help="all, pilot, or ids separated by commas")
    ap.add_argument("--phrasings", type=int, default=2)
    ap.add_argument("--designs", default=",".join(designs.DESIGNS))
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    if not enabled():
        sys.exit("Langfuse keys missing: start docker-compose.langfuse.yml and keep LANGFUSE_* in .env")

    lf = client()
    evals.sync_dataset(lf)
    items = lf.get_dataset(evals.DATASET).items
    wanted = {q.qid for q in QUESTIONS} if a.questions == "all" else set(PILOT if a.questions == "pilot" else a.questions.split(","))
    items = [it for it in items if it.metadata["qid"] in wanted and it.metadata["phrasing"] < a.phrasings]
    items.sort(key=lambda it: (it.metadata["phrasing"], [q.qid for q in QUESTIONS].index(it.metadata["qid"])))

    out = ROOT / "results" / "ep01" / a.run
    out.mkdir(parents=True, exist_ok=True)
    stamp = out / "index_fingerprint.txt"
    if not stamp.exists():
        stamp.write_text(store.fingerprint() + "\n")
    elif stamp.read_text().strip() != store.fingerprint():
        sys.exit("the index has changed since this run started (index_fingerprint.txt): start a new run")
    path = out / "answers.jsonl"
    texts, reg_of = provision_texts()
    evaluators = evals.evaluators(texts, reg_of)

    for d in a.designs.split(","):
        done = set()
        if path.exists():
            for line in path.read_text().splitlines():
                r = json.loads(line)
                if r["design"] == d:
                    done.add((r["qid"], r["phrasing"]))
        todo = [it for it in items if (it.metadata["qid"], it.metadata["phrasing"]) not in done]
        print(f"== {d}: {len(todo)} answers to write ({len(done)} already in {path.relative_to(ROOT)})", flush=True)
        if not todo:
            continue

        def run_one(item, design=d):
            qid, i = item.metadata["qid"], item.metadata["phrasing"]
            q = BY_ID[qid]
            question = item.input["question"]
            t0 = time.time()
            res = designs.RUN[design](question)
            rec = {"design": design, "qid": qid, "phrasing": i, "kind": q.kind, "question": question,
                   "answer": res.answer, "seen": res.seen, "trace": res.trace,
                   "verdict": verdict(q, res.answer), "retrieval": retrieval(q, res.seen),
                   "citations": citations(res.answer, res.seen, texts, reg_of, q) if design in ("cite_or_decline", "built") else None,
                   "seconds": round(time.time() - t0, 1), "langfuse_trace_id": lf.get_current_trace_id()}
            with LOCK:
                with path.open("a") as f:
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            print(f"{design:16} {qid:4} p{i}  {rec['verdict']['label']:16} {rec['seconds']:6.1f}s", flush=True)
            return {"design": design, "answer": res.answer, "passages": res.seen, "route": res.trace.get("route")}

        async def task(*, item, **_):
            return await asyncio.to_thread(run_one, item)

        result = lf.run_experiment(
            name=f"ep01 {d}", run_name=f"{a.run} · {d}", data=todo, task=task,
            evaluators=evaluators, run_evaluators=[evals.run_summary], max_concurrency=a.workers,
            description=f"Episode 1, design {d}: {designs.RUN[d].__doc__ or ''}".strip(),
            metadata={"design": d, "run": a.run, "chat_model": CHAT_MODEL, "embed_model": EMBED_MODEL})
        print(result.format() if hasattr(result, "format") else result, flush=True)
    lf.flush()


if __name__ == "__main__":
    main()
