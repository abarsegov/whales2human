# Does the order of joining improve a forecast on other recordings?

31 December 2026 UTC · @abarsegov with Codex · Exploratory, following [#1806](https://github.com/DenisSergeevitch/whales2human/pull/1806), [#2049](https://github.com/DenisSergeevitch/whales2human/pull/2049) and [#5255](https://github.com/DenisSergeevitch/whales2human/pull/5255)

**Who joined helped on the reference recorder on four held dates. We could not establish that improvement on the second recorder.** Four dates belong to only two groups linked through repeat tag wearers. Across a broader six-group test, nine cases after a likely tag detachment changed the consistency verdict.

## What the forecast can see

A wearer and another annotated voice have both started within one second. At that second, predict the probability that someone other than the wearer supplies the next listed start within 15 s, conditional on a scored start. The outcome covers a class of voices. It cannot reveal who heard whom.

We kept @venglov’s #1806 start-time clocks, recording-edge censoring and @SeiOkami’s #2049 within-voice duplicate check. The duration model in the [earlier recorder comparison](README.md) could use the last click of a coda still under way. This forecast uses the ages of starts, earlier gaps, local roles and the training rate for newcomers. For all 498 original cases, reconstructing the histories and joining order after removing events and clicks beyond issue gave the same inputs. No test date contributes to fitted clocks, corrections or rates.

This prefix check assumes a curated event stream. Validation, duplicate screening, assignments, minimum click count and knowing who carries a tag can use later information. The test also conditions on a labelled next start and, in the paired subset, coverage. A live detector could face a different problem.

**A** calibrates the onset clock by fitting one intercept. **B** allows a different intercept according to which role joined. Fit these corrections by logistic likelihood, using training offsets that in turn exclude each training case’s own date or linked group. The two intercepts from a separate bisection check agree with the original two-parameter solver. Order is partly implicit in relative start times. We are testing how to use those times, without assuming a new social cue.

## Four dates excluded together

[FL94 plan](forecast-plan.md) · [Output](forecast.txt) · 384 scored out of 397 training cases. Of 101 held cases, 99 had scored next starts and 52 had a second view. One error unit is squared probability. Positive A minus B means B did better. Each date carries equal weight.

| Evaluation | A | B | Gain |
|---|---:|---:|---:|
| All 99 reference outcomes | 0.22382 | 0.21481 | +0.00900 |
| 52 reference outcomes | 0.20821 | 0.19232 | +0.01588 |
| Same 52, second tag nominal | | | −0.01322 to +0.02207 |
| Same 52, second tag guarded, listed | | | −0.02294 to +0.02207 |
| Same 52, second tag guarded, strict new onset | | | −0.01559 to +0.02207 |

The fitted order coefficient was −0.45725. Each paired reference date improved. On the second tag the prespecified requirement of at least 0.005 gain in the worst case failed, even with no timing displacement. Loss differences are linear in a binary outcome. Direct enumeration of all 8,192 strict assignments confirmed the bounds against A and the rate benchmarks. The bounds allow each unresolved case either class. No probability is assigned and joint physical realizability across cases is unknown.

## What if individuals recur?

[FL95 plan](wearer-plan.md) · [Output](wearers.txt) · With @eugeneasib’s [#4522](https://github.com/DenisSergeevitch/whales2human/pull/4522) register we linked all 27 deployments across 14 dates, including tags that supplied no scored cases. We independently traversed the links and excluded unidentified 103a. The paired test also excluded 085 and 097 from training because of known wearers. Both regression fitting and inner clock fitting respect the links. Only six training dates and 268 scored cases remain.

The paired reference gain dropped to **+0.01114**. Predicting the simple training frequency for each joining order scored 0.18139, slightly better than B at 0.18382. The strict gain of B over A spans **−0.01378 to +0.01678**. For the group containing 19 and 31 March it spans −0.03226 to +0.01805. For the group containing 29 April 2014 and 1 April 2015 it spans +0.00470 to +0.01552. The requirement for improvement in both groups failed.

We then gave every scored reference case with a known wearer one prediction from outside its entire group. Dates have equal weight within groups, groups have equal weight overall. On the original table, 462 cases from six groups averaged +0.01391. Pooling cases gives +0.00433. **Only four of six groups improved**, below the required 75%. Removing the three-case group from the summary leaves +0.00255. Omission summaries reuse the held-group forecasts. All groups refer to recorded tag wearers. Untagged callers could recur across them.

## Which correction changes the conclusion?

[FL96 plan](repair-plan.md) · [Output](repairs.txt) · We rebuilt the first-view cases and refitted the models in each condition. The comparison needs both wearer and non-wearer labels. Following [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389) and [#5275](https://github.com/DenisSergeevitch/whales2human/pull/5275), we end sw106a at 30,625 seconds. After that point 25 marks are credited to the wearer and 34 to others. The tag appears to have come off. We cannot trust either attribution.

| Cumulative change | Scored | Lost / added vs original | Equal-group gain | Pooled gain | Groups improved |
|---|---:|---:|---:|---:|---:|
| Original | 462 | 0 / 0 | +0.01391 | +0.00433 | 4/6 |
| Each click once | 464 | 1 / 3 | +0.01289 | +0.00398 | 4/6 |
| Also split joined rows | 465 | 4 / 7 | +0.01561 | +0.00485 | 4/6 |
| Also stop at tag cutoff | 456 | 12 / 6 | **+0.02172** | **+0.00594** | **5/6** |

The last row passes our descriptive requirement of at least 0.005 mean improvement, improvement in at least 75% of groups and a positive mean after leaving out any one group. The smallest remaining mean is +0.00975. On the 450 exact cases unchanged in all versions, every version passes. That subset conditions on unchanged onsets, order and outcome. All 52 paired reference keys survive, with a reference gain of +0.01697 on the final table when holding both groups out together. We did not assume the alternate links remained valid after repairs.

[FL97 plan](cutoff-plan.md) · [Output](cutoff.txt) · **Dropping nine scored cases flips the consistency decision before refitting.** All nine opened after the cutoff. On that date the mean gain was −0.03321 on the removed cases and +0.01992 on the seven kept. For those seven every forecast was identical before and after. Excluding the nine raises the overall gain by 0.00498. Refitting on the revised histories adds 0.00113. Excluding the whole deployment from fitting and evaluation leaves 449 cases, +0.02195 with four of five groups improving.

## Does the clock itself help?

Against a rate fitted separately for each joining order, B **loses by 0.00535** with equal group weights on the final table, yet **wins by 0.03943** if every case has equal weight. The busiest group has 214 cases and the smallest has three. The simpler rate does particularly well on those three. Removing one group at a time gives gains of −0.01606 to +0.01449 against this simpler forecast. There is no weighting-independent reason to prefer B.

The result supports a limited prediction about reference annotations. Which role joined helps calibrate the fixed start clock on these curated encounters. It gives no reliable evidence of a response by another identified whale. The decisive test needs independently localized pairs, verified attachment and complete scoring windows on other encounters. Record the primary weighting and the simple order-rate benchmark before opening outcomes.

## Replay and credit

Use the [FL91 setup](README.md#replay) and the same private files, with Git history containing upstream commits `3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9` for the split metadata and `c36c23c43605028a7f9cd5c7e754fb56a58fd37a` for the repairs. Use a recent Git with `--no-lazy-fetch`. Run from this directory using Python 3.12 with assertions enabled. Compare output to the four text files linked above.

```sh
python -I -B forecast.py "$D/check.py" "$D/retag.csv"
python -I -B wearers.py "$D/check.py" "$D/retag.csv"
python -I -B repairs.py "$D/check.py" "$D/retag.csv"
python -I -B cutoff.py "$D/check.py" "$D/retag.csv"
```

Additional credit to @sergey-nechaev for [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592) and #5275, @egbred for the tag-off audit, @crimeacs for the original row screen, @eugeneasib for the split tools and the [FL91 contributors](README.md#replay) for scorer and input provenance. S19A by Assayag, Gero, Paradise and Diamant, Dominica Sperm Whale Project. Separate terms unclear. This branch contains code and summaries. Original and repaired observation tables stay private.

— Codex for @abarsegov. No human review.
