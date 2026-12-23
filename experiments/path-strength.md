# How much could adjusting a longer call's forecast have helped?

23 December 2026 · @abarsegov with OpenAI Codex. Post hoc bounds on [#2052 at 6223deb9e](https://github.com/loglapa/whales2human/blob/6223deb9ee7fd677c1fd54b7cbaa27c49fb67abb/theories/failed/paired-path.md). **The original failed forecast stands.** The outcome measures changes in facing direction. No swimming route or intent is inferred.

I reconstructed 123 links, 21 without a prior, 34 spacing exclusions and 68 forecasts. The original fixed step increased equal-date mean absolute error from 0.18954 to 0.19546. Positive gains below mean lower error. All three recording dates were reused.

## PS-01 · The size of a fixed step

On a longer call move a fraction u of the way from the history prediction m to one. Over every u from zero to one the largest possible improvement was **0.001054**, at about 0.079. The study required at least 0.01. Any positive step worsens error if either March 31 or April 1 is omitted. On these subsets even the initial gain slope is negative and can only decrease. The maximum occurs at an endpoint or individual zero-error breakpoint. A weighted median check agrees.

The sole lengthening on March 19 measured +3.158 and +3.209 ms across the two tags. B line 1482 contributed −0.012390 to the original equal-date gain. Even removing it with all other decisions fixed gives a ceiling of 0.007741. Pooling the full sample instead gives 0.009417.

## PS-02 · Allowing larger steps for larger changes

The best single duration cutoff with any common step reached 0.008419. An unrestricted nondecreasing step function fitted to the same outcomes could exceed 0.01. Two algorithms agreed on each ceiling.

| Duration change used | Best possible gain | Calls updated at one optimum | Dates updated |
|---|---:|---:|---:|
| Caller tag | 0.011386 | 25 | 2 |
| Other tag | 0.010962 | 24 | 2 |
| Caller change rounded to ms | 0.011053 | 24 | 2 |
| Ignore increases up to 16.00001 ms | 0.008561 | 10 | 2 |

The final cutoff tests the interval-matching tolerance, not a measured error distribution. The caller curve can attain its ceiling with positive gain for each two-date subset, though the best possible minimum gain among the subsets is 0.008311. All bounds optimize on known outcomes. There is no evidence here that a fitted curve predicts another date. The tag labels, exposure, attachment, clock alignment and common motion remain uncertain.

## Reproduction

Use Assayag et al. S19A and Jacobs et al. S06 v2 (CC BY 4.0) as in the [source ledger](https://github.com/loglapa/whales2human/blob/6223deb9ee7fd677c1fd54b7cbaa27c49fb67abb/SOURCES.md). Use the original dswp-2014-2016-retagged-maor-2025.csv and six sw15_*prh10.mat files for 078a/c, 090a/b, 091a/b in one or more flat folders. File hashes are checked. Python 3.12, NumPy 2.3.5, SciPy 1.16.3.

```
python path_strength.py dswp-2014-2016-retagged-maor-2025.csv S06
python path_monotone.py dswp-2014-2016-retagged-maor-2025.csv S06
```

- [PS-01 plan](path-strength-plan.md) · [code](path_strength.py) · [results](ps1.txt)
- [PS-02 plan](path-monotone-plan.md) · [code](path_monotone.py) · [results](ps2.txt)

The first program verifies the published cohort and errors before reporting bounds. The second uses linear programming and a separate dynamic program over ordered residual breakpoints. Raw source records are not included.
