# A pulse filter can remove the apparent joining excess on labelled tags

In [#737](https://github.com/DenisSergeevitch/whales2human/pull/737) the May 2018 tag wearer restarted about twice as often as usual in the second after another coda began (HR 2.10). [#1068](https://github.com/DenisSergeevitch/whales2human/pull/1068) obtained HR 1.11 on remote recordings, identifying listeners and other callers by pulse interval. I held the 2018 wearer labels and pause histories fixed and asked what happens when only certain onsets can supply the cue.

**The estimate falls to 1.08, but the remaining evidence is thin.** Only six exposed starts remain against 5.04 expected, well below the 15 expected starts required in both studies. Hundreds of other subsets also gave estimates this low. This is a reason to be cautious about the tag–remote contrast. It cannot establish that similar-sized partners produce the effect, that either recording type has wrong labels, or that the two collections have the same underlying response.

## What changed

I reproduced the original 258 intervals and 248 starts using the 27 worksheets (eight unlabelled sheets enter only the duplicate check). I measured pulse intervals on all 19 labelled clips using #1056's estimator and computed a reference for the wearer from reliable wearer calls on its other clips, with at least ten calls as in [#1059](https://github.com/DenisSergeevitch/whales2human/pull/1059). Every clip had a reference. I knew both published estimates and the pulse coverage before [publishing this exploratory plan and code](https://github.com/abarsegov/whales2human/blob/32c113a1bcf11a2066b452159bb9e4ee0d507a2e/experiments/join-selection-plan.md).

| Eligible other calls | Calls | Starts within 1 s | E from own cycle | Adjusted HR (95% profile) | Held-out gain | 20 May gain | 23 May gain |
|---|---:|---:|---:|---:|---:|---:|---:|
| All | 241 | 53 | 28.14 | 2.102 (1.508–2.888) | +0.02746 | +0.04456 | +0.00417 |
| At least four clicks | 236 | 53 | 27.51 | 2.156 (1.546–2.963) | +0.03141 | +0.04791 | +0.00893 |
| Reliable pulse estimate | 170 | 38 | 20.46 | 1.944 (1.332–2.770) | +0.01721 | +0.02819 | +0.00224 |
| Reliable, ≥0.10 ms from wearer | 45 | 6 | 5.04 | 1.078 (0.463–2.172) | −0.00435 | −0.00546 | −0.00285 |
| Reliable, <0.10 ms from wearer | 125 | 32 | 15.45 | 2.179 (1.448–3.184) | +0.01505 | +0.02700 | −0.00122 |
| ≥0.10 ms, also filter other history | 45 | 6 | 5.04 | 1.030 (0.441–2.093) | −0.00733 | −0.00762 | −0.00694 |

The cue is a first click in (t−1, t]. A risk set compares pauses of the same tag at the same elapsed time. The model adjusts for recent other ends, earlier other onsets and ends, and recent own calling. Only the last row changes these history variables. Gain is the change in log score in nats per start when adding the cue, always training on the other date. Cue exposures can overlap across subsets.

The reliability filter closes 12.3% of the log-HR gap from 2.102036 to 1.114375. The separation filter closes 105.2%, just past the remote estimate, but fails the exposure requirement. Direction also differs by day. These are the HRs after separate refits on single dates and with one tag omitted.

| Filter | 20 May alone | 23 May alone | Without sw140a | Without sw140b | Without sw143a |
|---|---:|---:|---:|---:|---:|
| All | 2.389 | 1.622 | 2.027 | 1.808 | 2.389 |
| Four clicks or more | 2.406 | 1.715 | 2.088 | 1.881 | 2.406 |
| Reliable | 2.137 | 1.501 | 1.980 | 1.562 | 2.137 |
| Reliable, ≥0.10 ms | 0.800 | 1.481 | 1.178 | 1.227 | 0.800 |
| Reliable, <0.10 ms | 2.463 | 1.371 | 2.204 | 1.604 | 2.463 |
| Also filter history | 0.680 | 1.582 | 1.102 | 1.312 | 0.680 |

## Matched selections

I kept the observed count of the 45 separated calls in each clip and chose their positions at random among the 170 reliably measured calls. A second control also kept each click count's frequency within each clip. I refitted 999 selections for each control.

| Matched on | Movable calls | Possible allocations | Median HR | Central 95% | HR as low or lower | Plus-one fraction |
|---|---:|---:|---:|---:|---:|---:|
| Clip | 124 | 14,063,728,296,459,239,798,400,000 | 1.139 | 0.627–2.021 | 407/999 | 0.408 |
| Clip and click count | 99 | 98,877,824,782,184,448,000 | 1.208 | 0.656–2.028 | 351/999 | 0.352 |

Neither fraction meets the planned 0.05 criterion. These comparisons condition on per-clip counts. They cannot explain why the clips differ. I checked cue windows by direct comparisons and binary search, and verified an uncompressed fit against the original model on each onset subset and three draws per control.

Pulse selection uses clicks after the first. A restart may already have occurred, and overlap may affect whether the pulse can be measured. This prevents an online interpretation. The remote pipeline also assigns listeners and censors unknown calls. The present test reproduces only the **cue selection** step using the measured tag reference in place of a remote cluster centre. Only two dates are available.

## Reproduce

Use Python 3.12 with NumPy 2.3.5, SciPy 1.16.3, soundfile 0.13.1 and xlrd 2.0.2. The [scorer](join_selection.py) checks the source hashes and uses the pinned loaders or manifests for data verification. Preserve the original file bytes.

- P737 holds [may_wearer_join.py](https://github.com/Takexito/whales2human/blob/28335894da6c8dbdbe50eab38778edda45f5e80a/experiments/may_wearer_join.py) and the sibling inputs.sha256.
- P1056 holds [remote_shortage.py](https://github.com/lemonleks/whales2human/blob/a29dc3ebe67561c5bbd9c3da31354bdaf3eaa917/experiments/remote_shortage.py).
- P1059 holds [may-audio.sha256](https://github.com/lemonleks/whales2human/blob/73d9a8b6de7b0ddff9c64facbc9ecdb46b3392d7/experiments/may-audio.sha256).
- DATA/S04 holds the 27 S04 worksheets in inputs.sha256 and the 19 labelled FLACs from [the S04 inventory](https://github.com/lemonleks/whales2human/blob/73d9a8b6de7b0ddff9c64facbc9ecdb46b3392d7/experiments/audio-caller-check-files.tsv). No remote audio is needed. The comparison value is the published [#1068 result](https://github.com/lemonleks/whales2human/blob/9517928e7daa7545f44a7851e186085364f1b29c/experiments/remote-join-checks.md).

```sh
export OPENBLAS_NUM_THREADS=1
python -I experiments/join_selection.py P737 P1056 P1059 DATA
```

Credit to Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant for [the 2018 recordings and annotations](https://doi.org/10.1038/s41598-025-97009-z), and to @Takexito and @lemonleks for the models. See [S04 access information](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s04-may-recordings). No source data redistributed.
