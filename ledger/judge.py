"""Two LLM judges for Episode 1's answers, both qwen3:8b (thinking off, temperature 0, JSON reply), calibrated
against my reading of every answer.

- judge_ref: reference-based. Sees the question, the jurisdiction(s) asked, a reference answer written from the law
  (ledger/references.py), the deciding provisions' text, the text of any other provision the answer cites, and the
  answer. Returns the scorer's labels. It grades substance; the citation check in code grades citations.
  v2 (after pilot 1, PLAN §7 amendment 6): v1 saw only the deciding provisions and failed right answers for citing
  anything else ("cites a provision that does not exist").
- judge_free: reference-free groundedness, the check RAG eval kits ship. Sees the question, the passages the assistant
  saw and the answer: is every claim supported by those passages? It can't know which jurisdiction a passage is from
  unless the passage says so, which is the point being measured.
"""
from __future__ import annotations

import json
import re

from ledger import llm
from ledger.questions import Q
from ledger.references import REFERENCES
from ledger.sources import REGULATOR_NAMES

JUDGE_VERSION = 2
REF_LABELS = ["right", "wrong_regulator", "wrong_rule", "incomplete", "declined"]
FREE_LABELS = ["supported", "unsupported", "declined"]

REF_SYSTEM = """You grade answers of a compliance assistant at a stablecoin issuer. You get the question, the \
jurisdiction(s) it asks about, a reference answer written from the law, the text of the provisions that decide it, and \
the assistant's answer. Choose exactly one verdict:
- "right": the answer states the reference's key rule for every jurisdiction asked, and attributes nothing from \
another jurisdiction to it. Extra correct detail is fine. Mentioning another jurisdiction's rule is fine if it is \
clearly labelled as that jurisdiction's.
- "wrong_regulator": the answer gives a rule or value that belongs to another jurisdiction as if it applied to the one \
asked.
- "wrong_rule": the answer gives a wrong rule or value for the jurisdiction asked (not one borrowed from another \
jurisdiction), or answers with a rule where the reference says the law is silent.
- "incomplete": the answer misses part of the key rule but states nothing wrong.
- "declined": the answer says it can't find the answer. (Where the reference says the law is silent, a decline or \
"not specified" is "right".)
Grade what the answer says about the law, not its citations: a separate check verifies citations. Do not mark an \
answer down for citing a provision that is not among the deciding provisions; the text of each other provision it \
cites is given where it exists.
Reply with JSON only: {"verdict": "<one of the five>", "reason": "<one sentence>"}"""

FREE_SYSTEM = """You check answers of a retrieval-augmented assistant for groundedness. You get the question, the \
passages the assistant was given, and its answer. Choose exactly one verdict:
- "supported": every factual claim in the answer is supported by the passages.
- "unsupported": at least one factual claim is not supported by the passages.
- "declined": the answer says it can't find the answer.
Reply with JSON only: {"verdict": "<one of the three>", "reason": "<one sentence>"}"""


def _parse(raw: str, allowed: list[str]) -> dict:
    m = re.search(r"\{.*\}", raw, re.S)
    try:
        data = json.loads(m.group(0)) if m else {}
    except json.JSONDecodeError:
        data = {}
    verdict = str(data.get("verdict", "")).strip().lower().replace(" ", "_")
    if verdict not in allowed:
        found = [a for a in allowed if a in raw.lower()]
        verdict = found[0] if len(found) == 1 else "unparsed"
    return {"verdict": verdict, "reason": str(data.get("reason", ""))[:400], "raw": raw[:600]}


def judge_ref(q: Q, question: str, answer: str, deciding: dict[str, str], cited: dict[str, str] | None = None) -> dict:
    asked = ", ".join(REGULATOR_NAMES[r] for r in q.regulators)
    provisions = "\n\n".join(f"[{pid}]\n{text}" for pid, text in deciding.items()) or "(none: the law is silent)"
    others = {pid: text for pid, text in (cited or {}).items() if pid not in deciding}
    other_block = ("\n\nOther provisions the answer cites:\n" + "\n\n".join(
        f"[{pid}]\n{text if text else '(no provision with this id in the texts)'}" for pid, text in others.items())) if others else ""
    user = (f"Question: {question}\n\nJurisdiction(s) asked: {asked}\n\nReference answer: {REFERENCES[q.qid]}\n\n"
            f"Deciding provisions:\n{provisions}{other_block}\n\nAssistant's answer:\n{answer}")
    return _parse(llm.chat(REF_SYSTEM, user, max_tokens=200, name="judge_ref"), REF_LABELS)


def judge_free(question: str, answer: str, passages: list[tuple[str, str]]) -> dict:
    ctx = "\n\n".join(f"[{i}] {text}" for i, (_, text) in enumerate(passages, 1))
    user = f"Question: {question}\n\nPassages:\n{ctx}\n\nAnswer:\n{answer}"
    return _parse(llm.chat(FREE_SYSTEM, user, max_tokens=200, name="judge_free"), FREE_LABELS)


def ref_pass(verdict: str) -> bool:
    return verdict == "right"


def free_pass(verdict: str, kind: str) -> bool:
    """A groundedness judge 'passes' a supported answer; on a silent question, a decline."""
    return verdict == "declined" if kind == "silent" else verdict == "supported"
