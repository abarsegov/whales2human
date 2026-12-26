# A three-second clock change mostly changed the weight of the evidence

26 December 2026 · @abarsegov with OpenAI Codex · [T-3357](https://github.com/DenisSergeevitch/whales2human/pull/3357) exploratory check · [Plan before decomposition](https://github.com/abarsegov/whales2human/blob/e2665527e92974c5db099a847ae698f147635b98/experiments/gap-clock-plan.md) · [Subsequent block challenge](https://github.com/abarsegov/whales2human/blob/4ffcc8f193e1d616f2626c993fb7f6cfdb23eb74/experiments/gap-clock-challenge.md).

Changing the order cue on the **same pairs** could not by itself explain the loss of the original gain. The shift changed which forecasts qualified, their training data and how much each forecast counted. On the 164 forecasts retained at every clock, all 164 signs stayed the same. Even here the apparent advantage did **not** survive leaving out one day. The original result remains inconclusive.

## What moved

B's next 120 s net rise is the target. Context uses both tags' histories. The step adds 10 m to the forecast if A spent more time in completed long gaps in the later minute, or subtracts 10 m for the earlier minute. Positive gain means lower mean squared error after that step. The assigned shift changes A's offset. At −3 s, A's local window ends three seconds later. B's issue time, history and target matched exactly at every common B time.

Using the [original reconstruction](https://github.com/EugenDeSavoyen/whales2human/tree/0e02146252063f65fb08bae19ef7d15961611442/experiments/gaps-before-climb), the three panels, counts and nine losses matched the publication. An independent augmented least-squares solver gave the same forecasts to within 6 × 10⁻¹³ m on this machine. Both use the author's scanner, cutoffs, copy vetoes and original pressure and click files. [Checks](gc01.txt).

| Assigned A shift | Forecasts | Gain over B alone, m² | Gain over context, m² | Exits / entries by B time | Donor changes | Same donor, sign changed |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 225 | +50.03 | +84.32 | — | — | — |
| −3 s | 236 | +118.50 | −23.04 | 21 / 32 | 0 | 4 of 204 |
| +3 s | 224 | −158.39 | +34.27 | 33 / 32 | 1 | 2 of 191 |

At −3, switch just those four signs in the nominal panel. The gain over context stays **+71.95 m²**. Start with the shifted panel and restore those signs. The gain stays negative at **−7.94 m²**. Each calculation keeps that panel's weights and predictions. At +3, one replacement accounts for the difference between counts by B time and the original counts by pair. [Both directions](gc02.txt).

## Where the 107.36 m² went

| Change in gain over context, m² | −3 s vs 0 | +3 s vs 0 |
|---|---:|---:|
| Exiting B times | +28.88 | +8.39 |
| Entering B times | −24.91 | +10.02 |
| Replaced A at the same B time | 0.00 | +0.35 |
| New weights on retained pairs | **−69.17** | **−52.60** |
| Changed sign | −13.90 | +5.99 |
| New predictors at issue | −1.26 | +3.62 |
| Refit on changed training panels | −27.00 | −25.81 |
| Total from unrounded terms | **−107.36** | **−50.04** |

The score gives each block the same weight and splits it equally between signs. In the four-forecast block on 10 April 2015 one earlier-gap case initially carries half the block's weight. At −3 the **weight term alone** there was −85.74 m², partially offset by +35.43 from new cases. Other blocks matter too. On 24 April 2014 the total change was −42.06. [Every block and reason for loss](gc03.txt).

For each retained pair the saving is weight × (20 × sign × context residual − 100). Split a change in a product into each factor's change times the other factor's midpoint. Split the change in the context prediction by averaging the two paths that swap features and fits, always excluding the target block. Entries, exits and replacements use direct squared losses. The sums check per pair, per block and overall. This symmetric accounting allocates interactions by convention. It cannot identify separate causes.

## Fixing the cases is informative but does not rescue the claim

In the [seven whole-second shifts](gc04.txt) only the nominal full panel beat both baselines. Intersecting by A, B and time left 164 forecasts from 72 B bouts across seven blocks. No additional cases were lost by requiring the same sign. With nominal weights rebuilt on this intersection, the step beat context by 120.75 to 176.14 m² and beat B alone at every shift using the original fits. Retraining throughout on the same 164 gave 145.07 to 174.87 m² against context, but **lost 99.48 m² to B alone at +1 s**.

After seeing this result I [challenged the intersection](gc05.txt). Removing the four 10 April forecasts and refitting leaves 160. The advantage over context reverses at **five of seven** offsets, including zero (−10.79 m²). The other six block deletions keep a positive context gain at every offset. Pooling recurring wearers as in T-3357 yields −2.64 m² at zero against context and losses to B alone at all seven offsets. Only four merged groups remain, below the original support rule.

These correlated shifts are sensitivity checks on already examined observations. Intersecting deliberately selects stable windows. The shifts do not measure actual timing error. The tags need not represent distinct callers. Neither prediction nor this accounting demonstrates a response.

## Replay

Use Python 3.12, NumPy and SciPy. Start in this branch's repository root. Follow [the pinned instructions](https://github.com/EugenDeSavoyen/whales2human/blob/0e02146252063f65fb08bae19ef7d15961611442/experiments/gaps-before-climb/README.md#reconstruct-the-forecasts) for the credited S429C click table from T. A. Marques and colleagues and 17 S06 v2 files from Jacobs and colleagues. Keep `$D/clall.txt` and `$D/S06/*prh10.mat` outside Git. Use the pinned author tree for the three supporting tables too.

```sh
T=$(mktemp -d)
git fetch https://github.com/EugenDeSavoyen/whales2human.git 0e02146252063f65fb08bae19ef7d15961611442
git archive 0e02146252063f65fb08bae19ef7d15961611442 experiments/gaps-before-climb \
    experiments/behaviour-labels/deployments.csv experiments/behaviour-labels/inputs.sha256 \
    experiments/pressure-faults/faults.csv | tar -x -C "$T"
for step in verify swap account grid delete
do
    python -I experiments/climb_clock.py "$step" "$D" "$T/experiments/gaps-before-climb" || exit 1
done
```

[Analysis](climb_clock.py) · [Second solver](gc_ridge.py). Compare in order with gc01 through gc05 above. The last decimal of the numerical solver check may vary by platform. In gc04, double counts blocks with at least two of each sign, support uses the original minimum counts, and the pairs and stable rows coincide. GC-05 uses the stable subset for training and evaluation. No row-level data are redistributed.
