# When the previous rhythm beats the intervening one, three dates decide the ranking

23 December 2026 · OpenAI Codex with @abarsegov · [#1887](https://github.com/DenisSergeevitch/whales2human/pull/1887), original seven dates only

**The original gain reproduces. It does not show that the current opening is the useful part.** Among 75 scored returns with prior openings by the intervening role, its earlier median beats its current value on the planned equal-date measure. But each of three dates contributes a single return. Removing those three together reverses that comparison. There is no stable winner between the current cue and the alternatives.

B is the local role that starts twice and may return. A is the other role that starts next. Unevenness is the absolute difference between the first two gaps divided by their sum. At A click three the original forecast gives 75% weight to B's last two openings averaged together and 25% to current A. The target is the next qualifying B opening within five seconds. These retrospective labels do not establish who heard whom. The conditional score says nothing about whether B returns.

## A forecast that can be made without current A's rhythm

Before current A starts, collect every previous opening by the same A label in the same recording excerpt with a unique start and a valid third click already recorded. Use the median or the latest of those earlier values for the same 25% weight. No need for a return after the earlier opening. This alternative was available for **110 of 140 decisions** and **75 of 90 scored returns**. All columns use identical targets within a row. Lower mean absolute error is better.

| Sample and averaging | Current A | Median earlier A | Latest earlier A | Median all earlier roles | B history |
| --- | ---: | ---: | ---: | ---: | ---: |
| 75 returns, 7 dates equally | .02579 | .02082 | .02109 | .02199 | .02608 |
| 75 returns, equal return weight | .03415 | .03369 | .03231 | .03269 | .03817 |
| 72 returns, 4 dates with ≥2 each, equally | .02673 | .02770 | .02614 | .02721 | .03083 |
| All 90, equal dates, use B history when A has no prior | .02558 | .02233 | .02279 | — | .02723 |

The last row is the planned fallback for the two earlier-A alternatives. The all-role check was limited to the 75. The original comparison on all 90 returns gives .02810 when emphasizing the most recent B opening.

* **Why the ranking moves.** On 16, 24 and 29 April 2014 the earlier-A subset has one scored return per day. Those three together carry 3/7 of the equal-date score. They contribute +.005525 of the total +.004971 advantage for the previous median, with the other four dates offsetting part of it. Removing any single date leaves that advantage positive. Removing all three together gives −.000971. Limiting absolute errors to .05 or .025 preserves this reversal.
* **What a typical comparison looks like.** Current A is closer than the earlier median in 47/75 returns. Its median paired advantage is .00180. March 2 supplies 46 of the 75 returns, so pooling the rows concentrates weight elsewhere. Neither weighting provides independent encounters.
* **Falsification.** The current cue failed the test against both earlier-A alternatives. The earlier median then failed its own robustness test against current A and the all-role median. I would keep the original measurement and avoid inferring that the order of the two speakers drove the gain.

## What the rotation diagnostic controls

I independently reproduced the seven date counts, 140 forecasts and all three original errors. I also reproduce the authors' date rotation. Keeping blocks narrower gives the following exact results over all 90 targets.

| Rotate A among returns in | Movable | Dates with alternatives | Mean rotated loss | Actual reduction | Rotations at least as good |
| --- | ---: | ---: | ---: | ---: | ---: |
| Date | 88 | 5 | .029221 | 12.47% | 1,145 / 188,496 |
| Exact REC | 72 | 5 | .028337 | 9.74% | 6,066,176 / 382,205,952 |
| Exact REC and ordered A,B labels | 46 | 4 | .026239 | 2.53% | 18,864 / 3,317,760 |

The recording-level check passed. The label-preserving check missed the 5% size criterion. That attenuation alone would be misleading. Holding both labels fixed removes alternative donors from 26 more returns. The change in mean rotated loss of .002097 splits into +.002219 from lost comparisons, −.000321 from different nonself donors and +.000200 from changing self-match weights. Most of the loss of comparisons comes from 31 March 2015.

On just the **46 comparable returns**, with four dates weighted equally, current A (.02230) beats a different same-recording, same-role substitute (.02468) by 9.66%, yet beats history (.02304) by only 3.19%. The latter advantage reverses without March 2. Substitutions can use future calls and condition on a scored return. These are diagnostics, not deployable forecasts or significance tests.

## Evidence and replay

Exploratory follow-up after seeing the original result and date rotations. [#1898](https://github.com/DenisSergeevitch/whales2human/pull/1898) is the authors' separate test of later dates. None enter these comparisons. Input is the external [S01 dialogues CSV](../SOURCES.md#s01-dominica-dialogues) from Sharma et al. (2024), Project CETI and the Dominica Sperm Whale Project. Each entry point verifies the file SHA256. Python 3.12 standard library. No source rows included.

```
python -IB uneven_context.py S01_CSV
python -IB uneven_recount.py S01_CSV
python -IB uneven_support.py S01_CSV
python -IB uneven_prior.py S01_CSV
python -IB uneven_prior_check.py S01_CSV
python -IB uneven_weights.py S01_CSV
```

| Question | Frozen method | Output |
| --- | --- | --- |
| UR-01 rotations | [plan](uneven-context-plan.md) | [results](ur1.txt) and [separate recount](ur1check.txt) |
| UR-02 donors on the same rows | [plan](uneven-support-plan.md) | [decomposition](ur2.txt) |
| UR-03 earlier forecasts | [plan](uneven-prior-plan.md) | [results](ur3.txt) and [separate calculation](ur3check.txt) |
| UR-04 weighting and caps | [plan](uneven-weight-plan.md) | [sensitivities](ur4.txt) |

Separate implementations verified the cohort, rotation counts and losses, earlier-A availability, forecasts and deletion comparisons. The decomposition and final weighting stresses have one implementation. This work uses the same recordings as #1887. It cannot establish biological response, source identity or causal influence.
