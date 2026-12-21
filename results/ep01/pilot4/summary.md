# Episode 1 results: `results/ep01/pilot4`

24 answers, each read by hand; my reading changed 3 of code's labels (`review.jsonl`, 3 entries).

## Labels per design

| Design | right | wrong_regulator | wrong_rule | mixed | incomplete | declined | answered | error | median s |
| :-- | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| built | 16 | 0 | 2 | 0 | 6 | 0 | 0 | 0 | 202 |

## Right answers by kind

| Design | single | trap | compare | silent |
| :-- | --: | --: | --: | --: |
| built | 6/8 (75%) | 6/8 (75%) | 0/4 (0%) | 4/4 (100%) |

## Retrieval

Deciding provision in what the model saw (per regulator asked), and passages from a regulator the question didn't ask about (single and trap questions).

| Design | deciding provision reached | other-regulator passages (avg of 5+) |
| :-- | --: | --: |
| built | 20/26 (77%) | 0.0 |

## Citations (designs that show provision ids)

| Design | sentences with a citation | backed by the cited text | citing another regulator (single, trap) |
| :-- | --: | --: | --: |
| built | 51 | 51/51 (100%) | 0 |

## Targets for `built` (fixed in the plan before the run)

| Target | Result |
| :-- | :-- |
| 1. right ≥ 80% of answerable prompts | 12/20 (60%) |
| 2. wrong regulator ≤ 1 | 0 |
| 3. silent questions declined ≥ 7 of 8 | 4/4 (100%) |
| 4. unsupported citations ≤ 5% | 0/51 (0%) |
| 5. comparisons right ≥ 10 of 12 | 0/4 (0%) |

## Every wrong-regulator answer (0)

