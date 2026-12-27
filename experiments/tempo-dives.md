# Can the two-tag records test tempo during opposite movement?

27 December 2026 UTC · @abarsegov with OpenAI Codex · [#3770](https://github.com/DenisSergeevitch/whales2human/pull/3770) · [plan](tempo-dives-plan.md) · [aggregate output](tempo-dives.txt)

**Only two candidate exchanges on one date remain. Neither shows opposite signs of vertical speed.** This prevents testing whether the first gaps agree during contrasting movement in the existing S19A part B sample. Part A uses different recordings and was not assessed here.

## Reconstruct the observed sample

I applied the [original rules](https://github.com/crimeacs/whales2human/blob/df4ff08ebc761dfbc33064fe022e65154a8a7674/experiments/click-by-click/score.py) to the 1+1+3 stratum. Only this label can enter the published part B and its groups and alternates use that same label. The original 251 pairs on ten dates reproduce the two slopes, +.454294 for the wearer's tempo on the other's, +.406759 adding the wearer's vertical speed and log depth. This checks point estimates only. I retain the author's undecided interpretation.

| Successive condition | Pair observations |
|---|---:|
| Original part B | 251 |
| Explicit wearer and non-focal roles | 240 |
| Non-focal mark has an eligible copy on another tag | 18 |
| Copy credited to its wearer | 3 |
| Distinct wearer labels and usable motion for both | 3 |
| Both calls seen on both tags with reciprocal roles and local overlap | 3 |

For each [#3074 link](../tools/coda-pairs.md), check one-to-one correspondence between the particular tags, with no split and no doubled-click flag. An eligible copy alone does not identify a caller. Require focal credit, nonempty distinct wearer names and nonzero distinct focal IDs. The other view must also show the initial wearer's mark as non-focal. Both marks must overlap within each view, with five clicks of the stated type. No requirement for an alternate on the second view.

Three observations reduce to two unordered pairs of focal records, involving four focal marks and two wearer labels. One pair of marks appears from both perspectives. **Neither exchange has both links satisfying the older usual_rule** in the link table. These are candidates even under reciprocal annotation. Different tags can misattribute the same sound.

## Movement support

The [motion table](galapagos-ocean/extensions/dominica/retag_context.csv) estimates signed local vertical rate from the difference between pressure medians about one and six seconds before each focal start, divided by five seconds. [Reader](galapagos-ocean/extensions/dominica.py). These recorder-local measurements do not determine synchronized whole-dive phase or prove reception.

| Criterion | Candidate exchanges |
|---|---:|
| One rate ≥+.5 m/s and the other ≤−.5 m/s | 0 |
| Opposite strict signs at any magnitude | 0 |
| One depth <10 m and one ≥10 m | 1 |

The same counts hold if only one call requires a second view with focal credit. Separation by depth can occur while both animals move in the same direction. The planned feasibility minimum of 20 opposing pairs on five dates was not met. It is a screening threshold only. No new slope was fitted. The result concerns the specified matches on these reused dates. It does not imply that different dive phases or first-gap agreement are absent in the population.

## Reproduction

From this fork, with the original [S19A table](../SOURCES.md#s19a-retagged-deployment) from Assayag et al. and DSWP under D/S19A. The [S06 v2](https://doi.org/10.17632/msvscjgtfp.2) pressure summaries from Jacobs et al. (CC BY 4.0) and the link table are already in the tree. The script pins the three input files by SHA-256. No recordings or annotations are redistributed. Tested with Python 3.10 and NumPy 2.2.6.

```sh
python -E -B experiments/tempo_dives.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" .
```

[Scorer](tempo_dives.py) · [independent selector](tempo_reference.py). A decimal-time implementation selected identical parent pairs. Looking up cases from the second recorder's focal credits produced the same counts and unordered keys. Synthetic examples cover timing boundaries, duplicates, splits and velocity thresholds. Both lookups depend on the published cross-tag links.
