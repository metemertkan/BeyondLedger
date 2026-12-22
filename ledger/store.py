"""Postgres + pgvector (container bl1-pg): Act 1's chunks and the provisions, each with a bge-m3 vector, and the
provisions with an English full-text index for the hybrid search. Searches are exact (no ANN index): a few thousand
rows, and an approximate miss would be a different episode."""
from __future__ import annotations

import os

import psycopg

from ledger import llm
from ledger.texts import Chunk, Provision

DSN = os.environ.get("BL1_PG", "postgresql://ledger:ledger@127.0.0.1:5451/ledger")


def connect() -> psycopg.Connection:
    return psycopg.connect(DSN, autocommit=True)


def _vec(v: list[float]) -> str:
    return "[" + ",".join(f"{x:.6f}" for x in v) + "]"


def build(provs: list[Provision], chunks: list[Chunk]) -> None:
    """Drop and rebuild both tables, embedding everything (about 3,800 texts)."""
    with connect() as conn:
        conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        conn.execute("DROP TABLE IF EXISTS provisions, chunks")
        conn.execute("""CREATE TABLE provisions (
            pid text PRIMARY KEY, regulator text NOT NULL, source text NOT NULL, heading text NOT NULL,
            text text NOT NULL, emb vector(1024) NOT NULL,
            tsv tsvector GENERATED ALWAYS AS (to_tsvector('english', heading || ' ' || text)) STORED)""")
        conn.execute("""CREATE TABLE chunks (
            cid int PRIMARY KEY, regulator text NOT NULL, source text NOT NULL, text text NOT NULL,
            pids text[] NOT NULL, emb vector(1024) NOT NULL)""")
        conn.execute("CREATE INDEX provisions_tsv ON provisions USING gin (tsv)")
        pv = llm.embed([f"{p.heading}\n{p.text}" for p in provs])
        with conn.cursor() as cur:
            cur.executemany("INSERT INTO provisions (pid, regulator, source, heading, text, emb) VALUES (%s,%s,%s,%s,%s,%s)",
                            [(p.pid, p.regulator, p.source, p.heading, p.text, _vec(v)) for p, v in zip(provs, pv)])
        cv = llm.embed([c.text for c in chunks])
        with conn.cursor() as cur:
            cur.executemany("INSERT INTO chunks (cid, regulator, source, text, pids, emb) VALUES (%s,%s,%s,%s,%s,%s)",
                            [(c.cid, c.regulator, c.source, c.text, c.pids, _vec(v)) for c, v in zip(chunks, cv)])


def search_chunks(qvec: list[float], k: int = 5, regulators: list[str] | None = None) -> list[dict]:
    where = "WHERE regulator = ANY(%s)" if regulators else ""
    args = ([regulators] if regulators else []) + [_vec(qvec)]
    sql = f"SELECT cid, regulator, source, text, pids FROM chunks {where} ORDER BY emb <=> %s::vector LIMIT {int(k)}"
    with connect() as conn:
        rows = conn.execute(sql, args).fetchall()
    return [dict(zip(("cid", "regulator", "source", "text", "pids"), r)) for r in rows]


def search_provisions(qvec: list[float], k: int = 5, regulators: list[str] | None = None) -> list[dict]:
    where = "WHERE regulator = ANY(%s)" if regulators else ""
    args = ([regulators] if regulators else []) + [_vec(qvec)]
    sql = f"SELECT pid, regulator, source, heading, text FROM provisions {where} ORDER BY emb <=> %s::vector LIMIT {int(k)}"
    with connect() as conn:
        rows = conn.execute(sql, args).fetchall()
    return [dict(zip(("pid", "regulator", "source", "heading", "text"), r)) for r in rows]


def search_hybrid(question: str, qvec: list[float], regulators: list[str], k: int = 5, pool: int = 30) -> list[dict]:
    """Vector and full-text, each the top `pool` within the regulators, merged by reciprocal rank fusion (k=60)."""
    with connect() as conn:
        vec = conn.execute("SELECT pid FROM provisions WHERE regulator = ANY(%s) ORDER BY emb <=> %s::vector LIMIT %s",
                           [regulators, _vec(qvec), pool]).fetchall()
        txt = conn.execute("""SELECT pid FROM provisions, websearch_to_tsquery('english', %s) q
                              WHERE regulator = ANY(%s) AND tsv @@ q ORDER BY ts_rank_cd(tsv, q) DESC LIMIT %s""",
                           [_or_query(question), regulators, pool]).fetchall()
        score: dict[str, float] = {}
        for ranked in (vec, txt):
            for rank, (pid,) in enumerate(ranked):
                score[pid] = score.get(pid, 0.0) + 1.0 / (60 + rank + 1)
        top = sorted(score, key=lambda p: -score[p])[:k]
        rows = conn.execute("SELECT pid, regulator, source, heading, text FROM provisions WHERE pid = ANY(%s)", [top]).fetchall()
    by = {r[0]: dict(zip(("pid", "regulator", "source", "heading", "text"), r)) for r in rows}
    return [by[p] for p in top]


STOP = {"what", "which", "how", "does", "do", "is", "are", "the", "a", "an", "of", "to", "in", "for", "under", "must",
        "can", "may", "be", "by", "and", "or", "it", "its", "our", "we", "acme", "digital", "on", "with", "as", "if"}


def _or_query(question: str) -> str:
    """The question's content words joined with OR: a full-text match on any of them, ranked by how many and how close."""
    words = [w for w in "".join(c if c.isalnum() else " " for c in question.lower()).split() if w not in STOP and len(w) > 2]
    return " or ".join(words) if words else question


def fingerprint() -> str:
    """A hash of every provision and chunk id with its text: a run's answers are only judged against the same index."""
    import hashlib
    h = hashlib.sha256()
    with connect() as conn:
        for (pid, text) in conn.execute("SELECT pid, text FROM provisions ORDER BY pid"):
            h.update(f"p|{pid}|{text}\n".encode())
        for (cid, text) in conn.execute("SELECT cid, text FROM chunks ORDER BY cid"):
            h.update(f"c|{cid}|{text}\n".encode())
    return h.hexdigest()[:16]
