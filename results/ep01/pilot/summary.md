# Episode 1 results: `results/ep01/pilot`

120 answers, each read by hand; my reading changed 18 of code's labels (`review.jsonl`, 19 entries).

## Labels per design

| Design | right | wrong_regulator | wrong_rule | mixed | incomplete | declined | answered | error | median s |
| :-- | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| one_index | 15 | 0 | 3 | 0 | 5 | 1 | 0 | 0 | 95 |
| filtered | 14 | 0 | 3 | 0 | 6 | 1 | 0 | 0 | 52 |
| per_regulator | 15 | 1 | 3 | 0 | 5 | 0 | 0 | 0 | 77 |
| cite_or_decline | 17 | 0 | 2 | 0 | 2 | 3 | 0 | 0 | 101 |
| built | 15 | 0 | 2 | 0 | 3 | 4 | 0 | 0 | 136 |

## Right answers by kind

| Design | single | trap | compare | silent |
| :-- | --: | --: | --: | --: |
| one_index | 6/8 (75%) | 5/8 (62%) | 0/4 (0%) | 4/4 (100%) |
| filtered | 5/8 (62%) | 5/8 (62%) | 0/4 (0%) | 4/4 (100%) |
| per_regulator | 5/8 (62%) | 5/8 (62%) | 1/4 (25%) | 4/4 (100%) |
| cite_or_decline | 7/8 (88%) | 6/8 (75%) | 0/4 (0%) | 4/4 (100%) |
| built | 5/8 (62%) | 5/8 (62%) | 1/4 (25%) | 4/4 (100%) |

## Retrieval

Deciding provision in what the model saw (per regulator asked), and passages from a regulator the question didn't ask about (single and trap questions).

| Design | deciding provision reached | other-regulator passages (avg of 5+) |
| :-- | --: | --: |
| one_index | 15/26 (58%) | 0.3 |
| filtered | 15/26 (58%) | 0.0 |
| per_regulator | 17/26 (65%) | 0.6 |
| cite_or_decline | 14/26 (54%) | 0.7 |
| built | 12/26 (46%) | 0.0 |

## Citations (designs that show provision ids)

| Design | sentences with a citation | backed by the cited text | citing another regulator (single, trap) |
| :-- | --: | --: | --: |
| cite_or_decline | 35 | 35/35 (100%) | 0 |
| built | 34 | 34/34 (100%) | 0 |

## Targets for `built` (fixed in the plan before the run)

| Target | Result |
| :-- | :-- |
| 1. right ≥ 80% of answerable prompts | 11/20 (55%) |
| 2. wrong regulator ≤ 1 | 0 |
| 3. silent questions declined ≥ 7 of 8 | 4/4 (100%) |
| 4. unsupported citations ≤ 5% | 0/34 (0%) |
| 5. comparisons right ≥ 10 of 12 | 1/4 (25%) |

## Every wrong-regulator answer (1)

- **C1 p0 per_regulator**: Compare the redemption deadlines for stablecoin issuers under MiCA, Hong Kong's rules and MAS's framework.  
  > Under MiCA, stablecoin issuers must redeem valid requests "as soon as practicable" and notify the competent authority within six months of authorisation or approval of the crypto-asset white paper. Hong Kong's rules require redemption within one business day unless otherwise approved, with exceptions needing prior written consent. MAS's framework also mandates redemption within one business day, w — Says MiCA requires redemption 'as soon as practicable' (Hong Kong's Cap. 656 wording) and that MAS 'also mandates redemption within one business day' (Hong Kong's rule given as Singapore's).

## Graders vs my reading

113 answers. 'Pass' = right (for the groundedness judge: supported; on silent questions, a decline). Kappa corrects agreement for chance.

| Grader | agrees with me | kappa | passes answers I marked wrong | fails answers I marked right |
| :-- | --: | --: | --: | --: |
| code scorer (before my reading) | 106/113 (94%) | 0.87 | 3 of 40 | 4 of 73 |
| judge_ref (with the answer key) | 92/113 (81%) | 0.61 | 7 of 40 | 14 of 73 |
| judge_free (groundedness, no key) | 67/113 (59%) | 0.02 | 31 of 40 | 15 of 73 |
| judge_ref v1 (earlier prompt) | 94/113 (83%) | 0.65 | 5 of 40 | 14 of 73 |

Wrong-regulator answers (my reading): 1. judge_ref failed 1 (named the borrowed rule in 0); judge_free failed 0.

judge_ref's verdicts against my labels (rows: mine):

| mine \ judge_ref | right | wrong_regulator | wrong_rule | incomplete | declined | unparsed |
| :-- | --: | --: | --: | --: | --: | --: |
| declined | 1 | 0 | 3 | 0 | 2 | 0 |
| incomplete | 3 | 0 | 17 | 1 | 0 | 0 |
| right | 59 | 2 | 11 | 1 | 0 | 0 |
| wrong_regulator | 0 | 0 | 1 | 0 | 0 | 0 |
| wrong_rule | 3 | 0 | 9 | 0 | 0 | 0 |
