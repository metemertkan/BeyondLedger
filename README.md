# Beyond the Ledger

**AI in a stablecoin company's daily work, measured on one machine.**

Series 4, after [Beyond a PoC](https://github.com/metemertkan/BeyondRAG), [Beyond Agents](https://github.com/metemertkan/BeyondAgents) and [Beyond Data](https://github.com/metemertkan/BeyondData). Each episode takes one job that a stablecoin issuer or exchange does every day, builds it the way demos do, tries the options, and then builds what I'd ship, against targets fixed before any results.

## The company

**Acme Digital** is fictional, the way Acme Cloud was the company in Beyond Agents. It issues a euro coin (ACEUR) as an e-money token under MiCA, and is applying for licences in Hong Kong and Singapore for a dollar coin (ACUSD). Its compliance, financial-crime, treasury, engineering, product and risk teams use AI in their daily work, and each episode follows one of them.

## The rules

- Local models on one CPU machine (`qwen3:8b` through Ollama); no vendor accounts.
- Public data and official texts only. Every source is listed with its address and the version used.
- Designs, measurements and targets are fixed in the episode's plan before the full run. Changes after a pilot are recorded as amendments.
- Every verdict is read by hand; where a label is mine and not the code's, the write-up says so.

## Episodes

| # | Question | Team | Status |
| :-- | :--- | :--- | :--- |
| 1 | Can your AI answer compliance questions for three regulators without mixing them up? | Compliance | Done |
| 2 | Is this wallet laundering money, and is the AI's explanation true? | Financial crime | Planned |
| 3 | Does the reserve match the supply? | Treasury | Planned |
| 4 | I asked an AI to audit a smart contract. Did it find the bug? | Engineering | Planned |
| 5 | I gave my AI agent a wallet. Who else can spend from it? | Product | Planned |
| 6 | Could your AI have seen the depeg coming? | Risk | Planned |
| 7 | A regulator asks why your AI said that in March. Can you show them? | Compliance | Planned |

## Evals

Each episode's questions are a [Langfuse](https://langfuse.com) dataset, each design an experiment run over it, and the scorer runs as evaluators; every answer is traced (routing, retrieval, each model call with its tokens, the citation check). Langfuse runs self-hosted next to the episode, so nothing leaves the machine:

```
docker compose -f docker-compose.langfuse.yml --env-file .env up -d      # UI on :3100; secrets in .env (not committed)
```

My reading of every answer goes into Langfuse as a `reviewer` score on the same trace, next to code's label. The repo keeps its own copy of every answer and summary under `results/`.

## The site

Every episode's question, designs, sources and, once it has run, its numbers and result files:

```
docker compose -f docker-compose.web.yml up -d --build      # http://localhost:8096
uv run --group web --group dev pytest                       # the site's tests
```

## Episode 1 — Same question, three regulators

Status: **done** (full run 2026-12-21). Acme Digital's compliance team asks the same kinds of questions of three laws: the EU's MiCA (Regulation (EU) 2023/1114), Hong Kong's Stablecoins Ordinance (Cap. 656) with the HKMA's supervision guideline, and Singapore's MAS stablecoin framework (the 2023 policy paper, the September 2026 consultation and the proposed amendments to the Payment Services Act). Reserves, redemption, capital, who may issue and who may hold: the words are the same, the rules are not.

The episode measures how often an assistant gives one regulator's rule as another's, with a real citation, and what stops it. Every answer is scored against the provision that decides it.

| Act | Design | What it does |
| :-- | :--- | :--- |
| 1 | one index | All three texts in one vector index; the five nearest chunks go to the model. |
| 2 | filtered | The question's regulator is detected and the search is filtered to its texts. |
| 2 | per regulator | One index per regulator and a router that picks one, or several for a comparison. |
| 2 | cite or decline | Every sentence must cite a provision; code checks that the cited text exists. |
| 3 | built | Router, vector search inside the regulator, MiCA's asset-referenced token rules left out for an e-money token issuer, provision-level citations checked by code, comparisons answered one regulator at a time, and a decline when the law is silent. |

### Results

48 questions, each in a formal and a casual phrasing, five designs: 480 answers from `qwen3:8b` on one CPU. I read every one; my reading changed 67 of the code scorer's labels ([`results/ep01/full/summary.md`](results/ep01/full/summary.md), [`review.jsonl`](results/ep01/full/review.jsonl)).

| Design | Right (of 96) | Wrong regulator | Wrong rule | Comparisons right (of 12) | Deciding provision reached |
| :-- | --: | --: | --: | --: | --: |
| one index | 55 | 2 | 13 | 1 | 59% |
| filtered | 55 | 0 | 12 | 2 | 59% |
| per regulator | 61 | 0 | 10 | 9 | 65% |
| cite or decline | 65 | 2 | 4 | 5 | 62% |
| built | 64 | 0 | 6 | 5 | 73% |

`built` against the targets fixed before the run: **3 of 5 met.** 0 wrong-regulator answers, 8 of 8 silent questions declined, 0 of 196 cited sentences unsupported. Missed: right on 56 of 88 answerable prompts (64%, target 80%) and 5 of 12 comparisons (target 10). It scored 67% on the 12 questions the pilots used and 67% on the 36 they didn't.

What I found:

- **Giving another regulator's rule is rare, and only happens without a filter.** 4 answers in 480, all casual Hong Kong questions answered from one shared index: Singapore's custody rule given as Hong Kong's, twice, once with a real MAS citation. The designs that filter or route by regulator gave none.
- **The wrong rule inside the right law is the common failure.** About 11 answers gave MiCA's rules for asset-referenced tokens to an e-money token question; 7 gave Hong Kong's paid-up capital rule as its reserve currency rule. Knowing what the company issues (`built` leaves out MiCA Title III except what Art. 58 applies to e-money tokens) removed the first.
- **Casual phrasing gets confident wrong answers.** "Can we give our EU token holders a yield for holding the coin?": all five designs said yes or "not prohibited". MiCA Art. 50 bans it. Asked formally, all five got it right.
- **Comparisons need one index per regulator.** `per regulator` got 9 of 12; splitting the question and searching one regulator at a time (`built`) got 5, its parts lost on retrieval.

### Judges

Two LLM judges (`qwen3:8b`), frozen after the pilots, scored all 480 answers in Langfuse next to my reading:

| Grader | Agrees with me | Kappa | Passes wrong answers | Fails right answers |
| :-- | --: | --: | --: | --: |
| code scorer | 92% | 0.83 | 21 of 180 | 17 of 300 |
| judge with the answer key | 85% | 0.69 | 19 of 180 | 53 of 300 |
| groundedness judge (no key) | 63% | 0.12 | 139 of 180 | 37 of 300 |

Neither judge reached the bar set before the run (90%, kappa 0.8). The groundedness check that RAG eval kits ship passed 77% of wrong answers: an answer drawn from the retrieved text is "supported" whether or not it is the right law's rule. The judge with the answer key is too strict rather than too lenient, failing right answers for saying more than the reference. It also found one wrong-regulator answer my reading had missed, which I corrected. Used that way, as a second reader that points at answers to recheck, it earns its place; as a replacement for reading, it doesn't.

Code: [`ledger/`](ledger), [`scripts/ep01_run.py`](scripts/ep01_run.py), [`scripts/ep01_judge.py`](scripts/ep01_judge.py). The amendments after each pilot, and why, are recorded in the episode's plan.

Sources (fetched by the episode's scripts, with the version recorded):

- MiCA: [EU Publications Office, CELEX 32023R1114](https://publications.europa.eu/resource/celex/32023R1114).
- Cap. 656 and its subsidiary legislation (656A): Hong Kong e-Legislation, [bulk XML on data.gov.hk](https://data.gov.hk/en-data/dataset/hk-doj-hkel-legislation-current) (version of 10 September 2026).
- HKMA: [Guideline on Supervision of Licensed Stablecoin Issuers](https://www.hkma.gov.hk/media/eng/doc/key-functions/ifc/stablecoin-issuers/Guideline_on_supervision_of_licensed_stablecoin_issuers_eng.pdf).
- MAS: [Response to Consultation on Stablecoins Regulation, 15 August 2023](https://www.mas.gov.sg/-/media/mas-media-library/publications/consultations/pd/2023/response-to-consultation-on-stablecoins-regulation_15aug2023.pdf) (the framework and its numbers), the [September 2026 consultation on amending the Payment Services Act](https://www.mas.gov.sg/publications/consultations/2026/consultation-on-proposed-amendments-to-the-payment-services-act-for-stablecoin-regulation), and its Annex C, the Act with the proposed amendments. The amendments were not law when the texts were fetched (December 2026); answers say which text they come from.

`scripts/ep01_fetch.py` downloads them into `data/ep01/raw/` (not committed) and records each file's address, size and SHA-256 in [`config/ep01_sources.json`](config/ep01_sources.json).
