"""The BeyondLedger site: the series, the company, and every episode's question, designs, sources and results.

    uv run --group web python -m web      # http://localhost:8096
"""
from __future__ import annotations

import re
from pathlib import Path

import markdown
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from web.episodes import ACT_NAMES, BY_N, COMPANY, EPISODES, RESULTS, RULES, STATUS_NAMES, readme_section, result_files

STATIC = Path(__file__).resolve().parent / "static"
REPO = "https://github.com/metemertkan/BeyondLedger/tree/main/"

app = FastAPI(title="BeyondLedger")
app.mount("/static", StaticFiles(directory=STATIC), name="static")

CARD_KEYS = ("n", "status", "question", "title", "team", "scale", "why", "facts")


def _episode(n: int) -> dict:
    ep = BY_N.get(n)
    if ep is None:
        raise HTTPException(404, "no such episode")
    return ep


def _html(text: str) -> str:
    """Markdown to HTML. Links into results/ open in the site's viewer; other relative links go to GitHub."""
    html = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])

    def link(m: re.Match) -> str:
        href = m.group(1)
        if href.startswith(("http://", "https://", "#", "mailto:")):
            return f'href="{href}" target="_blank" rel="noopener"' if href.startswith("http") else m.group(0)
        path = href.lstrip("./")
        if path.startswith("results/") and path.endswith(".md"):
            return f'href="#" data-result="{path.removeprefix("results/")}"'
        return f'href="{REPO}{path}" target="_blank" rel="noopener"'

    html = re.sub(r'href="([^"]*)"', link, html)
    return html.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


@app.get("/api/health")
def health():
    return {"ok": True}


@app.get("/api/series")
def series():
    return {"company": COMPANY, "rules": RULES, "acts": ACT_NAMES, "statuses": STATUS_NAMES,
            "episodes": [{k: ep[k] for k in CARD_KEYS} for ep in EPISODES]}


@app.get("/api/episodes/{n}")
def episode(n: int):
    ep = _episode(n)
    return {**ep, "acts": ACT_NAMES, "statuses": STATUS_NAMES, "files": result_files(n),
            "code_links": [REPO + c for c in ep["code"]], "has_writeup": bool(readme_section(n))}


@app.get("/api/episodes/{n}/writeup")
def writeup(n: int):
    _episode(n)
    return {"html": _html(readme_section(n))}


@app.get("/api/episodes/{n}/file")
def result_file(n: int, path: str):
    """One of the episode's result files, as HTML. Only files the episode lists can be read."""
    _episode(n)
    if path not in result_files(n):
        raise HTTPException(404, "no such result file")
    return {"path": path, "html": _html((RESULTS / path).read_text(encoding="utf-8"))}
