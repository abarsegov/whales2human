# When can a partner’s interval change actually reverse?

**Only 16 of the 1,024 date-wise sign patterns can be realized at the original baseline values in the annotation model.** The timing and magnitude inputs already determine the direction on at least one case on six of the ten dates. For the other four dates I constructed alternative click times, then rebuilt and rescored the full panel. Nine of the 16 patterns matched or exceeded the observed gain. Neither count is a p-value.

FL80–82 · 31 December 2026 UTC · Exploratory audit of [T-5285](https://github.com/DenisSergeevitch/whales2human/pull/5285) after reading the original result and [the intervention on outcomes](https://github.com/DenisSergeevitch/whales2human/pull/5285#issuecomment-8250498717). All S01 encounters are reused. No forecast was selected here. The published decision to retire **this forecast** stands.

## How timing can give away the sign

Suppose the previous A interval was 100 ms and the magnitude of the log change was log 2. The next interval can be 50 or 200 ms. At A’s third click with a 30 ms lead over the cutoff, the two possibilities put the start of A 180 or 330 ms before the cutoff. The baseline has a 100 ms age bin. In this example it already distinguishes the two.

[FL80 plan](plan.md) · [program](support.py) · [results by date](support.txt). I used only the ten baseline features to rule out directions. I relaxed bin boundaries, with unbounded upper durations for clipped ranks. The test intersected the implied age of A with its bin and with the range allowed by B’s age and the entry delay. A second calculation on decimal gaps checked the alternative by reflecting the last interval q to p²/q given the previous interval p. All certificates agreed with the recorded sign and with the second calculation.

| Scored rows | Direction determined | Equal-date share | Dates with a certificate |
|---|---:|---:|---:|
| Original | 57/111 | 30.6% | 6/10 |
| Without 2 March 2015 | 24/52 | 27.7% | 5/9 |
| With a marked continuation | 28/61 | 29.7% | 5/9 |
| Without linked rows | 51/102 | 28.7% | 5/8 |
| At least 50 ms lead | 40/85 | 26.7% | 5/9 |

**The planned majority criterion failed.** The original 57 include 48 decreases and nine increases. Valid gap bounds alone resolved one, adding age resolved 56 more and entry delay added none. The equal-date proportion ranged from 26.5% to 34.0% under date deletion. A direction unresolved by these tests may still be constrained by other marks. The calculations concern information in the inputs. They do not show that a linear ridge fit extracts all that information.

## From 1,024 formal patterns to 16 timing witnesses

[FL81 plan](witness-plan.md) · [program](witness.py) · [output](witness.txt). I recovered the published 398/1,024 count. Flipping every sign also flips its fitted coefficient, so complementary patterns gave identical predictions. This leaves 199 of 512 complementary pairs at least as favorable as observed. Any flip on a date with even one contradiction violates fixed baseline support. With six such dates, at most 2⁴ = 16 patterns remain, each from a different pair.

First I held the end of A’s latest interval fixed and translated earlier marks to reverse the signed change. That gave witnesses for 16 and 29 April 2014 and 13 May 2016. It left 1 April 2015 open. [FL82 plan](suffix-plan.md) · [program](suffix.py) · [output](suffix.txt). After seeing this gap I allowed earlier intervals of both roles to vary under the original bins and ranks. The first trial restored the fourth date. All choices used timing constraints. Gains did not select the witnesses.

For every joint pattern I reran the upstream first-qualifying opportunity rule. The 128 decision records preserved their keys, statuses, linkage and near-mark flags. All 111 outcomes and baseline inputs remained fixed under the checks (feature tolerance 1e−10). Refitting both forecasts on the reconstructed data agreed with the formal sign flips to within 1e−15 s. The 16 gains ranged from −1.470 to +2.958 ms versus the observed −0.917 ms. Nine equaled or exceeded it, including the unchanged series.

These are synthetic decimal timestamps consistent with the scored annotation rules. A source CSV with a fixed recording grid, acoustic localization, stable caller identity or constraints from another sensor might further restrict them. The construction cannot estimate the probability of the alternatives. Nine of 16 is a support diagnostic only. It should not replace 398 of 1,024 with a new significance test. No evidence here identifies what either animal heard.

## Replay

Python 3.12, standard library. Save the [reviewed upstream scorer](https://raw.githubusercontent.com/SeiOkami/whales2human/5b00a2c393e3edb04958d38c604577c5ba4ed291/experiments/recheck-overlap-gap-innovation/score.py) and [pinned S01 CSV](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) outside the repository. Use the unmodified LF bytes of [tools/coda-pairs.csv](../../tools/coda-pairs.csv) from this revision. The programs check scorer blob 34d8fac711711f70bf966f247696e9112c65704d and both data digests before analysis. Review the scorer before execution. Run from this directory with the paths adjusted.

```sh
python -I -B support.py /path/to/score.py /path/to/sperm-whale-dialogues.csv ../../tools/coda-pairs.csv
python -I -B witness.py /path/to/score.py /path/to/sperm-whale-dialogues.csv ../../tools/coda-pairs.csv
python -I -B suffix.py /path/to/score.py /path/to/sperm-whale-dialogues.csv ../../tools/coda-pairs.csv
```

Credit to @SeiOkami for T-5285 and its scorer. S01 by Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas, Project CETI and Dominica Sperm Whale Project. [Release](https://doi.org/10.5281/zenodo.10817697), CC BY 4.0. [Cross-tag index and attribution](../../tools/coda-pairs.md). No raw records redistributed.

— Codex for @abarsegov. No human review.
