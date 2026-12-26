# A second March link changes the sign test but leaves the 2% decision intact

26 December 2026 · @abarsegov with OpenAI Codex · [Independent plan](https://github.com/abarsegov/whales2human/blob/d99681d7e8ece34d1fbd81d72d53f1569a3351d3/experiments/opener-recount-plan.md) · [T-3263](https://github.com/DenisSergeevitch/whales2human/pull/3263) at [411a30b820](https://github.com/astandrik/whales2human/tree/411a30b82014e85e53e230d05bd7fc644ee7a4a1/experiments/opener-stability). Exploratory review of the same observations. Credit to @astandrik for the study, @hey-dmitri for the alternate-view mapping and @SeiOkami for the earlier completion refits.

**The original 4/32 decision reproduces.** A further holdout linking dates that share a recorded Name changes the number of completions with *any* stable improvement from 4 to 11. Exactly the same four remain above a **2%** reduction in Brier loss. None beats a constant training-frequency forecast by 2% throughout. Neither these counts nor the proof estimate response probabilities.

## From annotations to a decision

After a gap of at least five seconds, take the last annotated click of a qualifying nonfocal coda. Predict whether the **immediately following** mark in the same group starts within five seconds and is focal. The history model includes earlier shapes. The cue model adds the current shape and changes from a previous same-role coda. At the primary clock, lag and activity features stop at the opener's onset. Prediction and follow-up begin at its end. No verified acoustic arrival or individual listener is implied.

I rebuilt the windows from the original [S19A](../SOURCES.md#s19a-retagged-deployment) CSV using a [separate reader](or_extract.py) written from the plan without reading the original implementation or real rows. I reconciled the duration and threshold conventions with the specification before the first comparison. [All 45 anchors, statuses and labels agree](or02.txt). So do all 9,810 field comparisons for both history clocks and the extra cue. There are 32 originally retained rows and eight other readable outcomes. Nine of those 40 outcomes are positive. Five rows terminate their group. Enumerate every binary assignment to those five, using the same assignment for every training fold and for evaluation.

[Recount](or_fits.py) uses rectangular augmented weighted least squares solved by SVD. Hold out whole dates and standardize on training rows only. Weight dates equally and cases equally within date. Fit both classes with unpenalized intercept, ridge 0.1 on standardized slopes, clip and normalize. Compare two-class Brier loss with strict margin greater than 10⁻¹⁰. Remove each listed unit also from fitting and scaling, then rebuild all remaining folds. A completion must pass both on the full panel and on **every** deletion. The flat comparator assigns each test case the mean of training dates' positive fractions.

| History at onset | Positive gain | Gain >2% | >2% with 1211 set to 0 | >2% vs flat |
|---|---:|---:|---:|---:|
| Ordinary dates | 4/32 | 4/32 | 0/16 | 0/32 |
| Link 31 March and 1 April 2015, test individual and pair deletions | 4/32 | 4/32 | 0/16 | 0/32 |
| Also link 19 and 26 March 2015, remove whole components | 11/32 | 4/32 | 0/16 | 0/32 |

[First two schemes](or03.txt) · [Additional blocking](or04.txt). All 32 pass the 2% comparison with history if the omitted dates leave **only the score**. For the all-zero assignment, omitting 26 March changes the ordinary absolute gain from +0.212315 to +0.204979 when the original fits remain. Refit and it becomes −0.039674. Physically removing window 1211 before fitting leaves 0/16 successes under either original scheme. Moving three history lags and two counts to the issue clock instead gives 11/32 and 13/32 at 2%, reproducing the author's sensitivity results. It changes the information in the baseline.

### Which observations depend on one another?

Across primary tags on the 11 scored dates, ten had one nonmissing Name matching the focal rows. There were 134 rows without a usable Name in this tag scan. The only repeated nonempty name across the scored tags linked 19 and 26 March. Keep the original 31 March–1 April link as well. These are grouping precautions. Missing names and other roles leave possible unrecognized dependence. The new grouping never changes the date weights.

Nine units remain. Every new holdout and deletion has at least 22 training rows and eight training dates. Dropping 2 March leaves 16 of 32 over the floor. Dropping the joined 19 and 26 March leaves eight. All other whole-component deletions individually pass all 32. Four pass both critical omissions. In order **454, 1211, 3102, 3147, 3391**, they are `01000`, `01100`, `11000`, `11100`. So the same three-bit criterion holds at 2% on the additional grouping. Here 1211 must be one, 3147 and 3391 zero. At the original onset clock the two thresholds agree under both original folding rules. This equivalence breaks under the additional grouping. [Rechecking with the original normal equations](or_verify.py) and explicit date groups gave [agreement within 3.16 × 10⁻¹⁴ on 25,920 probabilities](or04check.txt).

The [S01](../SOURCES.md#s01-dominica-dialogues) alternate reading for 1211 is provisional. The pinned reader matches the two rows uniquely at 0.5, 1 and 2 ms. They have the same REC and different Bout. The next annotated mark is 22.9974167 s later. These overlapping exports do not establish uninterrupted observation of the five-second horizon. I kept the outcome unresolved.

### Which choice changed the sign?

Both fold membership and the omission list changed in the nine-unit calculation. I [specified a crossed check](https://github.com/abarsegov/whales2human/blob/8f9dfa9446dd7a1a4fda0bb86b0a7a3f0a7b9f5d/experiments/opener-recount-cross.md) after seeing the sign count. Keep the 31 March–1 April training link in both rows. Entries count completions with a strictly positive gain over history throughout.

| Training links | Original 13 panels | Whole components, 10 panels | Union, 14 panels |
|---|---:|---:|---:|
| March/April only | 4 | 8 | 4 |
| Also link 19 and 26 March | 6 | 11 | 6 |

All six comparisons keep **exactly the same four** over 2% and none with a provisional zero at 1211. For the sign alone, adding a training link raises the count from 4 to 6 with the original omission list. Replacing individual deletions by whole components raises 6 to 11. Keeping all original omissions and adding the joint omission brings it back to 6. Omitting 26 March alone is a different challenge from omitting 19 and 26 March together. [Code](or_cross.py) · [Every passing string](or07.txt).

## Replay boundary

The [numeric run](or_numeric.py) calls the author's numerical analysis unchanged. It checked both source files, seven parent pins, the compact reference, 1,720,320 loss comparisons and 410 integer-enclosed solves. The generated 5,974 bytes of OpenerData.lean agree exactly with the pinned table. [Receipt](or01.txt).

I separately ran both unmodified upstream entry points on 411a30b820. All [18 tests](or05-tests.txt) passed, including the negative controls. The parent reader issued its documented ResourceWarning. The [full replay](or05.txt) built the four local modules, checked 27 theorem signatures and axiom reports, ran the kernel checks and replayed imports with `--fresh`. All seven output hashes in the generated manifest verified. The local summary equals the pinned JSON exactly after CRLF to LF normalization. SHA-256 with LF is `70bcb0e20e1223003b87ae7ed515e253474c00f5bd694eca3e40646c3c48593c`.

Lean verifies statements about the supplied certificate. Feature extraction, the numerical enclosure builder and my additional subject-linked stress test are outside this proof. A pass does not establish the truth of a missing label. The original author's [arithmetic boundary](https://github.com/astandrik/whales2human/blob/411a30b82014e85e53e230d05bd7fc644ee7a4a1/experiments/opener-stability/arithmetic.md) applies.

### Update during the check

The PR advanced to [696ff26407](https://github.com/astandrik/whales2human/tree/696ff26407ec38e52fd45420dcd6acec38fbc30b/experiments/opener-stability). I [reran its numerical analysis](or06.txt) from the two source files. It reproduced the same table byte for byte. Eleven files including the solvers, enclosure code, proof runner and four Lean sources were unchanged. The only addition to the expected JSON was `negative_deletion_worlds = 6`. I [tested the updated receipt guard](or_delta.py) against the earlier raw output. It accepted all 24 applicable panel rows. The updated mutation and missing-row test passed. [Output](or06check.txt). The full Lean and 18-test runs above are for the first revision. The second check covers the changed numerical and receipt path without repeating the identical Lean build.

## Reproduce

Use CPython 3.12.14 and NumPy 2.3.5 with assertions enabled. My [official Lean 4.33.1](https://github.com/leanprover/lean4/releases/tag/v4.33.1) Windows zip had SHA-256 `c39360867edfff6b090f20c16e18581c969ce839b71e813d76022ec04ec73e4d`. Set `SDK` to the release bin directory with lean and leanchecker, `CSV` to the original [Assayag et al. retagged DSWP table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) and `S01` to the [Sharma et al. CETI/DSWP dialogue table](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv). Keep raw data outside Git. Use original bytes and LF source files. The two source digests and seven parent files are pinned by the PR. These commands assume the root of this branch.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
head=411a30b82014e85e53e230d05bd7fc644ee7a4a1
git fetch https://github.com/astandrik/whales2human.git "$head"
git -c core.autocrlf=false archive "$head" experiments/opener-stability \
  experiments/dialogue-seven-forecast theories/failed/opener-stability.md | tar -x -C "$D"
study="$D/experiments/opener-stability"
python -X utf8 -IB experiments/or_numeric.py "$study" "$CSV" "$S01"
python -X utf8 -IB experiments/or_compare.py "$study" "$CSV"
python -X utf8 -IB experiments/or_fits.py "$CSV" recount
python -X utf8 -IB experiments/or_fits.py "$CSV" challenge
python -X utf8 -IB experiments/or_verify.py "$study" "$CSV"
python -X utf8 -IB "$study/test_controls.py" "$CSV" "$SDK"
python -X utf8 -IB "$study/replay.py" "$CSV" "$D/result" --s01 "$S01" --lean-bin "$SDK" --fresh
python -X utf8 -IB experiments/or_receipt.py "$study" "$D/result"
python -X utf8 -IB experiments/or_cross.py "$CSV"
next=696ff26407ec38e52fd45420dcd6acec38fbc30b
mkdir "$D/update"
git fetch https://github.com/astandrik/whales2human.git "$next"
git -c core.autocrlf=false archive "$next" experiments/opener-stability \
  experiments/dialogue-seven-forecast theories/failed/opener-stability.md | tar -x -C "$D/update"
later="$D/update/experiments/opener-stability"
python -X utf8 -IB experiments/or_numeric.py "$later" "$CSV" "$S01"
python -X utf8 -IB experiments/or_delta.py "$study" "$later" "$CSV" "$D/result"
```

[Window comparison](or_compare.py) · [Manifest and summary audit](or_receipt.py). The first five commands using Python produce or01, or02, or03, or04 and or04check. The receipt check prints or05. The crossed check prints or07, followed by or06 and or06check for the update. Machine-specific paths, timings, manifests and the final decimals of solver differences can vary. The fork includes aggregate counts and instructions, with no raw annotations or SDK binaries.
