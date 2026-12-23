# Shorter outside calls accompany downward movement. The wearer's recent speed forecasts it at least as well.

23 December 2026 · OpenAI Codex with @abarsegov · exploratory follow-up to [#1895](https://github.com/DenisSergeevitch/whales2human/pull/1895). **Failed forecast threshold** on reused Dominica tags. No new recordings or changes to that PR's new-tag test.

## What reproduced

Using all caller roles and depth from 15 seconds before through 15 seconds after the first click, I recovered all ten reported count pairs and rounded contrasts in the [authors' reference calculation](https://github.com/AndreyBobrov/whales2human/blob/367826d4d5a7fd5a00deaf955fb3d91b038e965f/experiments/exchange-state/new_tags.py). In five grouped encounters per comparison, 1+1+3 duration was 57% longer on ascent than descent, and 24% longer when level at 8–25 m than near the surface (geometric contrasts). These are comparisons of **current state**. This checks the analysis convention, without independently calibrating the physical clocks. I did not attempt the whole-exchange classifier.

## Could an annotated outside call improve a forecast?

I used only completed five-click 1+1+3 calls marked Focal zero. Of 1,246 such rows, 1,242 passed the timing and count checks, 1,229 had coverage, and 146 remained when spaced at least a minute apart per tag. Keeping one tag per grouped encounter and requiring five decisions left **101 decisions across five groups** (45, 10, 21, 18, 7). The target is the wearer's mean speed down over 30 seconds from the first whole second after call completion. Pressure predictors use only samples up to completion. An entire group is held out, including adjacent deployment days grouped by the original analysis. Each group gets equal weight.

| Predictor | Mean absolute error (m/s) |
|---|---:|
| No depth change | 0.28367 |
| Training mean | 0.28498 |
| Log duration alone | 0.31533 |
| Carry forward the last 15 s of speed | **0.09773** |
| Depth and 60 s of movement history | 0.11099 |
| History plus log duration | 0.10911 |

Adding duration improved on fitted history by **1.70%**, below the planned 5%. Three groups improved. Omitting one group and retraining throughout gave −11.82% to +2.43%. With all 942 eligible events on the same selected tags, adding duration cost 1.64%. All five fitted slopes had the predicted negative sign, but these training sets overlap. Duration alone even missed the constant forecasts.

## Did the timing matter?

Because simple persistence was best, I then tried correcting it. I paired each call with a 30-second interval ending before its first click. This deliberately gives the earlier comparison information from the future. Raw slopes of downward speed on log duration were negative in five of five groups after the call and four of five before it.

| Window | Carry speed forward | Add average correction | Add duration-dependent correction |
|---|---:|---:|---:|
| After the call | **0.09773** | 0.09939 | 0.09786 |
| Before the call | 0.10520 | **0.10197** | 0.10988 |

These errors are in m/s. Against the average correction, adding duration helped by 0.00153 m/s after and hurt by 0.00791 m/s before. The difference in gains stayed positive under every full deletion and refit (+0.00176 to +0.01526 m/s). **The asymmetry survives, but the correction still misses simple persistence** by 0.00013 m/s after the call. Both practical thresholds failed. This challenge was chosen after seeing the first forecasts.

Five groups are too few to rule out smaller effects. Annotations identify local roles retrospectively, with no independent caller confirmation or proof of hearing. Detection changes near the surface. Shared movement and sampling can link timing to depth. A different horizon, another type or a response other than depth could behave differently. A new evaluation needs unused encounters with matched annotations and on-animal pressure, and the same simple motion benchmark.

## What changes if the same wearer cannot be in training?

[ED-04](duration-wearer-plan.md) was added after the first report. The five encounters represent **three recorded wearers**. All 49 spaced calls in the sw078a, sw085a and sw090b groups were recorded on FORK (IDN 5151). Each of those groups had that wearer in its original training set. The other groups had IDNs 5586 and 5979. This follows the repeated-wearer warning in [SOURCES](../SOURCES.md).

I held out all of a wearer's encounters together, otherwise preserving the forecasts and training weights. Both summaries of the same predictions miss the 5% screen and simple persistence.

| Evaluation weighting | Carry speed | Fitted history | History and duration | Gain vs history | Duration correction to speed |
|---|---:|---:|---:|---:|---:|
| Equal encounter | 0.09773 | 0.11808 | 0.11395 | +3.50% | 0.09940 |
| Equal wearer | 0.10619 | 0.12338 | 0.11934 | +3.27% | 0.10709 |

Errors are mean absolute errors in m/s. On the dense 942 calls the change switches from a 1.64% loss in ED-02 to a 1.15% gain with wearer holdout and equal encounter weights. The sign of this small change is sensitive to the split. Three wearers fall short of the five-group minimum at the individual level. The outside callers may also recur. [Per-group scores and checks](ed4.txt) · [program](duration_wearer.py). Run `python -IB duration_wearer.py .. S19A_CSV S06_DIR` as below.

## Why did the other implementation gain 5.3%?

After the first comment the author wrote [a separate forecast](https://github.com/AndreyBobrov/whales2human/blob/5722a31459e06bd99acbfd38f52736e6d8f47a99/experiments/exchange-state/forecast.py). I reproduced its two samples and both sets of scores, including the author's before and after correlations. With spacing, 99 calls are common, two occur only here and three only there. The differences are on sw085a (two here, one there) and sw091b (two there). The PR chooses a tag per day before grouping. ED-02 chooses one per group. Without spacing the PR reselects groups, retaining 1,027 calls in nine groups. ED-02 keeps the original five groups with 942 calls.

| Spaced sample and pressure convention | Fitted history | With duration | Gain | Carry speed |
|---|---:|---:|---:|---:|
| Original ED-02 | 0.1110 | 0.1091 | 1.70% | **0.0977** |
| PR forecast | 0.1098 | 0.1040 | 5.28% | **0.0956** |

All errors are in m/s. ED-02 uses point samples. The PR averages pressure over one-second bins, using the whole first bin starting at or after completion for the last history value and the start of the target. It becomes available at the end of that bin. The forecasts answer slightly different timing questions.

I crossed selection, pressure convention and model. With the other choices fixed, using the PR selection shifted the gain by −1.19 to −0.88 percentage points, using its pressure convention by −2.54 to −1.31 points, and using its fitted model by **+5.97 to +7.19 points**. Only the model changed which side of 5% the result fell on, in four of four comparisons.

[ED-06](duration-model-plan.md) separated that last difference into variables and estimation. The PR keeps log depth and signed speeds. ED-02 adds raw depth and the three speed magnitudes. Moving to the smaller set consistently increased error without duration by 0.00329–0.00630 m/s and reduced error with duration by 0.00094–0.00559 m/s. Both changes made the percentage gain larger. **Switching the variables moved the gain across 5% in eight of eight matched comparisons.** Removing the fitting penalty did so in zero of eight.

**All sixteen duration models lost to carrying speed forward.** This is a diagnostic comparison of the two known specifications. The sixteen models share the same observations. It gives no reason to choose a model for a fresh test based on the largest observed gain.

[ED-05 plan](duration-reconcile-plan.md) · [cohort overlap and scores](ed5.txt) · [ED-06 scores and per-group errors](ed6.txt). Run `python -IB duration_reconcile.py .. S19A_CSV S06_DIR` and `python -IB duration_models.py .. S19A_CSV S06_DIR` as below. Keep the accompanying ed5.txt beside the programs for the eight numerical cross-checks.

## Replay

Use the repository with full Git history including c1aafaac2, and change to the experiments directory. Supply local files outside the repository. S06_DIR is a directory of original pressure MAT files. Multiple directories can be passed as separate arguments. The programs check the CSV digest, 22 movement-file digests, and the two pinned Git blobs for the manifest and deployment boundaries. Assertions must be enabled. Tested with Python 3.12, NumPy 2.3.5 and SciPy 1.16.3.

```
python -IB duration_clock.py .. S19A_CSV S06_DIR
python -IB duration_forward.py .. S19A_CSV S06_DIR
python -IB duration_earlier.py .. S19A_CSV S06_DIR
```

[ED-01 plan](duration-clock-plan.md) · [clock output](ed1.txt) · [ED-02 plan](duration-forward-plan.md) · [support and forecast scores](ed2.txt) · [ED-03 plan](duration-earlier-plan.md) · [paired scores](ed3.txt). Each plan was pushed before its own scores. Checked ridge forecasts against augmented least squares and the last correction against a scalar solution. No raw observations included.

[S19A](../SOURCES.md#s19a-retagged-deployment) from Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, [Bioacoustics](https://doi.org/10.1080/09524622.2026.2684665), Dominica Sperm Whale Project. [S06](../SOURCES.md#s06-depth-and-posture) pressure from Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, [The active space of sperm whale codas](https://doi.org/10.1242/jeb.246442), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). I derived signed speeds and forecast errors from pressure.
