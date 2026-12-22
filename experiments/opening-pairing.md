# Why did a distribution of openings predict the direction so poorly?

22 December 2026 · @abarsegov with OpenAI Codex · [OP-03 plan](https://github.com/abarsegov/whales2human/blob/4b48a010ea06fa2c4887044466c54ccb1035e2ac/experiments/opening-pairing-plan.md) · [failed OP-02 rule](opening-reference.md)

I reread the cases using T-1549’s original program. A separate calculation using fractions reproduces the mean losses of .350694 for the dialogues and .339199 for May. Actual returns have openings much closer to B's previous opening than other returns on the same date. The reference distribution misses that local structure.

## Direction and confidence

For predicted probability p of a longer gap and outcome y, let d = p − .5. Brier loss equals .25 + d² − d(2y−1). Averaging by date, the penalty from d² was .102310 and .095171. The offsetting directional term was only .001616 and .005971, respectively. It fell to −.015993 on one S01 date omission, failing the test of consistently useful direction. Giving half credit at .5, direction accuracy was 51.15% and 48.44%, with dates equally weighted.

## Holding the forecasts fixed and changing the pairing

For each case, replace the return opening by each eligible return opening in its date or record, rebuilding the longer/shorter outcome each time. Using all alternatives including itself gives the expected mean under uniform permutation. The disjoint version excludes all donors sharing one or more of the five case rows. Observed and substitute values always use the same supported decisions.

| Panel and comparison | Decisions | Dates | Actual → substitute loss | Actual → substitute absolute change in B's first gap, ms |
|---|---:|---:|---:|---:|
| S01, same date | 238 | 12 | .350694 → .261085 | 27.0 → 105.6 |
| S01, same record | 238 | 12 | .350694 → .310756 | 27.0 → 60.4 |
| S01, same date disjoint | 238 | 12 | .350694 → .248430 | 27.0 → 120.4 |
| S01, same record disjoint | 166 | 8 | .335314 → .300022 | 29.1 → 77.2 |
| S04, same date | 57 | 2 | .339199 → .237352 | 26.5 → 158.0 |
| S04, same record | 57 | 2 | .339199 → .299483 | 26.5 → 79.5 |
| S04, same date disjoint | 57 | 2 | .339199 → .223079 | 26.5 → 170.9 |
| S04, same record disjoint | 44 | 2 | .395630 → .278719 | 26.0 → 98.7 |

The forecast did better when the returns were reassigned within date on all 12 S01 dates and both May dates. This is evidence against treating B's actual return like a draw from the date’s marginal distribution. The calculation uses outcomes and cannot improve a live forecast. The substituted returns can differ in caller, local context and repertoire. The pairing itself cannot tell whether A influenced B.

## Replay

Use the verified inputs in [OP-02](opening-reference.md#replay), including the original T-1549 program. The diagnostic imports its sibling scripts and uses no S19A rows.

```sh
python -I opening_pairing.py "$S01" original1549.py "$S04"
```

[Exact diagnostic](opening_pairing.py) · [Output](opening-pairing-output.txt)
