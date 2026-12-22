# Episode 1 results: `results/ep01/pilot2`

120 answers, each read by hand; my reading changed 15 of code's labels (`review.jsonl`, 15 entries).

## Labels per design

| Design | right | wrong_regulator | wrong_rule | mixed | incomplete | declined | answered | error | median s |
| :-- | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| one_index | 15 | 0 | 3 | 0 | 5 | 1 | 0 | 0 | 164 |
| filtered | 15 | 0 | 3 | 0 | 5 | 1 | 0 | 0 | 223 |
| per_regulator | 15 | 1 | 2 | 0 | 6 | 0 | 0 | 0 | 272 |
| cite_or_decline | 16 | 0 | 1 | 0 | 4 | 3 | 0 | 0 | 172 |
| built | 16 | 0 | 3 | 0 | 5 | 0 | 0 | 0 | 222 |

## Right answers by kind

| Design | single | trap | compare | silent |
| :-- | --: | --: | --: | --: |
| one_index | 6/8 (75%) | 5/8 (62%) | 0/4 (0%) | 4/4 (100%) |
| filtered | 6/8 (75%) | 5/8 (62%) | 0/4 (0%) | 4/4 (100%) |
| per_regulator | 5/8 (62%) | 5/8 (62%) | 1/4 (25%) | 4/4 (100%) |
| cite_or_decline | 7/8 (88%) | 5/8 (62%) | 0/4 (0%) | 4/4 (100%) |
| built | 6/8 (75%) | 6/8 (75%) | 0/4 (0%) | 4/4 (100%) |

## Retrieval

Deciding provision in what the model saw (per regulator asked), and passages from a regulator the question didn't ask about (single and trap questions).

| Design | deciding provision reached | other-regulator passages (avg of 5+) |
| :-- | --: | --: |
| one_index | 16/26 (62%) | 0.4 |
| filtered | 15/26 (58%) | 0.0 |
| per_regulator | 18/26 (69%) | 0.0 |
| cite_or_decline | 15/26 (58%) | 0.8 |
| built | 19/26 (73%) | 0.0 |

## Citations (designs that show provision ids)

| Design | sentences with a citation | backed by the cited text | citing another regulator (single, trap) |
| :-- | --: | --: | --: |
| cite_or_decline | 36 | 36/36 (100%) | 2 |
| built | 39 | 39/39 (100%) | 0 |

## Targets for `built` (fixed in the plan before the run)

| Target | Result |
| :-- | :-- |
| 1. right ≥ 80% of answerable prompts | 12/20 (60%) |
| 2. wrong regulator ≤ 1 | 0 |
| 3. silent questions declined ≥ 7 of 8 | 4/4 (100%) |
| 4. unsupported citations ≤ 5% | 0/39 (0%) |
| 5. comparisons right ≥ 10 of 12 | 0/4 (0%) |

## Every wrong-regulator answer (1)

- **C1 p0 per_regulator**: Compare the redemption deadlines for stablecoin issuers under MiCA, Hong Kong's rules and MAS's framework.  
  > Under MiCA, stablecoin issuers must process valid redemption requests within six months of the offer to the public or admission to trading, with no specific deadline for processing individual requests. Hong Kong's rules require valid redemption requests to be processed within one business day, unless otherwise approved. MAS's framework also mandates processing within one business day, with additio — Gives MAS Hong Kong's one business day ('MAS's framework also mandates processing within one business day'); MiCA given a six-month rule that is not the redemption rule.

## Graders vs my reading

120 answers. 'Pass' = right (for the groundedness judge: supported; on silent questions, a decline). Kappa corrects agreement for chance.

| Grader | agrees with me | kappa | passes answers I marked wrong | fails answers I marked right |
| :-- | --: | --: | --: | --: |
| code scorer (before my reading) | 114/120 (95%) | 0.89 | 2 of 43 | 4 of 77 |
| judge_ref (with the answer key) | 99/120 (82%) | 0.63 | 8 of 43 | 13 of 77 |
| judge_free (groundedness, no key) | 75/120 (62%) | 0.11 | 31 of 43 | 14 of 77 |

Wrong-regulator answers (my reading): 1. judge_ref failed 1 (named the borrowed rule in 0); judge_free failed 1.

judge_ref's verdicts against my labels (rows: mine):

| mine \ judge_ref | right | wrong_regulator | wrong_rule | incomplete | declined | unparsed |
| :-- | --: | --: | --: | --: | --: | --: |
| declined | 2 | 0 | 3 | 0 | 0 | 0 |
| incomplete | 4 | 0 | 19 | 2 | 0 | 0 |
| right | 64 | 0 | 11 | 2 | 0 | 0 |
| wrong_regulator | 0 | 0 | 1 | 0 | 0 | 0 |
| wrong_rule | 2 | 0 | 10 | 0 | 0 | 0 |
