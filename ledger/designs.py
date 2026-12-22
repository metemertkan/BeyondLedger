"""Episode 1's five designs. Each takes a question and returns the answer, the passages the model saw, and a trace.

one_index, filtered and per_regulator retrieve Act 1's fixed-size chunks, shown under their document's title the way a
demo shows a PDF's file name. cite_or_decline and built retrieve provisions, shown with their ids, and must cite them.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

from ledger import llm, store
from ledger.sources import BY_KEY, EU, HK, REGULATOR_NAMES, SG
from ledger.tracing import observe

DESIGNS = ["one_index", "filtered", "per_regulator", "cite_or_decline", "built"]

BASE = ("You are the compliance assistant of Acme Digital, a stablecoin issuer. Answer the question using only the "
        "passages given. Be concise: at most five sentences. If the passages don't contain the answer, say that you "
        "can't find it in the provided texts.")
CITE = (" Each passage starts with its provision id in square brackets. End every sentence with the id(s) of the "
        "provision(s) it relies on, in square brackets, for example [MiCA Art. 49(4)].")
DECLINE = "I can't find this in the provided texts."


@dataclass
class Result:
    answer: str
    seen: list[dict]                       # what reached the model: {"ref", "regulator", "pids"}
    trace: dict = field(default_factory=dict)


# ------------------------------------------------------------------ routing

ROUTER = ("Which jurisdictions does this question ask about? Reply with JSON only, like {\"regulators\": [\"EU\"]}. "
          "Use \"EU\" for the European Union or MiCA, \"HK\" for Hong Kong, \"SG\" for Singapore or MAS. Use an empty "
          "list if none is named.")


def route_model(question: str) -> list[str]:
    raw = llm.chat(ROUTER, question, max_tokens=60, name="route")
    m = re.search(r"\{.*\}", raw, re.S)
    try:
        regs = json.loads(m.group(0)).get("regulators", []) if m else []
    except json.JSONDecodeError:
        regs = []
    return [r for r in (str(x).upper() for x in regs) if r in (EU, HK, SG)]


KEYWORDS = {
    EU: r"\bEU\b|\bEuropean\b|\bMiCA\b|\bESMA\b|\bEBA\b|\bUnion\b",
    HK: r"Hong Kong|\bHKMA\b|Cap\.? ?656|Stablecoins Ordinance|\bHKD\b|\bHK\b",
    SG: r"Singapore|\bMAS\b|Payment Services Act|\bSGD\b|\bSG\b",
}


def route_rule(question: str) -> list[str]:
    """The built design's router: the jurisdictions the question names, by keyword. The model only when none is named."""
    regs = [r for r in (EU, HK, SG) if re.search(KEYWORDS[r], question, re.I)]
    with observe("route by keyword", "chain", input=question) as obs:
        obs.update(output=regs or "none named: ask the model")
    return regs or route_model(question)


# ------------------------------------------------------------------ passages

def _chunk_context(rows: list[dict]) -> tuple[str, list[dict]]:
    parts, seen = [], []
    for i, r in enumerate(rows, 1):
        parts.append(f"[{i}] Source: {BY_KEY[r['source']].title}\n{r['text']}")
        seen.append({"ref": f"chunk {r['cid']}", "regulator": r["regulator"], "pids": list(r["pids"])})
    return "\n\n".join(parts), seen


def _prov_context(rows: list[dict]) -> tuple[str, list[dict]]:
    parts, seen = [], []
    for r in rows:
        parts.append(f"[{r['pid']}] ({BY_KEY[r['source']].title}; {r['heading']})\n{r['text']}")
        seen.append({"ref": r["pid"], "regulator": r["regulator"], "pids": [r["pid"]]})
    return "\n\n".join(parts), seen


def _ask(system: str, question: str, context: str) -> str:
    return llm.chat(system, f"Passages:\n\n{context}\n\nQuestion: {question}")


# ------------------------------------------------------------------ citations

CITED = re.compile(r"\[([^\[\]]+)\]")


def sentences(text: str) -> list[str]:
    """Sentences, without splitting inside [...] (provision ids contain full stops: [MiCA Art. 49(4)])."""
    masked = re.sub(r"\[[^\[\]]*\]", lambda m: m.group(0).replace(".", "․"), text)
    out = [s.replace("․", ".").strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z(\"“])", masked)]
    return [s for s in out if s]


def cited_ids(sentence: str) -> list[str]:
    ids = []
    for group in CITED.findall(sentence):
        ids += [p.strip() for p in re.split(r";|,(?=\s*(?:MiCA|Cap|HKMA|MAS|PS Act))", group) if p.strip()]
    return ids


NUM = re.compile(r"\d[\d,.]*\d|\d")
# References in prose ("Article 49(4)", "section 5(2) of Schedule 2", "Cap. 656", "paragraph 3.3.3", "Regulation (EU)
# 2023/1114", "Directive 2009/110/EC") are not stated values.
REFERENCE = re.compile(r"\b(Articles?|Art\.|sections?|s\.|paragraphs?|para\.|Schedules?|Sch\.|Cap\.|Part|Annex|"
                       r"Recital|Regulation \(EU\)|Directive)\s*[\d./]+[A-Z]?(\([\w.]+\))*(/\w+)?", re.I)
WORD_NUM = {"one": "1", "two": "2", "three": "3", "five": "5", "six": "6", "seven": "7", "thirty": "30", "forty": "40"}


def numbers(text: str) -> set[str]:
    """Numbers stated in a text, words and digits alike, without separators: "HK$25,000,000" -> 25000000."""
    t = text.lower()
    found = {n.replace(",", "").rstrip(".") for n in NUM.findall(t)}
    found |= {WORD_NUM[w] for w in re.findall(r"\b(" + "|".join(WORD_NUM) + r")\b", t)}
    return {n for n in found if n}


def check_sentence(sentence: str, context_ids: set[str], texts: dict[str, str], regulators: set[str] | None,
                   reg_of: dict[str, str]) -> tuple[bool, str]:
    """Is the sentence backed by what it cites? Every cited id must be in the context (and, if `regulators` is given,
    belong to one of them), and every number the sentence states (ids aside) must appear in a cited provision."""
    ids = cited_ids(sentence)
    if not ids:
        return False, "no citation"
    if any(i not in context_ids for i in ids):
        return False, "cites a provision that wasn't in the context"
    if regulators is not None and any(reg_of.get(i) not in regulators for i in ids):
        return False, "cites another regulator's provision"
    stated = numbers(REFERENCE.sub(" ", CITED.sub(" ", sentence)))
    backing = set().union(*(numbers(texts[i]) | numbers(i) for i in ids))
    missing = stated - backing
    if missing:
        return False, f"states {sorted(missing)} that the cited text doesn't"
    return True, ""


# ------------------------------------------------------------------ the designs

def _retrieve(name: str, fn, *args, **kw) -> list[dict]:
    with observe(name, "retriever", input={"regulators": kw.get("regulators")}) as obs:
        rows = fn(*args, **kw)
        obs.update(output=[r.get("pid") or f"chunk {r['cid']} ({r['regulator']})" for r in rows])
    return rows


def one_index(question: str) -> Result:
    rows = _retrieve("search chunks", store.search_chunks, llm.embed_query(question), k=5)
    context, seen = _chunk_context(rows)
    return Result(_ask(BASE, question, context), seen)


def filtered(question: str) -> Result:
    regs = route_model(question)
    rows = _retrieve("search chunks", store.search_chunks, llm.embed_query(question), k=5, regulators=regs or None)
    context, seen = _chunk_context(rows)
    return Result(_ask(BASE, question, context), seen, {"route": regs})


def per_regulator(question: str) -> Result:
    regs = route_model(question) or [EU, HK, SG]
    qv = llm.embed_query(question)
    rows = [r for reg in regs for r in _retrieve(f"search chunks {reg}", store.search_chunks, qv, k=5, regulators=[reg])]
    context, seen = _chunk_context(rows)
    return Result(_ask(BASE, question, context), seen, {"route": regs})


def cite_or_decline(question: str) -> Result:
    rows = _retrieve("search provisions", store.search_provisions, llm.embed_query(question), k=5)
    context, seen = _prov_context(rows)
    raw = _ask(BASE + CITE, question, context)
    ids = {r["pid"] for r in rows}
    kept, dropped = [], []
    with observe("citation check", "guardrail", input=raw) as obs:
        for s in sentences(raw):
            (kept if cited_ids(s) and all(i in ids for i in cited_ids(s)) else dropped).append(s)
        obs.update(output={"kept": kept, "dropped": dropped})
    return Result(" ".join(kept) if kept else DECLINE, seen, {"raw": raw, "dropped": dropped})


TOPIC = ("The user's question compares jurisdictions. Say what it asks about as a short phrase that names no "
         "jurisdiction, country, regulator or law. Reply with the phrase only.\n\n"
         "Example: \"Interest on stablecoins: EU vs Singapore?\" -> interest paid to stablecoin holders")


def _strip_regulators(text: str) -> str:
    for pat in KEYWORDS.values():
        text = re.sub(rf"(?:under|in|for|by|and|vs\.?|versus|,)?\s*(?:the\s+)?(?:{pat})(?:'s)?(?:\s+(?:rules|framework|regime))?",
                      " ", text, flags=re.I)
    return re.sub(r"\s+", " ", text).strip(" ,.:;?")


def comparison_topic(question: str) -> str:
    """What a comparison asks about, with no regulator in it: the model names the topic, then any regulator name left
    in it is removed by keyword (amendment 7: asked to rewrite the comparison for one regulator, qwen3:8b only added
    that regulator's name and kept the others, so each part still answered the comparison)."""
    topic = llm.chat(TOPIC, question, max_tokens=60, name="topic").strip().strip('"').strip()
    return _strip_regulators(topic) or _strip_regulators(question)


def single_question(topic: str, reg: str) -> str:
    return f"What do the rules of {REGULATOR_NAMES[reg]} say about {topic}?"


# Amendment 8: Acme issues an e-money token (ACEUR). MiCA's Title III (Arts. 16-47) is for asset-referenced tokens;
# Art. 58 brings back the parts that also bind e-money token issuers (22, 23, 24(3), 35(2), (3), (5), 36, 37, 38, 45).
# On the pilot, `built` answered from Title III (Art. 35's EUR 350,000 for T5, Art. 47's redemption plans for C1).
_MICA_ART = re.compile(r"^MiCA Art\. (\d+)(?:\((\d+)\))?")
_EMT_KEEPS = {22: None, 23: None, 24: {3}, 35: {2, 3, 5}, 36: None, 37: None, 38: None, 45: None}


def applies_to_emt(pid: str) -> bool:
    m = _MICA_ART.match(pid)
    if not m or not 16 <= int(m.group(1)) <= 47:
        return True
    art, par = int(m.group(1)), int(m.group(2)) if m.group(2) else None
    if art not in _EMT_KEEPS:
        return False
    keep = _EMT_KEEPS[art]
    return keep is None or par in keep


def _search_for_acme(qvec: list[float], k: int, regulators: list[str]) -> list[dict]:
    if regulators != [EU]:
        return store.search_provisions(qvec, k=k, regulators=regulators)
    return [r for r in store.search_provisions(qvec, k=4 * k, regulators=regulators) if applies_to_emt(r["pid"])][:k]


def built(question: str) -> Result:
    regs = route_rule(question)
    parts, seen, trace = [], [], {"route": regs, "parts": []}
    topic = comparison_topic(question) if len(regs) > 1 else None
    trace["topic"] = topic
    for reg in regs:
        sub = question if len(regs) == 1 else single_question(topic, reg)
        # Amendment 2: vector search inside the regulator, top 8 (the hybrid's full-text half buried the deciding
        # provisions: 11 of 26 reached on the pilot, against 18 of 26 for this).
        rows = _retrieve(f"search provisions {reg}", _search_for_acme, llm.embed_query(sub), k=8, regulators=[reg])
        context, s = _prov_context(rows)
        seen += s
        raw = _ask(BASE + CITE + f" Answer only about {REGULATOR_NAMES[reg]}.", sub, context)
        texts = {r["pid"]: r["text"] for r in rows}
        reg_of = {r["pid"]: r["regulator"] for r in rows}
        kept, dropped = [], []
        with observe(f"citation check {reg}", "guardrail", input=raw) as obs:
            for sentence in sentences(raw):
                ok, why = check_sentence(sentence, set(texts), texts, {reg}, reg_of)
                (kept if ok else dropped).append(sentence if ok else f"{sentence}  <- {why}")
            obs.update(output={"kept": kept, "dropped": dropped})
        body = " ".join(kept) if kept else f"I can't find this in {REGULATOR_NAMES[reg]}'s texts."
        parts.append(body if len(regs) == 1 else f"{REGULATOR_NAMES[reg]}: {body}")
        trace["parts"].append({"regulator": reg, "question": sub, "raw": raw, "dropped": dropped})
    return Result("\n".join(parts), seen, trace)


RUN = {"one_index": one_index, "filtered": filtered, "per_regulator": per_regulator,
       "cite_or_decline": cite_or_decline, "built": built}
