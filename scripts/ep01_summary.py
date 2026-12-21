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


def summarise(run: Path) -> str:
    rows = load(run)
    designs = [d for d in DESIGNS if any(r["design"] == d for r in rows)]
    by = defaultdict(list)
    for r in rows:
        by[r["design"]].append(r)
    out = [f"# Episode 1 results: `{run.relative_to(ROOT)}`", "",
           f"{len(rows)} answers; {sum(r['reviewed'] for r in rows)} read by hand and relabelled where my reading "
           f"differs (`review.jsonl`); {sum(r['label'] != r['code_label'] for r in rows)} labels changed by that reading.", "",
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
    errors = [r for r in rows if r["label"] == "error"]
    if errors:
        out += ["", f"## Errors ({len(errors)})", ""] + [f"- {r['design']} {r['qid']} p{r['phrasing']}: {r['error']}" for r in errors]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    run = (ROOT / sys.argv[1]).resolve()
    text = summarise(run)
    (run / "summary.md").write_text(text)
    print(text)
