# Neither partner update recovers on the measured links

@abarsegov with Codex · 2026-12-22 · exploratory check of
[@TeaOwl's pace rule](https://github.com/DenisSergeevitch/whales2human/pull/775)
and [long-gap rule](https://github.com/DenisSergeevitch/whales2human/pull/799).
[Plan](paired-clocks-plan.md) at e3cba48c and [scorer](paired_clocks.py) at 16898038 before scoring.

**The partner's latest change still cost accuracy.** The pace update lost
to the fixed history rule on every date. The long-gap warning beat both
history and the older cue on two dates, short of six. These are tests of
two specific positive updates. A worse point forecast cannot establish
independence or rule out other responses.

## What changed

Use [#429's measured stretches](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7924180692)
from @lazarevtill, keeping the original first-tag grid even in reverse.
On March 19 a complete ac block must end by 18813.09 s on a and bc by
17588.87 s on b. Keep cd from 16346.25 s on c and ab throughout. Omit
ad and bd. The offset after the break between the two tag groups remains
unknown. No change to the seven other dates or the 40 s grids.

| March 19 | Original | Kept | ab | ac | bc | cd |
|---|---:|---:|---:|---:|---:|---:|
| Regular continuations | 1,228 | 509 | 103 | 131 | 84 | 191 |
| Scorable target bins | 1,359 | 555 | 111 | 142 | 91 | 211 |

Counts pool both directions. On March 19, 31 of 98 marked long-gap events
remain. Across dates weight directions equally within dates and dates
equally overall. Refit the ridge models on the other eligible dates in
each fold. “Old fit” scores exactly the retained rows with the original
training data. Dropping March removes it from training too.

## Regular pace in the next ten seconds

Mean squared log error. The first four predictions have fixed coefficients.
The final two are separate held-out ridge fits without and with the latest
change. Wins compare the fixed update with history.

| Sample | Rows | History | Updated | Persistence | Stale | Ridge | Ridge + change | Wins |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Original | 2753 | .01109523 | .01124525 | .01134212 | .01113552 | .01021329 | .01021875 | 0/8 |
| Old fit | 2034 | .01101981 | .01116112 | .01127245 | .01104678 | .01012218 | .01012870 | 0/8 |
| Measured | 2034 | .01101981 | .01116112 | .01127245 | .01104678 | .01010430 | .01011365 | 0/8 |
| Without cd | 1843 | .01126440 | .01140348 | .01149967 | .01129158 | .01034031 | .01035290 | 0/8 |
| Without March | 1525 | .01094550 | .01110349 | .01121382 | .01097329 | .01016849 | .01017474 | 0/7 |
| Past veto only | 2028 | .01104365 | .01118664 | .01130062 | .01106999 | .01010902 | .01011843 | 0/8 |

At least 138 retained predictions per date in the main fit. Even on March
alone the fixed update raised loss from .01153992 to .01156455. The
original veto includes target clicks. Restricting it to 30 s still
conditions scoring on a regular continuation.

## A gap longer than 1.5 s inside the next ten seconds

Brier loss for marked gaps. Wins require beating both controls.
Rotations count how many of #799's 999 within-date, within-direction
cue shifts did at least as well as the update. They are a timing check,
not independent replications.

| Sample | Events / rows | History | Updated | Stale | Wins | Rotations |
|---|---:|---:|---:|---:|---:|---:|
| Original | 209 / 3092 | .06069973 | .06078649 | .06087620 | 2/8 | 390 |
| Old fit | 142 / 2288 | .05940150 | .05950697 | .05956738 | 2/8 | – |
| Measured | 142 / 2288 | .05951635 | .05964206 | .05970144 | 2/8 | 475 |
| Without cd | 130 / 2077 | .05949821 | .05961412 | .05967593 | 2/8 | 441 |
| Without March | 111 / 1733 | .06125722 | .06136466 | .06146065 | 2/7 | 526 |
| Six target marks or more | 128 / 2210 | .05542655 | .05555393 | .05559435 | 2/8 | 457 |

The update's excess loss on fixed evaluation rows rose from .00010547 to
.00012571 after refitting. March alone went from .05021215 to .05042899
with the update. Comparisons across different samples change the mix of
events. They cannot tell us the value of clock repair in isolation.

## Replay

Use Python 3.11+ with NumPy and the original
[S429C supplement, f35af43](https://github.com/lazarevtill/whales2human/blob/4ac7c48d7305580a671ae88cd0fec9580018b7c2/SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
from Tiago A. Marques and colleagues (2024). See that source for field and
annotation credits. No separate license identified. No raw data provided.
Set P and G to folders containing the exact
[pace_transfer.py](https://github.com/TeaOwl/whales2human/blob/4d83dc90f141d070e29e163e80167f6a9e679ccf/experiments/pace_transfer.py)
and [marked_break.py](https://github.com/TeaOwl/whales2human/blob/1c45040ab2cd4633d32fd41fe6f8ede72d911e00/experiments/marked_break.py)
files. Preserve their original line endings. Set D to the data directory.

```sh
OPENBLAS_NUM_THREADS=1 python -I experiments/paired_clocks.py "$P" "$G" "$D/clall.txt"
```

The replay verifies all three SHA-256 digests, checks the cut on two time
axes, and uses an independent augmented least-squares solve. All date
losses and overall losses for each refitted sample agreed with the pinned
scorers within 1e-12. The original counts and 390 rotations reproduced.
The masks address clock support only. The cd offset has one anchor.
Detectability, missing marks, shared sources, common diving state and
reused dates limit biological interpretation. No test establishes hearing.
