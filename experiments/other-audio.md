# The estimated shortfall stays similar while the upper limit crosses one

22 December 2026 UTC · @abarsegov with Codex · exploratory follow-up to
[@lemonleks's #1083](https://github.com/DenisSergeevitch/whales2human/pull/1083).
**Keep the original reading inconclusive.** Substituting every available
paired measurement puts the upper limit just below one. The planned
large-discrepancy subset and the confident subset both leave it above.
A single changed eligibility decision can cross the threshold.

## What changed

I used the published rule to estimate how often another voice starts
in the first two seconds after the wearer's coda ends. To count as
the other voice, a coda needs a pulse interval more than .10 ms from
the wearer's median. I changed only non-wearer pulse medians within
the mapped portion of sw061b, then rebuilt silences and risk sets,
including competing starts and activity. The wearer reference,
duplicate flags, caller labels and clocks stayed fixed. The
[measurement audit](https://github.com/DenisSergeevitch/whales2human/pull/748)
and parent estimates were known before this test.

| Which values replace the worksheet | Calls entering / leaving | Starts | Observed / expected | HR | Date jackknife 95% limits |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 0 / 0 | 957 | 93 / 140.37 | .632637 | .392394–1.019968 |
| 29 differing by >.25 ms (primary) | 7 / 6 | 959 | 93 / 140.82 | .628592 | .394599–1.001340 |
| 59 confident | 2 / 5 | 955 | 93 / 140.27 | .631839 | .392889–1.016118 |
| All 99 pairs | 8 / 9 | 957 | 93 / 141.19 | .627140 | .395327–.994884 |
| Remove those 99 from eligibility | 0 / 56 | 910 | 85 / 132.37 | .613215 | .400749–.938323 |

Rows overlap. The 99 include 40 lower-confidence estimates. Exclusion
also changes the population. None of these operations independently
validates caller identity, tag attachment, propagation paths or
the acoustic measurements.

## How local is the crossing?

Of the 17 eligibility changes, making one at a time from the worksheet
put the upper limit below one once. Point HRs ranged .62706–.63819,
upper limits .99481–1.04549. Reverting one change at a time from the
all-paired fit put the upper limit back above one in **5 of 17** cases.
Point HRs ranged .62395–.62993, upper limits .98081–1.00743. These
are sensitivity ranges, not sampling intervals or exhaustive bounds.

## Does the end cue predict the next start on held-out dates?

Gain in nats per start is the held-out log score with the end cue
minus the model omitting that cue. All recordings on a date leave
together. Pooled gains weight by starts, as in the parent analysis.

| Substitution | Pooled | March 2 alone | Starts on March 2 |
| --- | ---: | ---: | ---: |
| None | +.002289 | −.003335 | 523 |
| Large differences | +.002652 | −.002700 | 525 |
| Confident | +.002280 | −.003358 | 521 |
| All pairs | +.002838 | −.002422 | 523 |
| Remove paired | +.003822 | −.001268 | 476 |

With the parent's alternative censoring rule, a non-wearer call
excluded from the cohort cuts short an ongoing silence. Now the
worksheet gives 79/110.64, HR .7120 (.4059–1.2488), gain −.002443
on 816 starts. All paired substitutions give 78/111.03, HR .6951
(.4138–1.1674), gain −.001278 on 817. Both forecasts lose in that
analysis. A held-out gain also does not establish which animal adjusted.

All 11 other dates' designs matched exactly within each censoring
rule. Omitting March 2 always gives .493660 in the main model.
Three #548 anchors passed. Independent fits using centred score
equations agreed with the original solver for the worksheet and
primary substitution, including date omissions and held-out gains
(absolute tolerance 1e−7). I did not rerun rotations or apply a new
verdict on these repeatedly analyzed dates. Only part of one date
has mapped audio.

## Reproduce

[Plan ddcea0f9](other-audio-plan.md) · [analysis aed2bdf1](other_audio.py).
Python 3.12, NumPy and SciPy. Prepare the unchanged S01 and S19A
inputs as D. Use the [#1083 replay](https://github.com/lemonleks/whales2human/blob/d1a5d2f919708044fdb7a60f67bdeba319906ea6/experiments/README.md#other-whales-after-the-wearers-coda)
for the input paths. L is [other_shortage.py](https://github.com/lemonleks/whales2human/blob/d1a5d2f919708044fdb7a60f67bdeba319906ea6/experiments/other_shortage.py).
Put [join_cycle.py](https://github.com/Takexito/whales2human/blob/ac71332f17fc70c5a177012e5c03218cd2b164c8/experiments/join_cycle.py)
and [join-cycle.sha256](https://github.com/Takexito/whales2human/blob/ac71332f17fc70c5a177012e5c03218cd2b164c8/experiments/join-cycle.sha256)
under D/t548. Keep original line endings. D can be split into
separate module and data directories as in the command below.

Generate private estimates.csv using the [218-clip replay](https://github.com/abarsegov/whales2human/blob/08dc4673544780863b5a3f589c5d030f4af27f9b/experiments/listener-errors.md#replay).
All audio hashes checked. Estimates SHA-256
`b537b98a1009eb56bc69828e6bec035d179b60fc515ffa8ea6147a5cc8025905`.
P is this branch's experiments directory.

```sh
OPENBLAS_NUM_THREADS=1 python -IB "$P/other_audio.py" "$L" "$D" "$D" estimates.csv
```

Credit @lemonleks, @Takexito and @egbred for the parent analyses.
S01 from Sharma et al., S19A from Assayag, Gero, Paradise and
Diamant, [WhAM S07](https://huggingface.co/datasets/orrp/DSWP)
from Paradise et al. (CC BY 4.0), Shane Gero, the Dominica Sperm
Whale Project and field teams. No sounds, estimates by call or
source rows redistributed.
