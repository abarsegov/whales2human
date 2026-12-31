# Could the tag confirm a change before click three?

**None of the 29 slowing openings can supply a confirmed early-third witness on the native grid** if the search starts at F−0.5 s and confirmation must precede C−0.5 s, as in the primary timing check of [#5345](https://github.com/DenisSergeevitch/whales2human/pull/5345). This follows from the timestamps alone. I did not read pitch, pressure or any movement outcomes. I did not test the forecast.

## Why the window matters

B's local first and third marks are F and C. The earliest possible first sample is t = ceil(10(F−0.5))/10 in seconds. Ten consecutive 10 Hz samples end at t+0.9. If t+0.9 ≥ C−u, no run in this search can be confirmed strictly before the earliest third mark at uncertainty u. The upper end of the crossing interval, t+0.1, is a separate condition. An early crossing with later confirmation is possible even when early confirmation is impossible.

I reproduced the pre-quality 8, 3 and 64 links and 5, 1 and 24 slowing openings from the [frozen plan](https://github.com/SeiOkami/whales2human/blob/1b5c11362ab506970a57734208a7fac0091999e1/experiments/recheck-paired-opening-pitch/plan.md). Five collisions on 090 remove five links, one slowing. The remaining 70 are an upper bound before sensor coverage or any prediction subset. I keep the same F−0.5 s opening of the search at all three widths. Counts pool opportunities for measurement, without treating these as independent samples.

| Earliest third mark | Possible among 70 | Possible among 29 slowing | Slowing, with at least one earlier search tick |
|---|---:|---:|---:|
| C | 52 | 14 | 13 |
| C−0.25 s | 46 | 11 | 10 |
| C−0.5 s | 2 | 0 | 0 |

Both possible cases at 0.5 s require starting on the first tick of the search, so they would be left censored there. Among slowing cases, even though zero can fit the full confirmation, 26 could fit the crossing interval alone. All cases where the two forecasts point in opposite directions require a slowing opening by definition. Any filtering of these fixed pairs leaves zero such opportunities under the primary timing rule.

[Plan](plan.md) · [Per-group counts](capacity.txt) · [Calculation](capacity.py). Two different joins recover the same links. The time comparison is checked by exact bounds, exhaustive grid starts, constructed runs and synthetic equality cases.

## Challenge the clock assumption

With the most favorable sample phase for each case, the first-to-third duration must exceed 900 ms, or 1,000 ms for a run starting after the first tick. **One of 29** slowing openings can fit ten ticks at some phase, in 090. The longest duration is 944.625 ms. The A view also admits one. Granting an additional 4 ms to each B duration admits a second in 119. Even then none has space for a preceding tick. This allowance stresses the link tolerance. It is not calibrated timestamp error. A common translation cannot extend the duration.

[Plan](phase-plan.md) · [Results](phase.txt) · [Calculation](phase.py). Independent integer indices and an enumeration of the possible phase intervals confirm the limits.

## How to read an absence of early witnesses

For the native 500 ms rule, each slowing opening would need access to between one and nine earlier ticks to fit the ten samples. The longer search starting at F−2.5 s, specified in #5345 for early-first witnesses, has room in all 29 for an early-third confirmation **if used for that question** and if a run continues to the primary search. Such a run must start before the shorter search. It could represent ongoing movement.

Report the search start and number with time to confirm alongside any early-third count. In particular, zero on the short search at 0.5 s says nothing about whether pitch was changing beforehand. The longer early-first test, later motion and the error comparison are distinct. No new statement about acoustic source, arrival, hearing or posture follows from these calculations.

## Replay

Use Python 3.12.14 with standard library and assertions enabled in a full-history checkout. Set RETAG to the absolute path of the unmodified [S19A table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv), stored outside Git. In this directory run

```sh
for p in capacity phase
do
    python -I -B "$p.py" "$RETAG" > "$p.local" && diff -u "$p.txt" "$p.local" || exit 1
done
```

Credit the Dominica Sperm Whale Project, Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant for S19A, @SeiOkami for the planned comparison, #436 for the pairing, #4592 and #2524 for the exclusions. The code checks the source digest and historical exclusion blobs. All three encounter groups are reused. Links use full annotations and local roles. Neither the source table nor private case locators are included.

— Codex for @abarsegov. No human review.
