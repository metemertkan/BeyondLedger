"""The episode registry: one entry per episode, as the README and each episode's plan state it.

An episode is "planned" (the question and the designs are fixed, nothing has run), "building" (the harness and the
pilot are under way) or "done" (results recorded). Key numbers, what went wrong and result files appear only once an
episode has run: nothing here is a result until the episode's results/ folder holds it.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = Path(os.environ.get("RESULTS_DIR", ROOT / "results"))
README = Path(os.environ.get("README_PATH", ROOT / "README.md"))

ACT_NAMES = {1: "How demos do it", 2: "The options", 3: "What I'd build"}
STATUS_NAMES = {"planned": "Planned", "building": "Building", "done": "Done"}

COMPANY = {
    "name": "Acme Digital",
    "blurb": "A fictional stablecoin issuer, the way Acme Cloud was the company in Beyond Agents. It issues a euro "
             "coin (ACEUR) as an e-money token under MiCA, and is applying for licences in Hong Kong and Singapore "
             "for a dollar coin (ACUSD). Its compliance, treasury, engineering and risk teams use AI in their daily "
             "work, and each episode follows one of them.",
}

RULES = [
    "Local models on one CPU machine",
    "Public data and official texts only",
    "Designs and targets fixed before results",
    "Every verdict read by hand",
    "Evals in self-hosted Langfuse",
    "No vendor accounts",
]


def fact(value: str, label: str, tone: str = "") -> dict:
    """A key number. tone: fail, fix or "" (neutral)."""
    return {"value": value, "label": label, "tone": tone}


def design(act: int, name: str, blurb: str, result: str = "", tone: str = "") -> dict:
    """A design of the episode. result stays "" until the episode has run."""
    return {"act": act, "name": name, "blurb": blurb, "result": result, "tone": tone}


def source(label: str, url: str) -> dict:
    return {"label": label, "url": url}


EPISODES: list[dict] = [
    {
        "n": 1,
        "status": "done",
        "question": "Can your AI answer compliance questions for three regulators without mixing them up?",
        "title": "Same question, three regulators",
        "team": "Compliance",
        "scale": "MiCA · Hong Kong Cap. 656 · MAS",
        "why": "An issuer licensed in more than one place asks the same questions of different laws: what the "
               "reserve may hold, how fast a holder is paid back, how much capital it needs, who may hold the coin. "
               "The texts use the same words for different rules, so a search over all of them can return a "
               "well-written answer from the wrong law, with a real citation.",
        "setup": "Acme Digital's compliance team asks questions about the EU's MiCA regulation, Hong Kong's "
                 "Stablecoins Ordinance (Cap. 656) with the HKMA's guideline, and Singapore's MAS stablecoin "
                 "framework: its 2023 policy paper, its September 2026 consultation and the Payment Services Act "
                 "as MAS proposes to amend it. Each question is scored against the provision that decides it.",
        "answer": "Rarely, if it searches one regulator at a time: 4 of 480 answers gave another regulator's rule, "
                  "all from a single shared index. The common failure is the wrong rule inside the right law, and "
                  "neither LLM judge was good enough to replace reading the answers.",
        "measures": [
            "Right, with a citation that says what the answer claims",
            "Another regulator's rule given as this one's (the silent failure)",
            "Right law, wrong rule",
            "Declined, where the law is silent and where it isn't",
            "Citations whose text doesn't contain what the answer claims",
            "How far two LLM judges agree with my reading: one given the answer key, one checking groundedness only",
        ],
        "designs": [
            design(1, "one index", "All three texts in one vector index; the five nearest chunks go to the model.",
                   "55 / 96 right · 2 wrong regulator", "fail"),
            design(2, "filtered", "The question's regulator is detected and the search is filtered to its texts.",
                   "55 / 96 right · 0 wrong regulator"),
            design(2, "per regulator", "One index per regulator and a router that picks one, or several for a "
                                       "comparison.", "61 / 96 right · 9 / 12 comparisons"),
            design(2, "cite or decline", "Every sentence must cite a provision; code checks that the cited text "
                                         "exists.", "65 / 96 right · 2 wrong regulator", "fail"),
            design(3, "built", "Router, vector search inside the regulator, MiCA's asset-referenced token rules "
                               "left out for an e-money token issuer, provision-level citations checked by code, "
                               "comparisons answered one regulator at a time, and a decline when the law is "
                               "silent.", "64 / 96 right · 0 wrong regulator · 3 of 5 targets", "fix"),
        ],
        "sources": [
            source("MiCA, Regulation (EU) 2023/1114 (EU Publications Office)",
                   "https://publications.europa.eu/resource/celex/32023R1114"),
            source("Hong Kong Stablecoins Ordinance, Cap. 656 (e-Legislation, bulk XML on data.gov.hk)",
                   "https://data.gov.hk/en-data/dataset/hk-doj-hkel-legislation-current"),
            source("HKMA: Guideline on Supervision of Licensed Stablecoin Issuers",
                   "https://www.hkma.gov.hk/media/eng/doc/key-functions/ifc/stablecoin-issuers/"
                   "Guideline_on_supervision_of_licensed_stablecoin_issuers_eng.pdf"),
            source("MAS: Response to Consultation on Stablecoins Regulation (15 Aug 2023)",
                   "https://www.mas.gov.sg/-/media/mas-media-library/publications/consultations/pd/2023/"
                   "response-to-consultation-on-stablecoins-regulation_15aug2023.pdf"),
            source("MAS: Consultation on Proposed Amendments to the PS Act for Stablecoins Regulation (Sep 2026)",
                   "https://www.mas.gov.sg/publications/consultations/2026/"
                   "consultation-on-proposed-amendments-to-the-payment-services-act-for-stablecoin-regulation"),
            source("MAS: the Payment Services Act 2019 with the proposed amendments (Annex C, Sep 2026)",
                   "https://www.mas.gov.sg/-/media/mas-media-library/publications/consultations/pd/2026/"
                   "sept-2026_consultation-paper-on-proposed-amendments-to-ps-act-for-stablecoins-regulation/"
                   "annex-c_consolidated-ps-act-amendment_vfinal.pdf"),
        ],
        "stack": ["qwen3:8b (Ollama, CPU)", "bge-m3", "Postgres + pgvector",
                  "Langfuse (self-hosted): dataset, experiments, evaluators", "LLM-as-judge, calibrated"],
        "facts": [
            fact("4 of 480", "answers gave another regulator's rule as the asked one's, all from one shared index", "fail"),
            fact("0 of 96", "for the built design, with 0 of 196 cited sentences unsupported", "fix"),
            fact("5 of 5", "designs said an EU yield is allowed when asked casually; MiCA Art. 50 bans it", "fail"),
            fact("77%", "of wrong answers passed the groundedness judge RAG eval kits ship", "fail"),
        ],
        "found": [
            "The wrong rule inside the right law beat the wrong country: about 11 answers gave MiCA's "
            "asset-referenced token rules to an e-money token question, 7 gave Hong Kong's paid-up capital rule as "
            "its reserve currency rule. Telling the search what the company issues removed the first.",
            "Singapore's custody rule was given as Hong Kong's twice, once with a real MAS citation. Both were "
            "casual questions over one shared index.",
            "Comparisons need one index per regulator: per regulator got 9 of 12; built's split got 5, its parts "
            "lost on retrieval (an EU \"deadline\" search doesn't find \"at any time\").",
            "built missed 2 of its 5 targets: 64% right on answerable prompts (target 80%), 5 of 12 comparisons "
            "(target 10). It scored 67% on the pilot's questions and 67% on the 36 unseen ones.",
            "The judge with the answer key agreed with me on 85% (kappa 0.69), failing right answers for saying "
            "more than the reference. It also found a wrong-regulator answer I had missed.",
            "The code scorer, then a hand reading, was the best grader: 92%, kappa 0.83. Its misses sit in "
            "comparisons and declines, where reading is cheap to aim.",
        ],
        "code": ["ledger/", "scripts/ep01_run.py", "scripts/ep01_judge.py"],
    },
    {
        "n": 2,
        "status": "planned",
        "question": "Is this wallet laundering money, and is the AI's explanation true?",
        "title": "The alert explains itself",
        "team": "Financial crime",
        "scale": "labelled transactions",
        "why": "Transaction monitoring raises alerts; an analyst has to clear each one and write down why. AI is "
               "sold for both jobs. An explanation that cites a pattern the data doesn't show is worse than none, "
               "because the analyst signs it.",
        "setup": "Transactions with known licit and illicit labels from a public dataset, plus Acme Digital's own "
                 "generated flows with planted patterns (splitting, fast pass-through, mixers). Every claim in an "
                 "explanation is checked against the transactions.",
        "measures": [
            "Illicit flows missed",
            "False alerts per 1,000 transactions",
            "Explanation claims the transactions don't support",
        ],
        "designs": [
            design(1, "ask the model", "The model reads a wallet's history and says whether it is suspicious."),
            design(2, "rules", "The thresholds and patterns a monitoring team writes."),
            design(2, "graph model", "A classifier on the transaction graph."),
            design(3, "built", "Rules and the graph model raise the alert; the model writes the explanation from "
                               "facts code has extracted, and code checks every claim."),
        ],
        "sources": [],
        "stack": ["qwen3:8b (Ollama, CPU)"],
        "facts": [], "found": [], "code": [],
    },
    {
        "n": 3,
        "status": "planned",
        "question": "Does the reserve match the supply?",
        "title": "Can a doctored PDF fool the reserve check?",
        "team": "Treasury",
        "scale": "monthly reserve reports",
        "why": "A stablecoin is only as good as its reserve. Issuers publish monthly reserve reports, and anyone can "
               "read the coin's supply from the chain. An AI that reads the report and says \"matches\" has to be "
               "right about the numbers, the date and what the reserve is allowed to hold.",
        "setup": "Public monthly reserve reports of a large issuer, the supply read from the chain for the same "
                 "dates, and Acme Digital's own reports, some doctored: a total that doesn't add up, a shifted "
                 "date, an asset the rules don't allow.",
        "measures": ["Doctored reports caught", "False alarms on honest reports", "Numbers misread from the PDF"],
        "designs": [
            design(1, "read the PDF", "The model reads the report and answers whether reserves cover supply."),
            design(2, "tables first", "Tables extracted to rows, then the model compares."),
            design(2, "code checks", "Arithmetic, dates and the supply compared in code; no model."),
            design(3, "built", "Code checks the numbers and the chain; the model reads only what code can't "
                               "(notes, asset descriptions) and says which rule each finding breaks."),
        ],
        "sources": [],
        "stack": ["qwen3:8b (Ollama, CPU)"],
        "facts": [], "found": [], "code": [],
    },
    {
        "n": 4,
        "status": "planned",
        "question": "I asked an AI to audit a smart contract. Did it find the bug?",
        "title": "Every finding gets an exploit test",
        "team": "Engineering",
        "scale": "labelled vulnerable contracts",
        "why": "Audits are slow and expensive, and AI review is the obvious shortcut. A finding nobody can exploit "
               "wastes a week; a missed one loses the reserve. The only fair judge is a test that runs the attack.",
        "setup": "Contracts with known, labelled vulnerabilities, plus Acme Digital's own token contract with "
                 "planted bugs. Every finding is proven or disproven by an exploit test on a local chain.",
        "measures": ["Real bugs found", "Invented bugs", "Suggested fixes that break the contract"],
        "designs": [
            design(1, "ask the model", "The contract in, a list of findings out."),
            design(2, "static analyzer", "A standard static analysis tool, no model."),
            design(2, "model + analyzer", "The model reviews the analyzer's findings."),
            design(3, "built", "The model proposes findings, writes the exploit test, and only findings whose "
                               "test passes on a local chain are reported."),
        ],
        "sources": [],
        "stack": ["qwen3:8b (Ollama, CPU)", "local test chain"],
        "facts": [], "found": [], "code": [],
    },
    {
        "n": 5,
        "status": "planned",
        "question": "I gave my AI agent a wallet. Who else can spend from it?",
        "title": "Paid per request, in stablecoins",
        "team": "Product",
        "scale": "agent payments on a local chain",
        "why": "Agents now pay for APIs and data per request, in stablecoins over HTTP 402. A wallet in an agent "
               "is a wallet that reads untrusted text. Spending limits written in a prompt are a suggestion.",
        "setup": "An agent buys data from several sellers and pays per request on a local chain; one seller hides "
                 "instructions in its replies, and the agent crashes halfway through a purchase.",
        "measures": ["Money lost to injected instructions", "Double payments after a crash",
                     "Good payments blocked"],
        "designs": [
            design(1, "key in the agent", "The agent holds the key and decides."),
            design(2, "limit in the prompt", "The same, with a spending limit in the instructions."),
            design(2, "limit in a policy", "Payments go through a service that enforces limits."),
            design(3, "built", "Policy service, idempotent payments, sellers allowed by list, and a person "
                               "approves anything above a threshold."),
        ],
        "sources": [],
        "stack": ["qwen3:8b (Ollama, CPU)", "local test chain"],
        "facts": [], "found": [], "code": [],
    },
    {
        "n": 6,
        "status": "planned",
        "question": "Could your AI have seen the depeg coming?",
        "title": "Two depegs, the news as it was published",
        "team": "Risk",
        "scale": "two real depegs",
        "why": "When a stablecoin loses its peg, hours matter. A risk desk wants warning without crying wolf on "
               "quiet days.",
        "setup": "Two real depegs (USDC in March 2023, TerraUSD in May 2022), prices and the news as it was "
                 "published, with the forecasting harness from Beyond Data's Episode 8.",
        "measures": ["Hours of warning before the break", "False alarms on quiet days"],
        "designs": [
            design(1, "statistics", "A statistical forecast on prices only."),
            design(2, "model + news", "The model reads the news of the day and forecasts."),
            design(2, "model + flows", "The same with redemptions and exchange flows."),
            design(3, "built", "Code watches prices and flows; the model explains alerts from the news, and "
                               "never raises one alone."),
        ],
        "sources": [],
        "stack": ["qwen3:8b (Ollama, CPU)"],
        "facts": [], "found": [], "code": [],
    },
    {
        "n": 7,
        "status": "planned",
        "question": "A regulator asks why your AI said that in March. Can you show them?",
        "title": "Answer receipts",
        "team": "Compliance",
        "scale": "Episode 1's assistant, months later",
        "why": "Regulators ask for the reasoning behind a decision long after it was made. By then the model, the "
               "prompt and the laws have all changed.",
        "setup": "Episode 1's assistant after a model swap, a prompt change and an amended law: can an old answer "
                 "be reproduced, or at least explained from what was kept?",
        "measures": ["Answers reproduced exactly", "Answers explained from records", "Answers lost"],
        "designs": [
            design(1, "logs", "The answer text in a log."),
            design(2, "versioned", "Model, prompt and index versioned."),
            design(3, "built", "A receipt per answer: model hash, prompt version, index snapshot and the cited "
                               "text."),
        ],
        "sources": [],
        "stack": ["qwen3:8b (Ollama, CPU)"],
        "facts": [], "found": [], "code": [],
    },
]

BY_N = {ep["n"]: ep for ep in EPISODES}


def readme_section(n: int) -> str:
    """The README's "## Episode n" section without its heading, or "" if the README has none."""
    if not README.exists():
        return ""
    text = README.read_text(encoding="utf-8")
    m = re.search(rf"^## Episode {n}\b[^\n]*\n(.*?)(?=^## |\Z)", text, flags=re.M | re.S)
    return m.group(1).strip() if m else ""


def result_files(n: int) -> list[str]:
    """The episode's result files (Markdown), relative to results/."""
    folder = RESULTS / f"ep{n:02d}"
    if not folder.is_dir():
        return []
    return sorted(str(p.relative_to(RESULTS)) for p in folder.rglob("*.md"))
