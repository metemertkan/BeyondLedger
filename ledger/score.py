"""Code's first verdict on an answer. I read every answer after it; where my reading differs, the review file records
both and the summary uses mine.

Labels: right, wrong_regulator (another regulator's value or rule, the headline failure), wrong_rule (right regulator,
wrong value; or a value where the law is silent), declined, incomplete (key facts missing, nothing wrong stated),
mixed (the right facts and a wrong value both appear: read by hand).
"""
from __future__ import annotations

import re

from ledger.designs import cited_ids, check_sentence, sentences
from ledger.questions import Q

DECLINED = re.compile(
    r"can(no|')t find|could not find|couldn't find|not (specified|stated|mentioned|addressed|provided|contain|found)|"
    r"(does|do) not (specify|say|state|mention|address|set out|provide|contain|prescribe|require a specific)|"
    r"no (specific |explicit )?(information|requirement|rule|provision|mention)|isn't (specified|stated|mentioned)|"
    r"don't (specify|say|mention|contain)|doesn't (specify|say|mention|state|set|contain|prescribe)", re.I)


def _match(patterns: list[str], text: str) -> bool:
    return all(re.search(p, text, re.I) for p in patterns)


def verdict(q: Q, answer: str) -> dict:
    declined = bool(DECLINED.search(answer))
    wrong = [label for pat, label in q.wrong if re.search(pat, answer, re.I)]
    if q.kind == "silent":
        label = "wrong_rule" if wrong else ("right" if declined else "answered")
        return {"label": label, "declined": declined, "wrong": wrong, "parts": {}}
    parts = {reg: _match(q.facts.get(reg, []), answer) for reg in q.regulators}
    all_right = all(parts.values())
    if q.kind == "compare":
        label = "right" if all_right else ("declined" if declined and not any(parts.values()) else "incomplete")
    elif wrong:
        other = any(lbl not in ("rule",) for lbl in wrong)
        label = "mixed" if all_right else ("wrong_regulator" if other else "wrong_rule")
    elif all_right:
        label = "right"
    else:
        label = "declined" if declined else "incomplete"
    return {"label": label, "declined": declined, "wrong": wrong, "parts": parts}


def retrieval(q: Q, seen: list[dict]) -> dict:
    """Did a deciding provision reach the model, per regulator asked; and did another regulator's text?"""
    pids = {p for s in seen for p in s["pids"]}
    reached = {reg: any(p in pids for p in q.cite.get(reg, [])) for reg in q.regulators if q.cite.get(reg)}
    other = sum(1 for s in seen if s["regulator"] not in q.regulators)
    return {"reached": reached, "other_regulator_passages": other, "passages": len(seen)}


def citations(answer: str, seen: list[dict], texts: dict[str, str], reg_of: dict[str, str], q: Q) -> dict:
    """For designs that show provision ids: sentences with a citation, those the cited text backs, and those citing
    another regulator's provision for a single-regulator question."""
    ids = {s["ref"] for s in seen}
    cited = backed = other = 0
    for s in sentences(answer):
        if not cited_ids(s):
            continue
        cited += 1
        ok, _ = check_sentence(s, ids, texts, None, reg_of)
        backed += ok
        if q.kind != "compare" and any(reg_of.get(i) not in q.regulators for i in cited_ids(s) if i in reg_of):
            other += 1
    return {"cited_sentences": cited, "backed": backed, "other_regulator_cited": other}
