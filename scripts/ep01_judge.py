"""Run both LLM judges on a finished run's answers and attach them to each answer's Langfuse trace: the judge calls as
observations on that trace, and the verdicts as scores (judge_ref, judge_free; judge_ref_pass, judge_free_pass).
Writes <run>/judges.jsonl (each line carries judge_version; keep an older judge's file as judges_v<n>.jsonl).
Resumable.

    uv run python scripts/ep01_judge.py pilot
"""
from __future__ import annotations

import json
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from ledger.tracing import client, enabled, load_env  # noqa: E402

load_env()
from ledger import judge, store  # noqa: E402
from ledger.designs import cited_ids, sentences  # noqa: E402
from ledger.questions import BY_ID  # noqa: E402

LOCK = threading.Lock()


def texts_for(seen: list[dict], prov: dict[str, str], chunk: dict[int, str]) -> list[tuple[str, str]]:
    out = []
    for s in seen:
        if s["ref"].startswith("chunk "):
            out.append((s["ref"], chunk[int(s["ref"].split()[1])]))
        else:
            out.append((s["ref"], prov[s["ref"]]))
    return out


def check_index(answers: list[dict], prov: dict[str, str], chunk: dict[int, str]) -> None:
    """A run is judged against the index it was answered from: chunk ids and provision ids change when it is rebuilt."""
    missing = sorted({s["ref"] for a in answers for s in a.get("seen", [])
                      if (int(s["ref"].split()[1]) not in chunk if s["ref"].startswith("chunk ") else s["ref"] not in prov)})
    if missing:
        sys.exit(f"{len(missing)} passages these answers saw are not in the current index (rebuilt since?), e.g. {missing[:3]}")


def main(run_name: str, workers: int = 4) -> None:
    run = ROOT / "results" / "ep01" / run_name
    answers = [json.loads(l) for l in (run / "answers.jsonl").read_text().splitlines() if l.strip()]
    path = run / "judges.jsonl"
    done = set()
    if path.exists():
        for l in path.read_text().splitlines():
            r = json.loads(l)
            done.add((r["design"], r["qid"], r["phrasing"]))
    with store.connect() as conn:
        prov = dict(conn.execute("SELECT pid, text FROM provisions").fetchall())
        chunk = dict(conn.execute("SELECT cid, text FROM chunks").fetchall())
    check_index(answers, prov, chunk)
    stamp = run / "index_fingerprint.txt"
    if stamp.exists() and stamp.read_text().strip() != store.fingerprint():
        sys.exit("the index has changed since this run was answered (index_fingerprint.txt)")
    lf = client() if enabled() else None
    todo = [a for a in answers if (a["design"], a["qid"], a["phrasing"]) not in done]
    print(f"{len(todo)} answers to judge ({len(done)} done)", flush=True)

    def one(a):
        q = BY_ID[a["qid"]]
        deciding = {pid: prov[pid] for reg in q.regulators for pid in q.cite.get(reg, []) if pid in prov}
        cited = {}
        for s in sentences(a["answer"]):
            for pid in cited_ids(s):
                cited.setdefault(pid, prov.get(pid, ""))
        passages = texts_for(a["seen"], prov, chunk)
        tid = a.get("langfuse_trace_id")
        if lf and tid:
            with lf.start_as_current_observation(trace_context={"trace_id": tid}, name="llm judges", as_type="evaluator",
                                                 input={"answer": a["answer"]}) as obs:
                ref = judge.judge_ref(q, a["question"], a["answer"], deciding, cited)
                free = judge.judge_free(a["question"], a["answer"], passages)
                obs.update(output={"judge_ref": ref["verdict"], "judge_free": free["verdict"]})
            for name, v, ok in (("judge_ref", ref, judge.ref_pass(ref["verdict"])),
                                ("judge_free", free, judge.free_pass(free["verdict"], q.kind))):
                lf.create_score(name=name, value=v["verdict"], data_type="CATEGORICAL", trace_id=tid,
                                score_id=f"{name}-{tid}", comment=v["reason"])
                lf.create_score(name=f"{name}_pass", value=ok, data_type="BOOLEAN", trace_id=tid,
                                score_id=f"{name}-pass-{tid}")
        else:
            ref = judge.judge_ref(q, a["question"], a["answer"], deciding, cited)
            free = judge.judge_free(a["question"], a["answer"], passages)
        rec = {"design": a["design"], "qid": a["qid"], "phrasing": a["phrasing"], "kind": q.kind, "judge_version": judge.JUDGE_VERSION,
               "judge_ref": ref, "judge_free": free}
        with LOCK:
            with path.open("a") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"{a['design']:16} {a['qid']:4} p{a['phrasing']}  ref={ref['verdict']:16} free={free['verdict']}", flush=True)

    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(one, todo))
    if lf:
        lf.flush()


if __name__ == "__main__":
    main(sys.argv[1])
