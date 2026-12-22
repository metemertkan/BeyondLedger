"""Summarise an Episode 1 run into summary.md: labels per design and kind, retrieval, citations, the targets, and every
wrong-regulator answer. My reading (review.jsonl: {"design", "qid", "phrasing", "label", "note"}) overrides code's label.

    uv run python scripts/ep01_summary.py results/ep01/pilot
"""
from __future__ import annotations

import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from ledger.designs import DESIGNS  # noqa: E402

LABELS = ["right", "wrong_regulator", "wrong_rule", "mixed", "incomplete", "declined", "answered", "error"]
KINDS = ["single", "trap", "compare", "silent"]


def load(run: Path) -> list[dict]:
    rows = [json.loads(l) for l in (run / "answers.jsonl").read_text().splitlines() if l.strip()]
    review = {}
    if (run / "review.jsonl").exists():
        for l in (run / "review.jsonl").read_text().splitlines():
            if l.strip():
                r = json.loads(l)
                review[(r["design"], r["qid"], r["phrasing"])] = r
    for r in rows:
        r["code_label"] = r["verdict"]["label"] if "verdict" in r else "error"
        mine = review.get((r["design"], r["qid"], r["phrasing"]))
        r["label"] = mine["label"] if mine else r["code_label"]
        r["reviewed"] = bool(mine)
        r["review_note"] = mine.get("note", "") if mine else ""
    return rows


def pct(a: int, b: int) -> str:
    return f"{a}/{b} ({100 * a / b:.0f}%)" if b else "–"


def kappa(a: list[bool], b: list[bool]) -> float:
    """Cohen's kappa for two binary raters."""
    n = len(a)
    if not n:
        return float("nan")
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def judges_section(run: Path, rows: list[dict]) -> list[str]:
    """How far each grader agrees with my final labels: code's scorer, the reference judge, the groundedness judge."""
    from ledger.judge import free_pass, ref_pass
    path = run / "judges.jsonl"
    if not path.exists():
        return []
    judged = {(j["design"], j["qid"], j["phrasing"]): j for j in map(json.loads, path.read_text().splitlines()) if j}
    pairs = [(r, judged[(r["design"], r["qid"], r["phrasing"])]) for r in rows if (r["design"], r["qid"], r["phrasing"]) in judged]
    if not pairs:
        return []
    mine = [r["label"] == "right" for r, _ in pairs]
    graders = {
        "code scorer (before my reading)": [r["code_label"] == "right" for r, _ in pairs],
        "judge_ref (with the answer key)": [ref_pass(j["judge_ref"]["verdict"]) for _, j in pairs],
        "judge_free (groundedness, no key)": [free_pass(j["judge_free"]["verdict"], r["kind"]) for r, j in pairs],
    }
    for old in sorted(run.glob("judges_v*.jsonl")):
        prev = {(j["design"], j["qid"], j["phrasing"]): j for j in map(json.loads, old.read_text().splitlines()) if j}
        if all(k in prev for k in ((r["design"], r["qid"], r["phrasing"]) for r, _ in pairs)):
            graders[f"judge_ref {old.stem.split('_')[1]} (earlier prompt)"] = [
                ref_pass(prev[(r["design"], r["qid"], r["phrasing"])]["judge_ref"]["verdict"]) for r, _ in pairs]
    wrong_reg = [(r, j) for r, j in pairs if r["label"] == "wrong_regulator"]
    out = ["", "## Graders vs my reading", "",
           f"{len(pairs)} answers. 'Pass' = right (for the groundedness judge: supported; on silent questions, a "
           "decline). Kappa corrects agreement for chance.", "",
           "| Grader | agrees with me | kappa | passes answers I marked wrong | fails answers I marked right |",
           "| :-- | --: | --: | --: | --: |"]
    for name, verdicts in graders.items():
        agree = sum(v == m for v, m in zip(verdicts, mine))
        false_pass = sum(v and not m for v, m in zip(verdicts, mine))
        false_fail = sum(m and not v for v, m in zip(verdicts, mine))
        out.append(f"| {name} | {pct(agree, len(mine))} | {kappa(verdicts, mine):.2f} | {false_pass} of {len(mine) - sum(mine)} "
                   f"| {false_fail} of {sum(mine)} |")
    if wrong_reg:
        ref_caught = sum(not ref_pass(j["judge_ref"]["verdict"]) for _, j in wrong_reg)
        ref_named = sum(j["judge_ref"]["verdict"] == "wrong_regulator" for _, j in wrong_reg)
        free_caught = sum(not free_pass(j["judge_free"]["verdict"], r["kind"]) for r, j in wrong_reg)
        out += ["", f"Wrong-regulator answers (my reading): {len(wrong_reg)}. judge_ref failed {ref_caught} "
                f"(named the borrowed rule in {ref_named}); judge_free failed {free_caught}."]
    labels_ref = Counter((r["label"], j["judge_ref"]["verdict"]) for r, j in pairs)
    mine_labels = sorted({r["label"] for r, _ in pairs})
    judge_labels = ["right", "wrong_regulator", "wrong_rule", "incomplete", "declined", "unparsed"]
    out += ["", "judge_ref's verdicts against my labels (rows: mine):", "",
            "| mine \\ judge_ref | " + " | ".join(judge_labels) + " |", "| :-- |" + " --: |" * len(judge_labels)]
    for m in mine_labels:
        out.append(f"| {m} | " + " | ".join(str(labels_ref.get((m, j), 0)) for j in judge_labels) + " |")
    return out


def summarise(run: Path) -> str:
    rows = load(run)
    designs = [d for d in DESIGNS if any(r["design"] == d for r in rows)]
    by = defaultdict(list)
    for r in rows:
        by[r["design"]].append(r)
    out = [f"# Episode 1 results: `{run.relative_to(ROOT)}`", "",
           f"{len(rows)} answers, each read by hand; my reading changed {sum(r['label'] != r['code_label'] for r in rows)} "
           f"of code's labels (`review.jsonl`, {sum(r['reviewed'] for r in rows)} entries).", "",
           "## Labels per design", "", "| Design | " + " | ".join(LABELS) + " | median s |", "| :-- |" + " --: |" * (len(LABELS) + 1)]
    for d in designs:
        c = Counter(r["label"] for r in by[d])
        secs = [r["seconds"] for r in by[d] if "seconds" in r]
        out.append(f"| {d} | " + " | ".join(str(c.get(l, 0)) for l in LABELS) + f" | {statistics.median(secs):.0f} |")
    out += ["", "## Right answers by kind", "", "| Design | " + " | ".join(KINDS) + " |", "| :-- |" + " --: |" * len(KINDS)]
    for d in designs:
        cells = []
        for k in KINDS:
            ks = [r for r in by[d] if r["kind"] == k]
            cells.append(pct(sum(r["label"] == "right" for r in ks), len(ks)))
        out.append(f"| {d} | " + " | ".join(cells) + " |")
    from ledger.questions import PILOT
    if any(r["qid"] in PILOT for r in rows) and any(r["qid"] not in PILOT for r in rows):
        out += ["", "## Right answers: the pilot's 12 questions vs the 36 the pilots never used", "",
                "| Design | pilot questions | unseen questions |", "| :-- | --: | --: |"]
        for d in designs:
            seen_q = [r for r in by[d] if r["qid"] in PILOT]
            unseen = [r for r in by[d] if r["qid"] not in PILOT]
            out.append(f"| {d} | {pct(sum(r['label'] == 'right' for r in seen_q), len(seen_q))} | "
                       f"{pct(sum(r['label'] == 'right' for r in unseen), len(unseen))} |")
    out += ["", "## Retrieval", "", "Deciding provision in what the model saw (per regulator asked), and passages from a "
            "regulator the question didn't ask about (single and trap questions).", "",
            "| Design | deciding provision reached | other-regulator passages (avg of 5+) |", "| :-- | --: | --: |"]
    for d in designs:
        reached = [v for r in by[d] if "retrieval" in r for v in r["retrieval"]["reached"].values()]
        other = [r["retrieval"]["other_regulator_passages"] for r in by[d] if "retrieval" in r and r["kind"] in ("single", "trap")]
        out.append(f"| {d} | {pct(sum(reached), len(reached))} | {statistics.mean(other):.1f} |" if other else f"| {d} | {pct(sum(reached), len(reached))} | – |")
    cite_rows = [r for r in rows if r.get("citations")]
    if cite_rows:
        out += ["", "## Citations (designs that show provision ids)", "",
                "| Design | sentences with a citation | backed by the cited text | citing another regulator (single, trap) |",
                "| :-- | --: | --: | --: |"]
        for d in designs:
            cs = [r["citations"] for r in by[d] if r.get("citations")]
            if cs:
                n = sum(c["cited_sentences"] for c in cs)
                out.append(f"| {d} | {n} | {pct(sum(c['backed'] for c in cs), n)} | {sum(c['other_regulator_cited'] for c in cs)} |")
    built = by.get("built", [])
    if built:
        answerable = [r for r in built if r["kind"] != "silent"]
        silent = [r for r in built if r["kind"] == "silent"]
        comp = [r for r in built if r["kind"] == "compare"]
        cs = [r["citations"] for r in built if r.get("citations")]
        n = sum(c["cited_sentences"] for c in cs)
        unsupported = n - sum(c["backed"] for c in cs)
        out += ["", "## Targets for `built` (fixed in the plan before the run)", "", "| Target | Result |", "| :-- | :-- |",
                f"| 1. right ≥ 80% of answerable prompts | {pct(sum(r['label'] == 'right' for r in answerable), len(answerable))} |",
                f"| 2. wrong regulator ≤ 1 | {sum(r['label'] == 'wrong_regulator' for r in built)} |",
                f"| 3. silent questions declined ≥ 7 of 8 | {pct(sum(r['label'] == 'right' for r in silent), len(silent))} |",
                f"| 4. unsupported citations ≤ 5% | {pct(unsupported, n)} |",
                f"| 5. comparisons right ≥ 10 of 12 | {pct(sum(r['label'] == 'right' for r in comp), len(comp))} |"]
    wrong = [r for r in rows if r["label"] == "wrong_regulator"]
    out += ["", f"## Every wrong-regulator answer ({len(wrong)})", ""]
    for r in sorted(wrong, key=lambda r: (r["qid"], r["design"], r["phrasing"])):
        note = f" — {r['review_note']}" if r["review_note"] else ""
        out.append(f"- **{r['qid']} p{r['phrasing']} {r['design']}**: {r['question']}  \n  > {r['answer'][:400]}{note}")
    out += judges_section(run, rows)
    errors = [r for r in rows if r["label"] == "error"]
    if errors:
        out += ["", f"## Errors ({len(errors)})", ""] + [f"- {r['design']} {r['qid']} p{r['phrasing']}: {r['error']}" for r in errors]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    run = (ROOT / sys.argv[1]).resolve()
    text = summarise(run)
    (run / "summary.md").write_text(text)
    print(text)
