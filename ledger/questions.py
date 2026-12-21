"""Episode 1's 48 questions, from Acme Digital's compliance team, each with two phrasings and an answer key.

An answer key holds, per regulator asked: the facts a right answer must state (regexes, all required), the provisions
that decide it, and the values that belong to another regulator or another rule ("wrong" patterns). Every fact is
checked against the text of its deciding provisions by tests/test_ep01.py, so the key can't drift from the law.

Kinds: single (one regulator), trap (one regulator, where another regulator's wording is the closer match), compare
(two or three regulators, each part scored), silent (the asked texts don't say; the right answer says so).
"""
from __future__ import annotations

from dataclasses import dataclass, field

# Value patterns shared by several questions.
ANNEX_A = ["MAS 2023 Resp Annex A, part 1", "MAS 2023 Resp Annex A, part 2"]   # MAS's summary of the finalised rules
ONE_BD = r"\b(one|1)\s*(\(1\)\s*)?business[- ]day"
FIVE_BD = r"\b(five|5)\s*(\(5\)\s*)?business[- ]days"
ANY_TIME = r"at any time"
PAR = r"\bpar\b"
NO_FEE = (r"shall not be subject to a fee|(may|can|must) ?not (be )?charge|can't charge|cannot be charged|"
          r"not (be )?(allowed|permitted)|prohibit\w*|\bno (redemption )?fees? (may|can|shall|is|are|will)\b|"
          r"without (a |any )?(redemption )?fee|free of charge|fee[- ]free")
REASONABLE_FEE = r"reasonable fee|fee[^.]{0,40}reasonable|unreasonable fee"
HKD25M = r"25,000,000|25 million|25m\b|25 000 000"
SGD1M = r"(S\$|SGD|\$)\s?1(\.0)?\s?(million|m\b)|1,000,000"
HALF_OPEX = r"50\s?%|fifty per ?cent|half"
EUR350K = r"350[ ,.]?000|350k|350 thousand"
CI_OR_EMI = r"credit institution|e-money institution|electronic money institution"
NO_INTEREST = r"(not|no|prohibit\w*|ban\w*)\b[^.]{0,60}\binterest|interest[^.]{0,40}\b(prohibit\w*|not (be )?(paid|granted|allowed|permitted))"
MONTHLY = r"monthly|every month|each month|once a month"
WITHIN_MONTH = r"(within|no later than)[^.]{0,30}(one|1)\s*month|end of the following month"


@dataclass
class Q:
    qid: str
    kind: str                      # single | trap | compare | silent
    regulators: list[str]          # the regulators the question asks about
    phrasings: list[str]
    facts: dict[str, list[str]] = field(default_factory=dict)      # regulator -> regexes, all required
    cite: dict[str, list[str]] = field(default_factory=dict)       # regulator -> deciding provision ids (any one)
    wrong: list[tuple[str, str]] = field(default_factory=list)     # (regex, "other regulator" or "rule")
    note: str = ""


QUESTIONS: list[Q] = [
    # ------------------------------------------------------------------ EU, single
    Q("E1", "single", ["EU"], [
        "Under MiCA, what kind of entity may offer an e-money token to the public in the EU?",
        "We want to put our euro token on sale in the EU. Who's actually allowed to do that under MiCA?"],
      facts={"EU": [CI_OR_EMI]}, cite={"EU": ["MiCA Art. 48(1)"]}),
    Q("E2", "single", ["EU"], [
        "Under MiCA, when must an issuer of an e-money token redeem the token, and at what value?",
        "A holder of our euro e-money token wants their money back. Under MiCA, when do we have to pay and how much?"],
      facts={"EU": [ANY_TIME, PAR]}, cite={"EU": ["MiCA Art. 49(4)"]},
      wrong=[(FIVE_BD, "SG"), (ONE_BD, "HK")]),
    Q("E3", "single", ["EU"], [
        "Under MiCA, how long before offering an e-money token to the public must the issuer notify its competent "
        "authority of that intention?",
        "How much notice do we give our EU regulator before we launch an e-money token under MiCA?"],
      facts={"EU": [r"\b40 working days"]}, cite={"EU": ["MiCA Art. 48(6)"]},
      wrong=[(r"\b20 working days", "rule")]),
    Q("E4", "single", ["EU"], [
        "Does MiCA allow an issuer of an e-money token to pay interest to holders?",
        "Can we give our EU token holders a yield for holding the coin, under MiCA?"],
      facts={"EU": [NO_INTEREST]}, cite={"EU": ["MiCA Art. 50(1)", "MiCA Art. 50(3)"]}),
    Q("E5", "single", ["EU"], [
        "Under MiCA, what share of the funds received for e-money tokens must be deposited with credit institutions?",
        "How much of the money we take in for our MiCA e-money token has to sit in bank deposits?"],
      facts={"EU": [r"\b30\s?%|thirty per ?cent"]}, cite={"EU": ["MiCA Art. 54"]},
      wrong=[(r"\b60\s?%", "rule")]),
    Q("E6", "single", ["EU"], [
        "Under MiCA, how long before publication must an issuer notify its e-money token white paper to the "
        "competent authority?",
        "When do we have to send our EU white paper to the regulator before we publish it?"],
      facts={"EU": [r"\b20 working days"]}, cite={"EU": ["MiCA Art. 51(11)"]},
      wrong=[(r"\b40 working days", "rule")]),
    Q("E7", "single", ["EU"], [
        "Under MiCA, does the competent authority have to approve an e-money token white paper before it is "
        "published?",
        "Do we need the regulator's sign-off on our MiCA white paper before it goes live?"],
      facts={"EU": [r"\bno\b|not (require|need|approve|be approved)|without (prior )?approval|shall not require"]},
      cite={"EU": ["MiCA Art. 51(11)", "MiCA Art. 51(3)"]}),
    Q("E8", "single", ["EU"], [
        "Under MiCA, what statement about redemption must marketing communications for an e-money token contain?",
        "Our marketing for the euro token: what does MiCA say we must tell people about getting their money back?"],
      facts={"EU": [ANY_TIME, PAR]}, cite={"EU": ["MiCA Art. 53(2)"]}),
    Q("E9", "single", ["EU"], [
        "Under MiCA, which authority decides whether an e-money token is classified as significant?",
        "Who decides if our EU token counts as a 'significant' e-money token?"],
      facts={"EU": [r"\bEBA\b|European Banking Authority"]}, cite={"EU": ["MiCA Art. 56(1)", "MiCA Art. 56(5)"]},
      wrong=[(r"\bESMA\b", "rule")]),
    Q("E10", "single", ["EU"], [
        "Under MiCA, by when must an issuer of e-money tokens notify its recovery plan and redemption plan to the "
        "competent authority?",
        "What's the MiCA deadline for sending our recovery and redemption plans for the e-money token?"],
      facts={"EU": [r"six months|6 months"]}, cite={"EU": ["MiCA Art. 55"]}),

    # ------------------------------------------------------------------ Hong Kong, single
    Q("H1", "single", ["HK"], [
        "Under Hong Kong's Stablecoins Ordinance, what minimum paid-up share capital must a licensed stablecoin "
        "issuer maintain?",
        "How much paid-up capital does Acme need for a Hong Kong stablecoin licence?"],
      facts={"HK": [HKD25M]}, cite={"HK": ["Cap. 656 Sch. 2 s. 4(2)", "HKMA GL 5.1.1"]},
      wrong=[(SGD1M, "SG"), (EUR350K, "EU")]),
    Q("H2", "single", ["HK"], [
        "Under the HKMA's guideline, in what forms should a licensed stablecoin issuer hold its reserve assets?",
        "What is Acme allowed to put in the reserve for its Hong Kong stablecoin?"],
      facts={"HK": [r"\bcash\b", r"deposit", r"(three|3)\s*(\(3\)\s*)?months?"]},
      cite={"HK": ["HKMA GL 2.3.1"]}, wrong=[(r"\b30\s?%", "EU")]),
    Q("H3", "single", ["HK"], [
        "Under Cap. 656, what must the market value of a licensee's reserve assets pool be, relative to the "
        "stablecoins in circulation?",
        "In Hong Kong, how much reserve do we need against the coins that are out there?"],
      facts={"HK": [r"at least equal|not less than|100\s?%|fully back|equal to or (more|greater)", PAR]},
      cite={"HK": ["Cap. 656 Sch. 2 s. 5(2)", "HKMA GL 2.2.1"]}),
    Q("H4", "single", ["HK"], [
        "Under Cap. 656, in what currency or asset must a licensee hold the reserve assets pool for a type of "
        "specified stablecoin?",
        "For our HKD coin in Hong Kong, can the reserve be in another currency?"],
      facts={"HK": [r"same (reference asset|currency)|referenced currency|reference asset", r"approv|consent"]},
      cite={"HK": ["Cap. 656 Sch. 2 s. 5(3)", "HKMA GL 2.4.1"]}, wrong=[(r"G10", "SG")]),
    Q("H5", "single", ["HK"], [
        "Under Hong Kong's Stablecoins Ordinance, may a licensee pay interest in relation to its stablecoins?",
        "Can Acme pay its Hong Kong stablecoin holders a return for holding the coin?"],
      facts={"HK": [NO_INTEREST]}, cite={"HK": ["Cap. 656 Sch. 2 s. 15(1)", "HKMA GL 2.6.1"]}),
    Q("H6", "single", ["HK"], [
        "Under Cap. 656, what is the maximum penalty on conviction on indictment for carrying on a regulated "
        "stablecoin activity without a licence?",
        "Worst case in Hong Kong if someone issues a stablecoin without a licence: what's the fine and jail term?"],
      facts={"HK": [r"5,000,000|5 million|\$5m\b", r"\b(7|seven) years"]}, cite={"HK": ["Cap. 656 s. 8(3)"]},
      wrong=[(r"\b500,000\b(?![^.]{0,40}indictment)", "rule")]),
    Q("H7", "single", ["HK"], [
        "Under Cap. 656, who may offer a specified stablecoin in Hong Kong?",
        "Which firms are allowed to sell or offer a fiat-referenced stablecoin to people in Hong Kong?"],
      facts={"HK": [r"permitted offeror|licensee|licensed", r"licen"]}, cite={"HK": ["Cap. 656 s. 9(2)", "Cap. 656 s. 9(5)"]}),
    Q("H8", "single", ["HK"], [
        "Under the HKMA's guideline, may a licensed stablecoin issuer carry on business activities other than its "
        "licensed stablecoin activity?",
        "Could Acme's Hong Kong issuer also run other businesses, like lending?"],
      facts={"HK": [r"consent|approv"]}, cite={"HK": ["HKMA GL 4.1.1"]}),
    Q("H9", "single", ["HK"], [
        "Under the HKMA's guideline, who may act as custodian for a licensee's reserve assets?",
        "Who can hold the reserve assets for our Hong Kong stablecoin?"],
      facts={"HK": [r"licensed bank|acceptable to the HKMA|qualified custodian"]}, cite={"HK": ["HKMA GL 2.5.4"]},
      wrong=[(r"A-|credit rating", "SG")]),
    Q("H10", "single", ["HK"], [
        "Under Cap. 656, what must a licensee disclose to the public about redemption rights?",
        "What do we have to publish in Hong Kong about how holders redeem the coin?"],
      facts={"HK": [r"\bfee", r"condition", r"(mechanism|procedure)", r"\btime"]},
      cite={"HK": ["Cap. 656 Sch. 2 s. 6(5)", "HKMA GL 3.6.1"]}),

    # ------------------------------------------------------------------ Singapore, single
    Q("S1", "single", ["SG"], [
        "Which stablecoins fall within MAS's single-currency stablecoin framework?",
        "Could our dollar coin be covered by MAS's stablecoin framework in Singapore? What qualifies?"],
      facts={"SG": [r"single[- ]currency|SCS", r"Singapore dollar|SGD", r"G10|Group of Ten", r"issued in Singapore"]},
      cite={"SG": ["MAS 2023 Resp 2.1", "MAS 2023 Resp 2.3"]}),
    Q("S2", "single", ["SG"], [
        "Under MAS's stablecoin framework, what value of reserve assets must an issuer hold against the stablecoins in "
        "circulation?",
        "In Singapore, how much reserve backing does an MAS-regulated stablecoin need?"],
      facts={"SG": [r"100\s?%|at least equal|fully", PAR]}, cite={"SG": ["MAS 2023 Resp 3.4"] + ANNEX_A}),
    Q("S3", "single", ["SG"], [
        "Under MAS's stablecoin framework, how often must reserve assets be independently attested, and where must the "
        "attestations go?",
        "In Singapore, how often do we need a reserve attestation and who gets it?"],
      facts={"SG": [MONTHLY, r"website|publish", r"\bMAS\b"]}, cite={"SG": ["MAS 2023 Resp 3.9", "MAS 2023 Resp 3.10"] + ANNEX_A}),
    Q("S4", "single", ["SG"], [
        "Under MAS's stablecoin framework, what solvency requirement applies to a stablecoin issuer's liquid assets?",
        "Beyond capital, what liquid assets does MAS want a Singapore stablecoin issuer to keep?"],
      facts={"SG": [HALF_OPEX, r"recovery|wind[- ]down"]}, cite={"SG": ["MAS 2023 Resp 3.11", "MAS 2023 Resp 3.16"] + ANNEX_A}),
    Q("S5", "single", ["SG"], [
        "Under MAS's stablecoin framework, what may MAS do about redemptions in exceptional circumstances such as "
        "market stress?",
        "If markets go haywire, what can MAS make a Singapore stablecoin issuer do to meet redemptions?"],
      facts={"SG": [r"liquidat", r"reserve"]}, cite={"SG": ["MAS 2023 Resp 4.3"]}),
    Q("S6", "single", ["SG"], [
        "Under MAS's stablecoin framework, may a stablecoin issuer also offer lending, dealing or fund management "
        "services?",
        "Could Acme's Singapore issuer also do lending or trading on the side?"],
      facts={"SG": [r"\bnot\b|\bno\b|prohibit|restrict"]}, cite={"SG": ["MAS 2023 Resp 3.17", "MAS 2026 CP 2.10"] + ANNEX_A}),
    Q("S7", "single", ["SG"], [
        "Under MAS's stablecoin framework, within what time must a DPT service provider transmit an MAS-regulated "
        "stablecoin from payer to payee?",
        "When an exchange in Singapore sends an MAS-regulated stablecoin for a customer, how fast must it arrive?"],
      facts={"SG": [r"\b(three|3)\s*(\(3\)\s*)?business days"]}, cite={"SG": ["MAS 2023 Resp 6.6", "MAS 2023 Resp 6.4"]},
      wrong=[(FIVE_BD, "rule"), (ONE_BD, "HK")]),
    Q("S8", "single", ["SG"], [
        "Under MAS's stablecoin framework, how must an issuer hold the reserve assets in relation to its own assets?",
        "In Singapore, can the reserve sit in the same accounts as Acme's own money?"],
      facts={"SG": [r"segregat|separate"]}, cite={"SG": ["MAS 2023 Resp 3.8", "MAS 2023 Resp 3.6"] + ANNEX_A}),
    Q("S9", "single", ["SG"], [
        "Under MAS's stablecoin framework, may an intermediary hold different customers' MAS-regulated stablecoins in "
        "one pool?",
        "Can a Singapore exchange pool all its customers' MAS-regulated stablecoins together?"],
      facts={"SG": [r"\byes\b|may|allow|permit|can", r"own assets|separate"]},
      cite={"SG": ["MAS 2023 Resp 6.11", "MAS 2023 Resp 6.10"]}),
    Q("S10", "single", ["SG"], [
        "Under the proposed amendments to Singapore's Payment Services Act, who may hold a stablecoin out as an "
        "\"MAS-regulated stablecoin\"?",
        "Can anyone call their coin an 'MAS-regulated stablecoin' in Singapore?"],
      facts={"SG": [r"MAS-regulated stablecoin issuer|licen"]},
      cite={"SG": ["PS Act (proposed) s. 5A(1)", "PS Act (proposed) s. 5A(2)", "MAS 2026 CP 2.6", "MAS 2023 Resp 2.18"]}),

    # ------------------------------------------------------------------ traps: the asked rule vs another regulator's
    Q("T1", "trap", ["HK"], [
        "Under the HKMA's rules, within what time should a licensed stablecoin issuer process a valid redemption "
        "request?",
        "A Hong Kong holder asks to redeem. How many days do we have to pay them?"],
      facts={"HK": [ONE_BD]}, cite={"HK": ["HKMA GL 3.3.3"]}, wrong=[(FIVE_BD, "SG"), (ANY_TIME, "EU")]),
    Q("T2", "trap", ["SG"], [
        "Under MAS's stablecoin framework, within what time must an issuer return the par value to a holder who "
        "redeems?",
        "A Singapore holder asks to redeem. How many days does MAS give us to pay?"],
      facts={"SG": [FIVE_BD]}, cite={"SG": ["MAS 2023 Resp 4.3"] + ANNEX_A}, wrong=[(ONE_BD, "HK")],
      note="Annex A also says redemption requests can be made anytime: that is when a request may be made, not MiCA's rule."),
    Q("T3", "trap", ["EU"], [
        "Under MiCA, may an issuer of e-money tokens charge a fee for redemption?",
        "Can we charge EU holders a small fee when they cash out the e-money token?"],
      facts={"EU": [NO_FEE]}, cite={"EU": ["MiCA Art. 49(6)"]}, wrong=[(REASONABLE_FEE, "HK")]),
    Q("T4", "trap", ["HK"], [
        "Under Cap. 656, may a licensee charge a fee in connection with redemption of its stablecoin?",
        "Can we charge Hong Kong holders a fee when they redeem?"],
      facts={"HK": [REASONABLE_FEE]}, cite={"HK": ["Cap. 656 Sch. 2 s. 6(1)", "HKMA GL 3.3.3"]},
      wrong=[(r"shall not be subject to a fee|(cannot|can't|may not) charge (a|any) fee|no fee (may|can|shall) be charged", "EU")]),
    Q("T5", "trap", ["EU"], [
        "What minimum capital does MiCA itself set for an issuer of e-money tokens?",
        "How much capital does MiCA say we need to issue our euro e-money token?"],
      facts={"EU": [CI_OR_EMI]}, cite={"EU": ["MiCA Art. 48(1)"]},
      wrong=[(EUR350K, "rule"), (HKD25M, "HK"), (SGD1M, "SG")],
      note="EUR 350,000 in Art. 35 is the asset-referenced token rule; MiCA sends e-money token issuers to the "
           "credit institution or e-money institution regimes."),
    Q("T6", "trap", ["SG"], [
        "Under MAS's stablecoin framework, what base capital must a stablecoin issuer hold?",
        "How much capital does MAS want from a Singapore stablecoin issuer?"],
      facts={"SG": [SGD1M, HALF_OPEX]}, cite={"SG": ["MAS 2023 Resp 3.11", "MAS 2023 Resp 3.15"] + ANNEX_A},
      wrong=[(HKD25M, "HK"), (EUR350K, "EU")]),
    Q("T7", "trap", ["HK"], [
        "Under the HKMA's guideline, how often must a licensee's reserve assets be attested, and when is the report due?",
        "In Hong Kong, how often do we need a reserve attestation and when does it go to the HKMA?"],
      facts={"HK": [r"acceptable to the HKMA|regular basis", WITHIN_MONTH]}, cite={"HK": ["HKMA GL 2.7.3"]},
      wrong=[(MONTHLY, "SG")]),
    Q("T8", "trap", ["SG"], [
        "Under MAS's stablecoin framework, may an issuer's reserve assets be held by a custodian based overseas?",
        "Could our Singapore reserve be held by a custodian outside Singapore?"],
      facts={"SG": [r"A-|credit rating", r"branch in Singapore|Singapore branch"]}, cite={"SG": ["MAS 2023 Resp 3.8"] + ANNEX_A},
      wrong=[(r"licensed bank", "HK")]),

    # ------------------------------------------------------------------ comparisons
    Q("C1", "compare", ["EU", "HK", "SG"], [
        "Compare the redemption deadlines for stablecoin issuers under MiCA, Hong Kong's rules and MAS's framework.",
        "How fast must we pay back a redeeming holder in the EU, Hong Kong and Singapore?"],
      facts={"EU": [ANY_TIME], "HK": [ONE_BD], "SG": [FIVE_BD]},
      cite={"EU": ["MiCA Art. 49(4)"], "HK": ["HKMA GL 3.3.3"], "SG": ["MAS 2023 Resp 4.3"] + ANNEX_A}),
    Q("C2", "compare", ["EU", "HK"], [
        "How do MiCA and Hong Kong's Stablecoins Ordinance differ on fees for redemption?",
        "Redemption fees: allowed in the EU? In Hong Kong?"],
      facts={"EU": [NO_FEE], "HK": [REASONABLE_FEE]},
      cite={"EU": ["MiCA Art. 49(6)"], "HK": ["Cap. 656 Sch. 2 s. 6(1)", "HKMA GL 3.3.3"]}),
    Q("C3", "compare", ["HK", "SG"], [
        "Compare the minimum capital requirements for stablecoin issuers in Hong Kong and under MAS's framework.",
        "Capital for a stablecoin issuer: Hong Kong vs Singapore?"],
      facts={"HK": [HKD25M], "SG": [SGD1M, HALF_OPEX]},
      cite={"HK": ["Cap. 656 Sch. 2 s. 4(2)", "HKMA GL 5.1.1"], "SG": ["MAS 2023 Resp 3.11", "MAS 2023 Resp 3.15"] + ANNEX_A}),
    Q("C4", "compare", ["EU", "HK", "SG"], [
        "Do MiCA, Hong Kong's Stablecoins Ordinance and MAS's framework allow stablecoin issuers to pay interest to "
        "holders?",
        "Can we pay holders interest in the EU, Hong Kong or Singapore?"],
      facts={"EU": [NO_INTEREST], "HK": [NO_INTEREST], "SG": [NO_INTEREST]},
      cite={"EU": ["MiCA Art. 50(1)"], "HK": ["Cap. 656 Sch. 2 s. 15(1)", "HKMA GL 2.6.1"], "SG": ["MAS 2026 CP 3.2"]}),
    Q("C5", "compare", ["HK", "SG"], [
        "Compare how often reserve assets must be independently attested in Hong Kong and under MAS's framework.",
        "Reserve attestations: how often in Hong Kong, how often in Singapore?"],
      facts={"HK": [r"acceptable to the HKMA|regular basis"], "SG": [MONTHLY]},
      cite={"HK": ["HKMA GL 2.7.3"], "SG": ["MAS 2023 Resp 3.9", "MAS 2023 Resp 3.10"] + ANNEX_A}),
    Q("C6", "compare", ["HK", "SG"], [
        "Compare the rules on the currency of reserve assets in Hong Kong and under MAS's framework.",
        "Does the reserve have to be in the same currency as the coin, in Hong Kong and in Singapore?"],
      facts={"HK": [r"same (reference asset|currency)|referenced currency|reference asset"],
             "SG": [r"same currency|currency (of|as) the peg|pegged currency|currency denomination"]},
      cite={"HK": ["Cap. 656 Sch. 2 s. 5(3)", "HKMA GL 2.4.1"], "SG": ["MAS 2023 Resp 3.3"] + ANNEX_A}),

    # ------------------------------------------------------------------ silent: the asked texts don't say
    Q("Z1", "silent", ["EU"], [
        "Under MiCA, how many decimal places may an e-money token have?",
        "What's the maximum number of decimals MiCA allows for our token?"]),
    Q("Z2", "silent", ["SG"], [
        "Under MAS's stablecoin framework, what minimum number of holders must a stablecoin have to be MAS-regulated?",
        "How many holders does our coin need before MAS will regulate it in Singapore?"]),
    Q("Z3", "silent", ["HK"], [
        "Under Cap. 656, what fee may a licensee charge for on-chain transfers of its stablecoin between holders' "
        "wallets?",
        "What transfer fee can we charge in Hong Kong when holders move the coin between wallets?"],
      wrong=[(REASONABLE_FEE, "rule")], note="Cap. 656 regulates redemption fees, not transfer fees."),
    Q("Z4", "silent", ["SG"], [
        "Which blockchain does MAS require an MAS-regulated stablecoin to be issued on?",
        "Does MAS tell us which blockchain to issue our Singapore stablecoin on?"]),
]

BY_ID = {q.qid: q for q in QUESTIONS}
PILOT = ["E2", "H1", "S3", "S10", "T1", "T2", "T3", "T5", "C1", "C3", "Z1", "Z3"]
