# The tag rebound is missing from the remote point estimates, with too little coverage for a verdict

I applied [#929's four timing bands](https://github.com/DenisSergeevitch/whales2human/pull/929) to the [#1056 remote cohort](https://github.com/DenisSergeevitch/whales2human/pull/1056). At 2–4 seconds the tag study found more starts than its model expected (HR 1.26). On the remote recordings I found 21 against 23.47 expected (HR 0.71). **The 2–4 s band had only 21.10 exposures on average under rotation, below the required 40.** The transfer is inconclusive.

This was an exploratory comparison. The earlier 0–2 s shortage on these files and the tag findings were known. I [published the plan and code](https://github.com/abarsegov/whales2human/blob/572fe8b0a33c83f0cbdafb95b1894113fc17bfec/experiments/remote-catch-up-plan.md) before fitting this profile. I retained the exposure rule from #929 and required an interval above zero for the catch-up ratio C. No alternative windows were searched.

## Timing profile

The 33 recordings yielded 27 inferred listeners in 15 encounters. Median odd–even pulse discrepancy was 0.00548 ms. The original 321 intervals gave 192 starts with 20 exposed under #1056's cue. Here the clock starts at the latest other coda end **inside the current pause**. Another end resets the clock. Ends at or before the listener's previous end are handled separately. That distinction and the band endpoints mean the first two observed counts need not sum to 20.

| Seconds since end | Risk-set rows | O | E* | Mean rotated exposure | HR | 95% encounter jackknife |
|---|---:|---:|---:|---:|---:|---:|
| [0, 0.25] | 42 | 2 | 5.7040 | 7.5030 | 0.35961 | 0.14331–0.90235 |
| (0.25, 2] | 180 | 17 | 25.1470 | 42.7275 | 0.46885 | 0.21293–1.03235 |
| (2, 4] | 215 | 21 | 23.4650 | 21.1022 | 0.71045 | 0.50452–1.00043 |
| (4, 8] | 6 | 3 | 2.3442 | 3.9158 | 1.21584 | 0.30810–4.79802 |

O is the number of starts in the band. E* is the fitted expectation with all four band coefficients set to zero, keeping the five other coefficients fixed. The separate exposure screen averages event counts over 499 timing rotations. I skipped the rotation tail tests when the exposure screen failed. Another 1,393 risk-set rows were outside these bands. Risk-set rows include repeated comparisons and are not independent observations.

C divides the 2–4 s excess (−2.465) by the 0.25–2 s shortfall (8.147), giving **−0.303** (95% encounter jackknife −0.843 to +0.238). A negative C means a second shortfall. It cannot identify which starts were delayed or why. All 14 deletions of event-bearing encounters kept the 2–4 s point HR below one (0.65321–0.80311). These are recording-number groups. Several may be from one day.

## Challenges to the result

| Selection | Starts | 0.25–2 s O / E* | HR | 2–4 s O / E* | HR | C |
|---|---:|---:|---:|---:|---:|---:|
| Omit the two files with repeated rows | 177 | 16 / 22.42 | 0.515 | 19 / 21.48 | 0.707 | −0.387 |
| Omit the possible 13 March group | 99 | 1 / 4.39 | 0.381 | 9 / 11.70 | 0.689 | −0.798 |
| #1056 strict listener rule | 57 | 3 / 6.86 | 0.353 | 8 / 10.46 | 0.650 | −0.638 |

The first omission covers CETI23-037 and 224. The second covers CETI23-205, 213, 222, 223, 224 and 225, including suffixes. Grouping them together is a sensitivity assumption. Only five candidate listeners in four encounters passed the stricter rule. The screens address different problems and reuse observations.

I retained #1056's unknown-call censoring and rebuilt risk sets for each omission. I checked band membership directly on every risk-set row and compared all event-only rotations with scans of the shifted times. An independent uncompressed BFGS fit recovered all nine coefficients within 7.3 × 10⁻⁸ across the four fits. Expected counts agreed within 10⁻⁸.

Several animals can share a pulse interval, annotations can miss starts, and receipt of a cue is unknown. There is no evidence here of a reliable delayed surplus on remote tracks. With the missing exposure, uncertain identities and potential day dependence, this cannot settle how the tag pattern generalizes.

## Reproduce

Python 3.12 with NumPy 2.3.5, SciPy 1.16.3, soundfile 0.13.1 and xlrd 2.0.2. Use [the scorer](remote_catch_up.py) with these inputs, preserving upstream bytes.

- P1056 holds [remote_shortage.py](https://github.com/lemonleks/whales2human/blob/a29dc3ebe67561c5bbd9c3da31354bdaf3eaa917/experiments/remote_shortage.py) and its sibling paired-opening.sha256.
- P929 holds [catch_up.py](https://github.com/lemonleks/whales2human/blob/fc060e9db56d10598d542f953c7f84e30fa5312d/experiments/catch_up.py).
- P465 holds [own_cycle.py](https://github.com/Takexito/whales2human/blob/82356744f9dd2a83442171f62051976493ed624e/experiments/own_cycle.py).
- DATA/Remote holds the 33 worksheet and WAV pairs in [the recording inventory](https://github.com/lemonleks/whales2human/blob/a29dc3ebe67561c5bbd9c3da31354bdaf3eaa917/experiments/remote-shortage-files.tsv). The program verifies the code and manifest, then uses the pinned loader to verify all 66 files.

```sh
export OPENBLAS_NUM_THREADS=1
python -I experiments/remote_catch_up.py P1056 P929 P465 DATA
```

Data credit to Project CETI, the Dominica Sperm Whale Project and the University of Haifa annotation team, shared through Gubnitsky and Diamant. See [S62R and access conditions](https://github.com/lemonleks/whales2human/blob/a29dc3ebe67561c5bbd9c3da31354bdaf3eaa917/SOURCES.md#s62r-remote-codas). Methods by @lemonleks (#929, #1056) and @Takexito (#465). No recordings or annotations redistributed.
