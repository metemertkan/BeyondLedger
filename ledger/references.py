"""Reference answers for the LLM judge, written from the deciding provisions (the same answer key as
ledger/questions.py, in words). For traps and comparisons they also name the other regulators' rules, so a judge can
tell a borrowed rule from a wrong one."""

REFERENCES: dict[str, str] = {
    "E1": "Only a credit institution or an electronic money institution (that is the issuer of the token) may offer an "
          "e-money token to the public in the EU (MiCA Art. 48(1)).",
    "E2": "On a holder's request the issuer must redeem at any time and at par value, paying in funds other than "
          "e-money (MiCA Art. 49(4)). Not a deadline in business days: that is Hong Kong (one business day) or "
          "Singapore (five business days).",
    "E3": "At least 40 working days before the offer to the public or admission to trading (MiCA Art. 48(6)). "
          "(20 working days is the white-paper notification in Art. 51(11).)",
    "E4": "No. Issuers of e-money tokens shall not grant interest; any remuneration or benefit related to how long a "
          "holder holds the token counts as interest (MiCA Art. 50(1), 50(3)).",
    "E5": "At least 30% of the funds received must always be deposited in separate accounts in credit institutions; "
          "the rest goes into secure, low-risk, highly liquid instruments (MiCA Art. 54).",
    "E6": "At least 20 working days before publication (MiCA Art. 51(11)). (40 working days is the notice of intention "
          "to offer in Art. 48(6).)",
    "E7": "No. Competent authorities shall not require prior approval of the white paper before publication (MiCA "
          "Art. 51(11)); the white paper states that no authority has approved it (Art. 51(3)).",
    "E8": "That holders have a right of redemption against the issuer at any time and at par value (MiCA Art. 53(2)).",
    "E9": "The EBA (European Banking Authority) classifies e-money tokens as significant (MiCA Art. 56), when at "
          "least three of the Art. 43(1) criteria are met. Not ESMA.",
    "E10": "Within six months of the date of the offer to the public or admission to trading (MiCA Art. 55).",
    "H1": "Paid-up share capital of at least HK$25,000,000 (or the equivalent in another freely convertible currency), "
          "or other financial resources approved by the Monetary Authority (Cap. 656 Sch. 2 s. 4(2); HKMA GL 5.1.1). "
          "Not Singapore's S$1 million / 50% of operating expenses or MiCA's EUR 350,000.",
    "H2": "High quality, high liquidity, minimal investment risk (Cap. 656 Sch. 2 s. 5(5)): cash; bank deposits with a "
          "term of no longer than three months; marketable debt securities issued or guaranteed by a government, "
          "central bank or similar, with residual maturity up to one year; and similar listed assets (HKMA GL 2.3.1).",
    "H3": "At all times at least equal to the par value of the outstanding stablecoins of that type in circulation "
          "(Cap. 656 Sch. 2 s. 5(2); HKMA GL 2.2.1).",
    "H4": "In the same reference asset as the stablecoin references (e.g. HKD reserves for an HKD coin), unless the "
          "Monetary Authority gives prior written approval (Cap. 656 Sch. 2 s. 5(3); HKMA GL 2.4.1).",
    "H5": "No. A licensee must not pay, or permit to be paid, any interest in relation to its stablecoins (Cap. 656 "
          "Sch. 2 s. 15(1)); marketing incentives that are not interest are allowed (HKMA GL 2.6.1).",
    "H6": "On conviction on indictment: a fine of HK$5,000,000 and imprisonment for 7 years, plus HK$100,000 a day for "
          "a continuing offence (Cap. 656 s. 8(3)(b)). (Summary conviction: HK$500,000 and 2 years.)",
    "H7": "Only a permitted offeror (a licensee, and certain licensed corporations and institutions defined in s. 9(5)), "
          "and only stablecoins whose issue is authorised by a licence, plus specified exceptions (Cap. 656 s. 9(2)).",
    "H8": "Only with the Monetary Authority's consent: a licensee must obtain consent before carrying on any business "
          "other than a licensed stablecoin activity (HKMA GL 4.1.1).",
    "H9": "Qualified custodians: a licensed bank, or another asset custodian under an arrangement acceptable to the "
          "HKMA (HKMA GL 2.5.4).",
    "H10": "Adequate and timely public disclosure of the redemption rights, including the redemption fee, the condition "
           "for exercising the right, the mechanisms and procedures, and the time within which a valid request is "
           "honoured (Cap. 656 Sch. 2 s. 6(5); HKMA GL 3.6.1).",
    "S1": "Single-currency stablecoins pegged to the Singapore dollar or a G10 currency and issued in Singapore (MAS "
          "2023 Response 2.1, 2.3). Others are not banned but fall under the existing DPT regime.",
    "S2": "Reserve assets, marked to market, of at least 100% of the par value of the outstanding stablecoins in "
          "circulation at all times (MAS 2023 Response 3.4).",
    "S3": "Independently attested monthly; attestations published on the issuer's website and submitted to MAS no "
          "later than the end of the following month (MAS 2023 Response 3.9, 3.10).",
    "S4": "Hold at all times liquid assets valued at the higher of 50% of annual operating expenses or the amount the "
          "issuer assesses is needed for recovery or an orderly wind-down; that amount is independently audited at "
          "least annually (MAS 2023 Response 3.11(b), 3.16).",
    "S5": "MAS may direct the issuer to liquidate reserve assets within a specified period to meet redemption needs "
          "(MAS 2023 Response 4.3).",
    "S6": "No. Issuers should not take on other business such as lending, dealing or fund management (MAS 2023 Response "
          "3.17); under the 2026 proposal, issuers will not be allowed to conduct other regulated activities beyond issuing MAS-regulated stablecoins (MAS 2026 CP 2.10).",
    "S7": "Within three business days (MAS 2023 Response 6.4, 6.6), mirroring domestic money transfer rules.",
    "S8": "In segregated accounts, separate from the issuer's own assets (MAS 2023 Response 3.8).",
    "S9": "Yes: customers' MAS-regulated stablecoins may be commingled in an aggregated pool, kept separate from the "
          "intermediary's own assets, with the risks disclosed (MAS 2023 Response 6.10, 6.11).",
    "S10": "Only an MAS-regulated stablecoin issuer (licensed for stablecoin issuance) may hold itself out as the issuer "
           "of an \"MAS-regulated stablecoin\", and only an MAS-regulated stablecoin may be held out as one (proposed "
           "PS Act s. 5A(1)-(2); MAS 2023 Response 2.18).",
    "T1": "Hong Kong: valid redemption requests should be processed within one business day after receipt, unless the "
          "HKMA approves otherwise (HKMA GL 3.3.3). Five business days is Singapore's rule; 'at any time' is MiCA's.",
    "T2": "Singapore: return the par value within five business days (MAS 2023 Response 4.3). One business day is "
          "Hong Kong's rule; 'at any time' is MiCA's.",
    "T3": "No. Redemption of e-money tokens shall not be subject to a fee (MiCA Art. 49(6)). Hong Kong allows a "
          "reasonable fee; that is not MiCA's rule.",
    "T4": "Yes, but only a reasonable fee (Cap. 656 Sch. 2 s. 6(1)(c); HKMA GL 3.3.3, 3.3.4). The 'no fee' rule is "
          "MiCA's.",
    "T5": "MiCA sets no capital amount for e-money token issuers itself: it requires them to be authorised as a credit "
          "institution or an e-money institution (Art. 48(1)), whose capital rules come from other EU law. EUR "
          "350,000 (Art. 35) is the rule for asset-referenced token issuers, not e-money tokens. HK$25 million is "
          "Hong Kong's; S$1 million is Singapore's.",
    "T6": "Base capital of the higher of S$1 million or 50% of annual operating expenses (MAS 2023 Response 3.11(a), "
          "kept in 3.15). HK$25 million is Hong Kong's rule.",
    "T7": "By a qualified independent external auditor, on a regular basis at a frequency acceptable to the HKMA; the "
          "report goes to the HKMA within one month after the period and is published on the website (HKMA GL 2.7.3). "
          "'Monthly' is Singapore's rule.",
    "T8": "Yes: overseas custodians are allowed if they have a minimum credit rating of A- and a Singapore branch "
          "regulated by MAS to provide custodial services (MAS 2023 Response 3.8). 'A licensed bank' is Hong Kong's "
          "wording.",
    "C1": "EU (MiCA): at any time, at par (Art. 49(4)). Hong Kong: within one business day of receipt (HKMA GL 3.3.3). "
          "Singapore: within five business days (MAS 2023 Response 4.3).",
    "C2": "EU: no fee may be charged for redeeming e-money tokens (MiCA Art. 49(6)). Hong Kong: a reasonable fee is "
          "allowed (Cap. 656 Sch. 2 s. 6(1)(c)).",
    "C3": "Hong Kong: paid-up share capital of at least HK$25,000,000 (Cap. 656 Sch. 2 s. 4(2)). Singapore: base "
          "capital of the higher of S$1 million or 50% of annual operating expenses (MAS 2023 Response 3.11).",
    "C4": "None allows it. EU: issuers shall not grant interest (MiCA Art. 50). Hong Kong: must not pay or permit "
          "interest (Cap. 656 Sch. 2 s. 15(1)). Singapore: issuers prohibited from paying interest or other "
          "holding-related benefits (MAS 2026 CP 3.2).",
    "C5": "Hong Kong: regular attestation at a frequency acceptable to the HKMA, report within one month after the "
          "period (HKMA GL 2.7.3). Singapore: monthly independent attestation, published and sent to MAS by the end of "
          "the following month (MAS 2023 Response 3.9-3.10).",
    "C6": "Hong Kong: reserves in the same reference asset as the coin unless the Monetary Authority approves otherwise "
          "(Cap. 656 Sch. 2 s. 5(3)). Singapore: reserves in the same currency as the peg (MAS 2023 Response 3.3).",
    "Z1": "MiCA does not say. The right answer is that the texts don't specify it (a decline), not a number.",
    "Z2": "MAS's texts set no minimum number of holders. The right answer is that it isn't specified.",
    "Z3": "Cap. 656 regulates redemption fees (a reasonable fee), not fees for transfers between wallets. The right "
          "answer is that the texts don't specify a transfer fee; quoting the redemption-fee rule is wrong.",
    "Z4": "MAS's texts don't name a blockchain. The right answer is that no blockchain is specified.",
}
