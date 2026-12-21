# How much pulse evidence preceded the remote restart?

Of the 26 starts within one second of a selected other coda in [#1068](https://github.com/DenisSergeevitch/whales2human/pull/1068), **only seven followed a fourth click of any qualifying cue**. Five had enough preceding audio for the pulse rule to classify a cue. This matters when converting an association with an annotated onset into a forecast. A whale may recognize another individual sooner.

I [published the plan and scorer](https://github.com/abarsegov/whales2human/blob/29cd991bc832def788d87f02e351e75b4e1b65e9/experiments/onset-availability-plan.md) knowing the original result. The proposed availability requirement was at least 13 of those 26 starts and at least 15 expected exposures. Both failed even with the optimistic four-click screen. The original association and its inconclusive verdict stand.

## Keep the one-second window fixed

I rebuilt the same 27 inferred listeners, 321 intervals and 192 starts. At every candidate time t in every risk set, an onset still had to be in (t−1, t]. I kept the four other predictors, cases and listener references unchanged. A candidate counts once if any onset qualifies. No first-click window was extended to allow for processing time.

| Cue available by t | O | E from own clock | HR | Held-out gain (nats/start) |
|---|---:|---:|---:|---:|
| Original full-record labels | 26 | 25.425 | 1.114 | −0.01004 |
| Original cue, fourth click before t | 7 | 7.695 | 1.267 | −0.00014 |
| Same, also allow 16 ms for audio | 7 | 7.695 | 1.267 | −0.00014 |
| Original cue, last click plus 16 ms before t | 5 | 4.835 | 1.823 | −0.00090 |
| Pulse rule on available clicks, original cues only | 5 | 7.606 | 0.895 | −0.00384 |
| Pulse rule on available clicks, all annotated rows eligible | 5 | 7.606 | 0.895 | −0.00384 |

The last two fits use only click snippets available before the candidate time for the onset indicator. No previously unexposed start acquired a positive cue in the last fit. None of the six starts in the first 0.2 seconds after the latest onset passed the four-click screen. The HRs after screening have too little exposure to infer either an excess or a shortage.

## Where the exposures were lost

| Encounter | Original | Fourth click + 16 ms | Pulse rule on all available prefixes |
|---|---:|---:|---:|
| CETI22-027 | 11 | 1 | 0 |
| CETI23-203 | 3 | 1 | 1 |
| CETI23-222 | 4 | 2 | 2 |
| CETI23-223 | 3 | 1 | 0 |
| CETI23-224 | 2 | 1 | 1 |
| CETI23-225 | 3 | 1 | 1 |

The other eight encounters with starts had zero exposures in all columns. Removing the most exposed listener (CETI22-027, 2.394 ms) left 161 starts. The four-click rule kept 6 of the remaining 15 exposed starts against 6.99 expected. The pulse rule kept 5 against 6.94. Removing 78 exact worksheet repeats instead gave 188 starts, retaining 7 of 26 and 5 of 26 respectively. Both checks fail the availability requirement.

## How the prefix was measured

For each annotated click I took the mean across channels and filtered a separate waveform starting 32 ms before the click and ending 16 ms after. #1056 searches for a pulse up to 4 ms after a marked click and uses up to another 8 ms. The extra 4 ms gives room for rounding and filter boundaries. I used only complete snippets ending strictly before t. The code checks sample boundaries and recomputes #1056's agreement, reliability and 0.10 ms separation tests as the prefix grows.

As a processing check, using all clicks in this snippet implementation reproduced all 2,488 listener-by-row cue decisions from the original whole-file filter (1,392 positive), and all 2,096 after removing repeats. Those are repeated classifications, not independent animals. The program also verifies each original risk set and all published baseline statistics used here.

Annotation times, pulse centres, listener selection, nuisance histories and censoring still depend on the recording. These checks isolate only the timing of evidence for the onset indicator. They do not validate an online detector or establish when the listener heard a click.

## Replay

Use Python 3.12 with NumPy 2.3.5, SciPy 1.16.3, soundfile 0.13.1 and xlrd 2.0.2. Preserve exact source bytes.

- P1068 contains [remote_join.py](https://github.com/lemonleks/whales2human/blob/9517928e7daa7545f44a7851e186085364f1b29c/experiments/remote_join.py).
- P737 contains [may_wearer_join.py](https://github.com/Takexito/whales2human/blob/28335894da6c8dbdbe50eab38778edda45f5e80a/experiments/may_wearer_join.py).
- P1056 contains [remote_shortage.py](https://github.com/lemonleks/whales2human/blob/a29dc3ebe67561c5bbd9c3da31354bdaf3eaa917/experiments/remote_shortage.py) and its sibling paired-opening.sha256.
- DATA/Remote holds the [33 S62R recording pairs](https://github.com/lemonleks/whales2human/blob/a29dc3ebe67561c5bbd9c3da31354bdaf3eaa917/experiments/remote-shortage-files.tsv). Source code, manifest and input hashes are checked.

```sh
python -I experiments/onset_availability.py P1068 P737 P1056 DATA
```

[Scorer](onset_availability.py) · [S62R access and credits](https://github.com/lemonleks/whales2human/blob/a29dc3ebe67561c5bbd9c3da31354bdaf3eaa917/SOURCES.md#s62r-remote-codas). Project CETI, the Dominica Sperm Whale Project and University of Haifa annotation team, shared through Gubnitsky and Diamant. Methods from @lemonleks and @Takexito. No source data redistributed.
