"""Episode 1's evals in Langfuse: the questions as a dataset, each design as an experiment run, the scorer as
evaluators.

- Dataset `ep01-three-regulators`: 96 items (48 questions x 2 phrasings). Input: the question. Expected output: the
  answer key (facts per regulator, deciding provisions, other regulators' values).
- Experiment run per design (`pilot · built`, `full · one_index`, ...): every answer traced (routing, embedding,
  retrieval, each model call with its tokens, the citation check).
- Item evaluators: `label` (right, wrong_regulator, ...), `right`, `wrong_regulator`, `declined`, `deciding_reached`,
  `other_regulator_passages`, and for designs with ids `citations_backed`. Run evaluators: the rates per run.
- My reading of every answer goes in as a `reviewer` score on the same trace (scripts/ep01_review.py).
"""
from __future__ import annotations

from langfuse.experiment import Evaluation

from ledger.questions import BY_ID, QUESTIONS, Q
from ledger.score import citations, retrieval, verdict

DATASET = "ep01-three-regulators"


def expected(q: Q) -> dict:
    return {"kind": q.kind, "regulators": q.regulators, "facts": q.facts, "deciding_provisions": q.cite,
            "wrong_values": [{"pattern": p, "belongs_to": b} for p, b in q.wrong], "note": q.note}


def item_id(qid: str, phrasing: int) -> str:
    return f"ep01-{qid}-p{phrasing}"


def sync_dataset(lf) -> None:
    """Create or update the dataset and its 96 items (ids are fixed, so this is idempotent)."""
    lf.create_dataset(name=DATASET, description="Beyond the Ledger, Episode 1: 48 compliance questions over MiCA, "
                      "Hong Kong's Cap. 656 and MAS's stablecoin framework, two phrasings each, with the answer key.",
                      metadata={"episode": 1, "series": "Beyond the Ledger"})
    for q in QUESTIONS:
        for i, phrasing in enumerate(q.phrasings):
            lf.create_dataset_item(dataset_name=DATASET, id=item_id(q.qid, i), input={"question": phrasing},
                                   expected_output=expected(q),
                                   metadata={"qid": q.qid, "kind": q.kind, "phrasing": i, "regulators": q.regulators})


def evaluators(texts: dict[str, str], reg_of: dict[str, str]) -> list:
    def answer_label(*, output, metadata, **_):
        v = verdict(BY_ID[metadata["qid"]], output["answer"])
        comment = f"wrong values: {v['wrong']}" if v["wrong"] else None
        return [Evaluation(name="label", value=v["label"], data_type="CATEGORICAL", comment=comment),
                Evaluation(name="right", value=v["label"] == "right", data_type="BOOLEAN"),
                Evaluation(name="wrong_regulator", value=v["label"] == "wrong_regulator", data_type="BOOLEAN"),
                Evaluation(name="declined", value=bool(v["declined"]), data_type="BOOLEAN")]

    def retrieval_check(*, output, metadata, **_):
        r = retrieval(BY_ID[metadata["qid"]], output["passages"])
        out = [Evaluation(name="other_regulator_passages", value=r["other_regulator_passages"], data_type="NUMERIC")]
        if r["reached"]:
            out.append(Evaluation(name="deciding_reached", value=sum(r["reached"].values()) / len(r["reached"]),
                                  data_type="NUMERIC", comment=str(r["reached"])))
        return out

    def citation_check(*, output, metadata, **_):
        if output["design"] not in ("cite_or_decline", "built"):
            return []
        c = citations(output["answer"], output["passages"], texts, reg_of, BY_ID[metadata["qid"]])
        if not c["cited_sentences"]:
            return []
        return [Evaluation(name="citations_backed", value=c["backed"] / c["cited_sentences"], data_type="NUMERIC",
                           comment=f"{c['backed']}/{c['cited_sentences']} sentences; {c['other_regulator_cited']} cite another regulator")]

    return [answer_label, retrieval_check, citation_check]


def run_summary(*, item_results, **_):
    """Run-level: share right, wrong-regulator answers, declines on silent questions."""
    labels = []
    for r in item_results:
        for e in r.evaluations or []:
            if e.name == "label":
                labels.append((r.item.metadata["kind"] if hasattr(r.item, "metadata") else r.item["metadata"]["kind"], e.value))
    if not labels:
        return []
    n = len(labels)
    answerable = [l for k, l in labels if k != "silent"]
    silent = [l for k, l in labels if k == "silent"]
    out = [Evaluation(name="right_rate", value=sum(l == "right" for _, l in labels) / n, data_type="NUMERIC"),
           Evaluation(name="wrong_regulator_count", value=sum(l == "wrong_regulator" for _, l in labels), data_type="NUMERIC")]
    if answerable:
        out.append(Evaluation(name="right_rate_answerable", value=sum(l == "right" for l in answerable) / len(answerable), data_type="NUMERIC"))
    if silent:
        out.append(Evaluation(name="silent_declined_rate", value=sum(l == "right" for l in silent) / len(silent), data_type="NUMERIC"))
    return out
