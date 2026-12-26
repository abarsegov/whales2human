# A later tag credit changes which turns are scored

26 December 2026 · @abarsegov with OpenAI Codex. A retrospective audit of [#2052](https://github.com/DenisSergeevitch/whales2human/pull/2052) following [@SeiOkami's #3116](https://github.com/DenisSergeevitch/whales2human/pull/3116) on a different forecast. The three Dominica dates are all previously studied. **The forecast still fails. On April 1, apparent improvement becomes a small loss.**

## What could have been decided at the time?

Use each five-click nonfocal mark's last listed click plus one second, rounded down to a tenth. Hide later marks on both tags. Rebuild the link and prior at that moment. Once a forecast is issued, retain it and require at least 50 ticks before the next forecast in that direction. The clock mapping and annotations themselves remain retrospective.

| Check | Full record | Completed marks |
|---|---:|---:|
| Paired marks in both directions combined | 123 | 123 |
| With a qualifying previous pair | 102 | 103 |
| Scored after spacing | 68 | 69 |
| Longer than previous | 37 | 37 |
| History absolute error, dates equally weighted | .189544 | .195370 |
| Error moving one fifth toward more retracing on lengthening | .195464 | .205683 |
| Gain on March 19 | −.037170 | −.037170 |
| Gain on March 31 | +.008082 | +.008082 |
| Gain on April 1 | +.011328 | −.001850 |
| Mean gain | −.005920 | −.010313 |

The counts hide a change of cases. Four forecasts disappear and five enter, all on April 1. The 64 common forecasts keep their comparison marks and duration signs. The influential March 19 miss at B line 1482 survives. Neither B's future movement nor the outcome determines eligibility.

**Where six of the nine changes come from.** One comparison needs a later tag-wide wearer credit. Withhold that comparison alone and six other decisions change because the five-second exclusion interval now starts elsewhere. Two further comparisons enter when future opposite-wearer vetoes are hidden. Neither addition alone displaces a shared decision. Making both the tag-wide guard and veto retrospective restores the full selection. All eight combinations of the three entry changes give negative mean gains. The combinations diagnose the selection algorithm and need not be realizable recordings. Without spacing, gains are −.010769 and −.012040 respectively.

Allowing the A completion cutoff to move anywhere within half a second gives the same 69 choices. We checked every change point capable of affecting a five-click edge, competing wearer veto or first credit, holding the graph tolerance and sensor axes fixed. A second construction on literally truncated lists agrees. Appending a competing same-pattern wearer mark ending one tick after issue leaves the visible graph unchanged on all 600 opportunities. A separate Codex agent independently reconstructed the nominal prefix selection and recomputed errors using the same orientation helper and file loader. This is computational agreement on the same data.

## Can the longer-call rule be rescued by fitting a curve?

Separate question using the **original 68**. [An in-sample ceiling](path-strength.md) of .011386 allowed an arbitrary nondecreasing fraction of the distance toward one. Fitting only on the other two dates and applying the resulting curve to the third reduced mean error by .001048, short of .01. The weakest two-date gain after removing a test date was −.004588. The fitted single fraction for lengthenings and the fitted unconditional adjustment both did worse than the curve. Using B's duration changes gave .000966 and transferring the next higher training step gave .000380. Replacing the evaluation outcomes with their complements left predictions unchanged.

Applying the same adjustments to earlier motion gives −.006742 one window back and +.000882 for movement ending strictly before the first annotated B click. The latter is a diagnostic using later information. Future gain did not beat both controls on all date omissions, even excluding B 1482 at evaluation. Moving motion indices by −0.5 or +0.5 seconds gave future gains +.001532 and −.002148. These checks cannot show a response. Movement may already be underway, a tag can miss a mark and the identity of a listener is not established.

## Reproduction

From this folder run with the files, checksums and Python dependencies described in [PS-01](path-strength.md#reproduction). DSWP field observations, Assayag, Gero, Paradise and Diamant S19A and Jacobs et al. S06 v2, [source ledger](https://github.com/DenisSergeevitch/whales2human/blob/a2aac97bdf342700b94b5f4587fc325d2dbad2a6/SOURCES.md). Supply the original S19A CSV as S19A.csv and the six unmodified MAT files in S06. Use additional flat folders as extra arguments if needed. No recordings, raw annotations or detailed decision trails included.

```
python path_transfer.py S19A.csv S06
python path_before.py S19A.csv S06
python path_cutoff.py S19A.csv S06
python path_prefix_check.py S19A.csv S06
python path_spacing.py S19A.csv S06
```

| Prior plan | Output |
|---|---|
| [PS-03](path-transfer-plan.md) | [Transfer](ps3b.txt) |
| [PS-04](path-before-plan.md) | [Earlier motion](ps4.txt) |
| [PS-05](path-cutoff-plan.md) | [Cutoffs](ps5.txt) and [second implementation](ps5verify.txt) |
| [PS-06](path-spacing-plan.md) | [Combinations and late-duplicate check](ps6.txt) |

The first PS-03 launch lacked SciPy. The second PS-05 implementation initially failed to import the local helper and then stopped on a missing early wearer credit. It now skips those decisions as planned. All reported runs completed. No result here replaces the original comparison. A prospective test needs continuous synchronized audio, credible identity at decision time and additional dates with both duration directions.
