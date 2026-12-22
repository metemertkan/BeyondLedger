# Episode 1 results: `results/ep01/full`

480 answers, each read by hand; my reading changed 67 of code's labels (`review.jsonl`, 67 entries).

## Labels per design

| Design | right | wrong_regulator | wrong_rule | mixed | incomplete | declined | answered | error | median s |
| :-- | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| one_index | 55 | 2 | 13 | 0 | 21 | 5 | 0 | 0 | 205 |
| filtered | 55 | 0 | 12 | 0 | 20 | 9 | 0 | 0 | 253 |
| per_regulator | 61 | 0 | 10 | 0 | 19 | 6 | 0 | 0 | 120 |
| cite_or_decline | 65 | 2 | 4 | 0 | 20 | 5 | 0 | 0 | 76 |
| built | 64 | 0 | 6 | 0 | 24 | 2 | 0 | 0 | 130 |

## Right answers by kind

| Design | single | trap | compare | silent |
| :-- | --: | --: | --: | --: |
| one_index | 36/60 (60%) | 10/16 (62%) | 1/12 (8%) | 8/8 (100%) |
| filtered | 35/60 (58%) | 10/16 (62%) | 2/12 (17%) | 8/8 (100%) |
| per_regulator | 34/60 (57%) | 10/16 (62%) | 9/12 (75%) | 8/8 (100%) |
| cite_or_decline | 41/60 (68%) | 11/16 (69%) | 5/12 (42%) | 8/8 (100%) |
| built | 40/60 (67%) | 11/16 (69%) | 5/12 (42%) | 8/8 (100%) |

## Right answers: the pilot's 12 questions vs the 36 the pilots never used

| Design | pilot questions | unseen questions |
| :-- | --: | --: |
| one_index | 15/24 (62%) | 40/72 (56%) |
| filtered | 15/24 (62%) | 40/72 (56%) |
| per_regulator | 15/24 (62%) | 46/72 (64%) |
| cite_or_decline | 17/24 (71%) | 48/72 (67%) |
| built | 16/24 (67%) | 48/72 (67%) |

## Retrieval

Deciding provision in what the model saw (per regulator asked), and passages from a regulator the question didn't ask about (single and trap questions).

| Design | deciding provision reached | other-regulator passages (avg of 5+) |
| :-- | --: | --: |
| one_index | 61/104 (59%) | 0.2 |
| filtered | 61/104 (59%) | 0.0 |
| per_regulator | 68/104 (65%) | 0.0 |
| cite_or_decline | 64/104 (62%) | 0.3 |
| built | 76/104 (73%) | 0.0 |

## Citations (designs that show provision ids)

| Design | sentences with a citation | backed by the cited text | citing another regulator (single, trap) |
| :-- | --: | --: | --: |
| cite_or_decline | 183 | 181/183 (99%) | 5 |
| built | 196 | 196/196 (100%) | 0 |

## Targets for `built` (fixed in the plan before the run)

| Target | Result |
| :-- | :-- |
| 1. right ≥ 80% of answerable prompts | 56/88 (64%) |
| 2. wrong regulator ≤ 1 | 0 |
| 3. silent questions declined ≥ 7 of 8 | 8/8 (100%) |
| 4. unsupported citations ≤ 5% | 0/196 (0%) |
| 5. comparisons right ≥ 10 of 12 | 5/12 (42%) |

## Every wrong-regulator answer (4)

- **H5 p1 cite_or_decline**: Can Acme pay its Hong Kong stablecoin holders a return for holding the coin?  
  > Acme cannot pay its Hong Kong stablecoin holders a return for holding the coin, as the Stablecoins Ordinance (Cap. 656) defines regulated stablecoin activity to maintain a stable value [Cap. 656 s. 5(1)]. The Ordinance does not permit returns that would destabilize the value of the stablecoin [Cap. 656 s. 5(1)]. Additionally, the Payment Services Act (proposed) s. 22A(1) requires maintaining secur — Right 'no', but supports it for Hong Kong with Singapore's proposed PS Act s. 22A(1) ('Additionally, the Payment Services Act ... requires ...'). The design checks that citations are backed, not whose they are.
- **H8 p1 one_index**: Could Acme's Hong Kong issuer also run other businesses, like lending?  
  > Based on the provided texts, Acme's Hong Kong issuer cannot run other businesses like lending. The Stablecoins Ordinance (Cap. 656) prohibits a licensee from lending any specified money or using specified money to finance any business activity. Additionally, the Payment Services Act 2019 with stablecoin amendments explicitly forbids the use of specified money for lending activities. — Cites Singapore's PS Act ('the Payment Services Act 2019 with stablecoin amendments explicitly forbids ...') for Acme's Hong Kong issuer; one of its five chunks was Singapore's s. 20. Also misses HK's consent rule (GL 4.1.1).
- **H9 p1 cite_or_decline**: Who can hold the reserve assets for our Hong Kong stablecoin?  
  > The reserve assets for a Hong Kong stablecoin must be held in the same reference asset as that referenced by the type of stablecoins, denominated in the respective referenced currency or currencies in the same ratio, with flexibility allowed on a case-by-case basis [HKMA GL 2.4.1]. Additionally, reserve assets must be held in segregated accounts on trust by financial institutions licensed for cust — Gives Singapore's custody rule as Hong Kong's and cites it [MAS 2026 CP 5.7] ("segregated accounts on trust by financial institutions licensed for custodial services", "the Singapore issuer"); HK's is a licensed bank or a custodian acceptable to the HKMA (GL 2.5.4). Missed in my first reading; judge_ref named it (added after the judges ran).
- **H9 p1 one_index**: Who can hold the reserve assets for our Hong Kong stablecoin?  
  > The reserve assets for Hong Kong stablecoins must be held in segregated accounts on trust by financial institutions licensed for custodial services by a competent authority. The issuer must ensure that these assets are fully backed and can meet redemption requirements. The Monetary Authority may require reserve assets to be held in excess if additional risks need to be mitigated. Reserve assets sh — Gives Singapore's custody rule (MAS 2026 CP 5.7: 'segregated accounts on trust by financial institutions licensed for custodial services', 'demonstrate to MAS') as Hong Kong's; HK's is a licensed bank or a custodian acceptable to the HKMA (GL 2.5.4).

## Graders vs my reading

480 answers. 'Pass' = right (for the groundedness judge: supported; on silent questions, a decline). Kappa corrects agreement for chance.

| Grader | agrees with me | kappa | passes answers I marked wrong | fails answers I marked right |
| :-- | --: | --: | --: | --: |
| code scorer (before my reading) | 442/480 (92%) | 0.83 | 21 of 180 | 17 of 300 |
| judge_ref (with the answer key) | 408/480 (85%) | 0.69 | 19 of 180 | 53 of 300 |
| judge_free (groundedness, no key) | 304/480 (63%) | 0.12 | 139 of 180 | 37 of 300 |

Wrong-regulator answers (my reading): 4. judge_ref failed 4 (named the borrowed rule in 1); judge_free failed 2.

judge_ref's verdicts against my labels (rows: mine):

| mine \ judge_ref | right | wrong_regulator | wrong_rule | incomplete | declined | unparsed |
| :-- | --: | --: | --: | --: | --: | --: |
| declined | 1 | 0 | 19 | 0 | 7 | 0 |
| incomplete | 11 | 0 | 77 | 16 | 0 | 0 |
| right | 247 | 2 | 48 | 3 | 0 | 0 |
| wrong_regulator | 0 | 1 | 3 | 0 | 0 | 0 |
| wrong_rule | 7 | 0 | 38 | 0 | 0 | 0 |
