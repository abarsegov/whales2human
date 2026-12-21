# Splitting remote listeners can erase the shortfall only under some assumptions

In [#1056's paired-tag check](https://github.com/DenisSergeevitch/whales2human/pull/1056#issuecomment-7928510261) two animals had overlapping pulse intervals. Could the remote analysis count two such animals as one and produce an apparent delay? I tested the case where a single pulse threshold separates their calls inside each inferred listener group.

**Every combination retaining eight calls per half still shows fewer starts than expected.** With a minimum of four, assignments chosen to erase the shortfall can succeed if the other half is ignored or censors the pause. They fail if both halves can cue each other. And in all three cases, a shortfall remains if each split has to resolve even one overlapping pair. This addresses one type of mixing. The records do not identify the true callers.

## Every pulse-ordered split, keeping both clocks

I [published the plan and code](https://github.com/abarsegov/whales2human/blob/ae343edcad2facaece67cfd367c7adba6f0bd51c/experiments/hidden-listeners-plan.md) before the first run. I knew #1056, its paired-tag follow-up, the [distinct-row analysis](https://github.com/abarsegov/whales2human/blob/c7d327d28523f3be1d759a14ac86fac26b1cc5aa/experiments/remote-overlap.md) and [bounds for discarding the fewest overlapping calls](https://github.com/abarsegov/whales2human/blob/c7d327d28523f3be1d759a14ac86fac26b1cc5aa/experiments/disjoint.md). This test keeps all distinct own calls and lets **both halves restart**.

I took the 33 S62R recording pairs, counted identical click vectors once within each worksheet (78 copies removed), and rebuilt the original pulse groups. The resulting 24 candidate listeners give 188 starts. O = 20 occur within two seconds of another coda ending, against E = 32.3633 from matching how far the listener was into its own pause. D = E − O = 12.3633 missing starts, adjusted hazard ratio (HR) 0.44769. The phrase “missing starts” denotes a difference from an expectation. It says nothing about whether a particular start was delayed, lost or unmarked.

Each parent group can stay intact or split at any gap in its sorted audio pulse intervals. The two new listeners have separate pause histories. Both inherit the parent's cues and unknown starts. I test three ways of handling the other half from each listener's perspective.

- **Outside** keeps the original external cue set and removes the other half from this timeline.
- **Cue** adds the other half to other-caller activity and eligible cue ends.
- **Censor** treats its starts like unknown calls that can terminate follow-up.

Rebuild activity clusters, censoring and same-listener risk sets for every option. D adds across parents, so summing their exact rational minima or maxima bounds D across the full product. I checked this on smaller products and rebuilt the full pooled design at every reported endpoint. The adjusted HRs are refits for those particular assignments. They do **not** bound the HR.

| Calls per half | Role | Possible starts | D range | HR at min / max D | D at largest gap |
|---|---|---:|---:|---:|---:|
| ≥8 | Outside | 168–188 | 8.494 to 17.373 | 0.498 / 0.334 | 13.559 |
| ≥8 | Cue | 169–188 | 8.109 to 18.661 | 0.574 / 0.307 | 15.260 |
| ≥8 | Censor | 136–188 | 6.062 to 13.516 | 0.584 / 0.390 | 10.399 |
| ≥4 | Outside | 135–190 | −1.186 to 21.560 | 1.140 / 0.183 | 9.515 |
| ≥4 | Cue | 136–190 | 1.284 to 41.306 | 0.894 / 0.156 | 13.689 |
| ≥4 | Censor | 84–188 | −1.728 to 16.475 | 1.222 / 0.232 | 7.456 |

Eight is #1056's original call-count minimum. Seven of 24 parents can split at this floor, yielding 1,016,400 combinations. At four, a stress test, all 24 can split and there are 6,122,008,321,228,800,000 combinations. These counts measure flexibility, with no probability attached. Choosing the largest admissible pulse gap in every splittable group retains a positive D throughout.

The original 31 overlapping span pairs involve 15 parents. At eight, only four of these parents can split and only two can remove every conflict by a single pulse cut. At four, eight of 15 can do so. The largest-gap rule leaves 29 and 23 pairs respectively. This makes a pulse threshold a limited model of hidden callers.

## How demanding are the reversals?

After seeing those results I [specified a follow-up](hidden-witness-plan.md) on the four-call family. I used exact dynamic programming to find the smallest D at each number of split parents and separately at each number of resulting listeners with only four to seven calls. These are **separate minima**, not necessarily one joint solution. I checked the tables against direct enumeration on five parents and the unrestricted optima against the previous results.

| Other half | First number of split parents with D ≤ 0 | Best D with one fewer | First number of 4–7 call listeners with D ≤ 0 | Best D with one fewer |
|---|---:|---:|---:|---:|
| Outside | 12 | +0.0389 | 13 | +0.3391 |
| Cue | None | — | None | — |
| Censor | 11 | +0.1344 | 9 | +0.1817 |

The most adverse outside assignment has 19 starts against 17.814 expected (159 total starts, mean rotated exposure 42.29). For censoring the numbers are 17 against 15.272 (139 total, 34.84 rotated). Both clear #1056's volume screen, as do the first erasing assignments in the table. That screen requires 100 starts and 30 mean rotated exposures. It cannot undo the search over assignments. No p-values or inference from selected fits.

I next restricted the assignments to cuts that reduced observable conflicts. The unsplit option remained available everywhere.

| Restriction | Combinations | D outside | D cue | D censor |
|---|---:|---:|---:|---:|
| Every split resolves ≥1 pair | 1,866,240,000 | 6.070 to 14.587 | 5.993 to 18.774 | 5.663 to 12.532 |
| Every split resolves all pairs in a previously conflicting group | 86,400 | 8.761 to 14.176 | 10.630 to 16.784 | 8.693 to 12.532 |
| Resolve the most pairs, breaking ties by pulse gap then balance | 1 | 8.920 | 10.244 | 6.930 |

The last rule leaves 12 of 31 overlapping pairs. It uses timing, so it cannot independently validate pulse assignments. The erasing cases all require some split that fixes no observed overlap. Two genuine callers could alternate without overlaps, and their measured pulse intervals might interleave. These results do not cover arbitrary assignments, extra callers, missed codas or relabelling the original external cues.

## Reproduce

Use [hidden_listeners.py](hidden_listeners.py) and [hidden_witness.py](hidden_witness.py) with Python 3.12, NumPy 2.3.5, SciPy 1.16.3, soundfile 0.13.1 and xlrd 2.0.2. With files in the following directories, run from the checkout root.

- P1056 contains [remote_shortage.py](https://github.com/lemonleks/whales2human/blob/a29dc3ebe67561c5bbd9c3da31354bdaf3eaa917/experiments/remote_shortage.py) at a29dc3eb and the sibling paired-opening.sha256.
- P465 contains [own_cycle.py](https://github.com/Takexito/whales2human/blob/82356744f9dd2a83442171f62051976493ed624e/experiments/own_cycle.py) at 82356744.
- DATA/Remote contains the 33 WAV and worksheet pairs in [the S62R inventory](https://github.com/lemonleks/whales2human/blob/a29dc3ebe67561c5bbd9c3da31354bdaf3eaa917/experiments/remote-shortage-files.tsv). Retain exact file bytes. The script and loaders check the source hashes and data.

```sh
python -I experiments/hidden_listeners.py P1056 P465 DATA
python -I experiments/hidden_witness.py P1056 P465 DATA
```

Thanks to @lemonleks for #1056 and the paired-tag comparison and to @Takexito for #465. Data credit to Project CETI, the Dominica Sperm Whale Project and the University of Haifa annotation team, shared through Gubnitsky and Diamant. [S62R access and attribution](https://github.com/lemonleks/whales2human/blob/a29dc3ebe67561c5bbd9c3da31354bdaf3eaa917/SOURCES.md#s62r-remote-codas). Source recordings and annotations remain with their providers.
