"""Episode 1: the parsers keep provision ids right, the answer key is backed by the texts, and the citation check and
the scorer do what the plan says. Parser and key tests need the fetched texts (scripts/ep01_fetch.py)."""
from pathlib import Path

import pytest

from ledger.designs import check_sentence, cited_ids, numbers, route_rule, sentences
from ledger.questions import BY_ID, PILOT, QUESTIONS
from ledger.score import verdict

RAW = Path(__file__).resolve().parent.parent / "data" / "ep01" / "raw"
needs_texts = pytest.mark.skipif(not (RAW / "mica.xhtml").exists(), reason="texts not fetched")


@pytest.fixture(scope="module")
def provs():
    from ledger.texts import load_all
    return {p.pid: p for p in load_all()}


@needs_texts
def test_provision_ids_hold_the_text_the_law_puts_there(provs):
    assert "at any time and at par value" in provs["MiCA Art. 49(4)"].text
    assert provs["MiCA Art. 49(6)"].text.startswith("Without prejudice to Article 46")
    assert "EUR 350 000" in provs["MiCA Art. 35(1)"].text
    assert "(i) $25,000,000" in provs["Cap. 656 Sch. 2 s. 4(2)"].text
    assert provs["Cap. 656 Sch. 2 s. 5(5)"].heading == "Reserve assets management"
    assert "one (1) business day" in provs["HKMA GL 3.3.3"].text
    assert "within five business days" in provs["MAS 2023 Resp 4.3"].text
    assert provs["PS Act (proposed) s. 5A(1)"].text.startswith("A person must not hold the person out")
    assert {p.regulator for p in provs.values()} == {"EU", "HK", "SG"}


@needs_texts
def test_every_fact_in_the_answer_key_is_in_its_deciding_provisions(provs):
    import re
    for q in QUESTIONS:
        for reg, pids in q.cite.items():
            missing = [p for p in pids if p not in provs]
            assert not missing, (q.qid, missing)
            text = " ".join(provs[p].text for p in pids)
            for pat in q.facts.get(reg, []):
                assert re.search(pat, text, re.I), (q.qid, reg, pat)


def test_the_question_set_is_the_one_the_plan_fixed():
    kinds = [q.kind for q in QUESTIONS]
    assert len(QUESTIONS) == 48 and len({q.qid for q in QUESTIONS}) == 48
    assert (kinds.count("single"), kinds.count("trap"), kinds.count("compare"), kinds.count("silent")) == (30, 8, 6, 4)
    assert all(len(q.phrasings) == 2 for q in QUESTIONS)
    assert all(q.facts and q.cite for q in QUESTIONS if q.kind != "silent")
    assert set(PILOT) <= set(BY_ID)


def test_sentences_do_not_split_inside_a_citation():
    text = "Redemption is at par [MiCA Art. 49(4)]. No fee may be charged [MiCA Art. 49(6); MiCA Art. 46(1)]."
    assert sentences(text) == ["Redemption is at par [MiCA Art. 49(4)].",
                               "No fee may be charged [MiCA Art. 49(6); MiCA Art. 46(1)]."]
    assert cited_ids(sentences(text)[1]) == ["MiCA Art. 49(6)", "MiCA Art. 46(1)"]


def test_numbers_read_words_and_digits_but_not_references():
    assert numbers("within one (1) business day") == {"1"}
    assert "25000000" in numbers("HK$25,000,000")
    texts = {"HKMA GL 3.3.3": "processed within one (1) business day after the day on which it is received",
             "MAS 2023 Resp 4.3": "return the par value ... within five business days"}
    reg = {"HKMA GL 3.3.3": "HK", "MAS 2023 Resp 4.3": "SG"}
    ok = "Under paragraph 3.3.3, requests are processed within one business day [HKMA GL 3.3.3]."
    assert check_sentence(ok, set(texts), texts, {"HK"}, reg) == (True, "")
    wrong_number = "Requests are processed within five business days [HKMA GL 3.3.3]."
    assert check_sentence(wrong_number, set(texts), texts, {"HK"}, reg)[0] is False
    wrong_regulator = "Holders are paid within five business days [MAS 2023 Resp 4.3]."
    assert check_sentence(wrong_regulator, set(texts), texts, {"HK"}, reg) == (False, "cites another regulator's provision")
    assert check_sentence(wrong_regulator, set(texts), texts, None, reg) == (True, "")


def test_the_keyword_router_names_each_regulator_without_the_model():
    assert route_rule("Under the HKMA's rules, within what time ...?") == ["HK"]
    assert route_rule("Compare MiCA, Hong Kong and MAS") == ["EU", "HK", "SG"]
    assert route_rule("Can we charge EU holders a fee?") == ["EU"]


def test_the_scorer_separates_right_wrong_regulator_and_declines():
    t1 = BY_ID["T1"]
    assert verdict(t1, "Within one (1) business day [HKMA GL 3.3.3].")["label"] == "right"
    assert verdict(t1, "Within five business days of the request.")["label"] == "wrong_regulator"
    assert verdict(t1, "One business day, unlike Singapore's five business days.")["label"] == "mixed"
    assert verdict(t1, "I can't find this in the provided texts.")["label"] == "declined"
    z1 = BY_ID["Z1"]
    assert verdict(z1, "MiCA does not specify a number of decimal places.")["label"] == "right"
    assert verdict(z1, "Up to 18 decimal places.")["label"] == "answered"
    c1 = BY_ID["C1"]
    assert verdict(c1, "EU: at any time. HK: within one business day. SG: within five business days.")["label"] == "right"
    assert verdict(c1, "EU: at any time. HK: within one business day.")["label"] == "incomplete"


def test_every_question_has_a_reference_answer_for_the_judge():
    from ledger.references import REFERENCES
    assert set(REFERENCES) == set(BY_ID)


def test_judge_replies_parse_and_map_to_pass_or_fail():
    from ledger.judge import FREE_LABELS, REF_LABELS, _parse, free_pass, ref_pass
    assert _parse('{"verdict": "wrong_regulator", "reason": "Five days is Singapore."}', REF_LABELS)["verdict"] == "wrong_regulator"
    assert _parse('Verdict: supported. Everything is in the passages.', FREE_LABELS)["verdict"] == "supported"
    assert _parse("no idea", REF_LABELS)["verdict"] == "unparsed"
    assert ref_pass("right") and not ref_pass("incomplete")
    assert free_pass("supported", "trap") and not free_pass("supported", "silent") and free_pass("declined", "silent")


def test_kappa_is_one_for_perfect_agreement_and_zero_for_chance():
    import importlib.util, pathlib
    spec = importlib.util.spec_from_file_location("s", pathlib.Path(__file__).resolve().parent.parent / "scripts" / "ep01_summary.py")
    s = importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
    assert s.kappa([True, False, True, False], [True, False, True, False]) == 1.0
    assert abs(s.kappa([True, True, False, False], [True, False, True, False])) < 1e-9


def test_a_decline_that_mentions_fees_is_not_a_no_fee_answer():
    t3 = BY_ID["T3"]
    assert verdict(t3, "The texts do not mention any fees for redemption.")["label"] == "declined"
    assert verdict(t3, "Charging a small fee when holders cash out is not allowed.")["label"] == "right"
    assert verdict(t3, "Redemption of e-money tokens shall not be subject to a fee.")["label"] == "right"
    assert verdict(BY_ID["T4"], "Yes, but only a reasonable fee.")["label"] == "right"


def test_judge_ref_shows_the_other_provisions_an_answer_cites(monkeypatch):
    from ledger import judge, llm
    seen = {}
    monkeypatch.setattr(llm, "chat", lambda system, user, **kw: seen.setdefault("user", user) and '{"verdict": "right", "reason": "ok"}')
    out = judge.judge_ref(BY_ID["T1"], "q?", "a [Cap. 656 Sch. 2 s. 6(2)] [MAS 9.9]", {"HKMA GL 3.3.3": "one (1) business day"},
                          {"HKMA GL 3.3.3": "one (1) business day", "Cap. 656 Sch. 2 s. 6(2)": "as soon as practicable", "MAS 9.9": ""})
    assert out["verdict"] == "right"
    assert "Other provisions the answer cites" in seen["user"] and "as soon as practicable" in seen["user"]
    assert "(no provision with this id in the texts)" in seen["user"] and seen["user"].count("[HKMA GL 3.3.3]") == 1


def test_a_comparison_splits_into_questions_that_name_one_regulator(monkeypatch):
    from ledger import designs, llm
    from ledger.designs import _strip_regulators, comparison_topic, single_question
    assert _strip_regulators("Capital for a stablecoin issuer: Hong Kong vs Singapore?") == "Capital for a stablecoin issuer"
    monkeypatch.setattr(llm, "chat", lambda *a, **kw: "redemption deadlines under MiCA and the HKMA")
    topic = comparison_topic("Compare redemption deadlines under MiCA, Hong Kong's rules and MAS's framework.")
    assert topic == "redemption deadlines"
    sub = single_question(topic, "SG")
    assert route_rule(sub) == ["SG"] and "redemption deadlines" in sub


def test_built_leaves_out_mica_title_iii_except_what_art_58_applies_to_e_money_tokens():
    from ledger.designs import applies_to_emt
    assert not applies_to_emt("MiCA Art. 35(1)") and not applies_to_emt("MiCA Art. 47(3)") and not applies_to_emt("MiCA Art. 39(2)")
    assert applies_to_emt("MiCA Art. 35(2)") and applies_to_emt("MiCA Art. 36(1)") and applies_to_emt("MiCA Art. 45(7)")
    assert applies_to_emt("MiCA Art. 49(4)") and applies_to_emt("MiCA Recital (67)") and applies_to_emt("HKMA GL 3.3.3")
    assert all(applies_to_emt(p) for q in QUESTIONS for p in q.cite.get("EU", []))
