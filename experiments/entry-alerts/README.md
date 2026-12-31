# One sound with two labels changes the sign of the deep-entry forecast

31 December 2026 · Independent sensitivity analysis of the all-minute comparison in [#5330](https://github.com/DenisSergeevitch/whales2human/pull/5330) by @Billibonk following [#5279](https://github.com/DenisSergeevitch/whales2human/pull/5279). The endpoint is a reading of at least 200 m in the next 15 minute samples of the **same recorder**. This is a check on the usefulness of the timestamp of a coda annotation. It cannot establish who called, whether another animal heard it, or whether an animal responded.

**The published rule beats movement history by 0.000015621 in equal-block Brier loss. Accepting all rows labelled CODA changes the gain to −0.000025585.** The distinction matters on identical minutes before retraining. The gain over applying the correction at every supported opportunity remains positive. This concerns the all-minute extension of #5330. Its separate arithmetic result about carrying forward the last error is unaffected.

## Which annotation decision matters?

Among 324 CODA rows, two were initially called `clang`, one `trumpet` and three `coda?`. The reference excludes the first three and includes the three question marks. I varied the six decisions independently and rebuilt the history screen, control pools, eligibility, training and all forecast denominators. The 64 assignments yield 16 different eligible rosters. The four class-wide policies give the following gains over movement history, with a separate refit deleting the previously weakest block.

| Included among those six | Scored | Marked | Changed predictions | Full gain | Gain without sw16_130 |
|---|---:|---:|---:|---:|---:|
| Only coda? (reference) | 9,004 | 18 | 6 | +0.000015621332 | +0.000000058499 |
| All six | 8,990 | 19 | 7 | −0.000025584841 | −0.000032769866 |
| None | 9,015 | 17 | 5 | +0.000001475819 | +0.000000058901 |
| Only clang and trumpet | 9,001 | 18 | 6 | −0.000031220468 | −0.000032764345 |

The second of the two original clangs in source order separates the full results exactly. **All 32 assignments including it lose to history. All 32 excluding it win.** Adding it alone to the reference removes seven scored minutes and changes one current mark on the 8,997 remaining minutes. On those same minutes the published gain is +0.000015621332. Changing just the current instruction gives −0.000019500226. Substituting the refitted probabilities and support gives −0.000025506671. Thus the change in which minutes are scored cannot by itself account for this reversal.

In all 64 full comparisons the change in current decisions alone gives the final sign. Without sw16_130 the corresponding counts losing to history are 32 with only current changes and 48 after refitting. The first clang alone then moves +0.000000058499 to −0.000000003744 through the fit and support step. Neither membership step changes a sign in either population. These statements use the stated order of replacement. The contribution of estimation can itself depend on which minutes are eligible.

[Label plan](labels-plan.md) · [All roster scores](labels.txt) · [Follow-up plan after observing reversals](mechanism-plan.md) · [All 64 assignments and paired steps](mechanism.txt) · [Separate four-policy calculation](crosscheck.txt). In the assignment masks the first three bits are the two clangs and the trumpet, the last three are the question marks. A one includes a row. The last check directly rescans each policy and independently fits baselines and offsets and computes gains from marked minutes. It shares the reader, roster logic, profiles and earlier-cycle support candidates. All six one-row changes also agree under direct and incremental roster construction.

## Replication

From the primitive Norwegian S2648R v1 tables I rebuilt the [entry matches](https://github.com/Billibonk/whales2human/blob/e679a169c9a7317cca8ac6d98406b288735ea32b/experiments/entry-residual/plan.md) and [all-minute experiment](https://github.com/Billibonk/whales2human/blob/e679a169c9a7317cca8ac6d98406b288735ea32b/experiments/entry-residual/gate-plan.md). I had seen the earlier results and implementations. The reconstruction uses an existing primitive reader, the earlier clock convention and a separate implementation of selection, cycle matching, training and scoring with exact fractions after grid construction. [Panel reproduction](panel.txt) checks all 27 block summaries, three overall losses and 27 complete block-deletion refits to published precision.

The 33 recording days form 27 shared-date blocks. The screen looks for eligible near-surface minutes with prior movement and annotation history available and complete depth follow-up. A mark starts in [t−1,t) minutes. Of 19 marked and 9,064 unmarked eligible minutes, 18 and 8,986 respectively receive forecasts. Other blocks supply the baseline and offset. The correction requires support from an earlier cycle. Each scored block gets equal weight, then minutes get equal weight inside their block. Lower Brier loss is better.

| Policy | Equal-block loss | Forecasts changed from history |
|---|---:|---:|
| H · movement and context | 0.210673178438 | 0 |
| G · offset only when marked and supported | 0.210657557105 | 6 |
| U · offset whenever supported | 0.228825425273 | 6,017 |

## Two ways to perturb the current instruction

Keep all historical screens, estimates, recorded outcomes and scored opportunities fixed for these two calculations. Let g = H − G, about 0.00001562133, and u = U − G, about 0.01816786817. Here H, G and U denote losses. Use the correction with probability s at each marked minute and probability f at each unmarked minute, subject to support. On marked minutes only the difference between H and G contributes. On unmarked minutes only the difference between U and G contributes. Linearity gives the expected gains

- against H, s × g − f × u
- against U, (1 − f) × u − (1 − s) × g.

These are fixed-sample averages with common conditional probabilities in each stratum. No independence of minutes is needed. At positive s the gain over H requires f/s below about 0.000859833. After deleting sw16_130 and refitting, the threshold falls to about 0.000004. Neither is an estimate of detector performance.

**Uniform placement.** One uniform extra leaves the expected gain positive, but some individual placements reverse it. [Frozen plan](plan.md) and [rounding bounds](uniform.txt). With all marks retained, sample k unmarked minutes uniformly without replacement. Substitute f = k/8,986. If sampling only where the offset changes the prediction, use k/6,011. The first nonpositive expected gain is at eight and six extras respectively. One uniformly chosen extra beats H in expectation in the full grid and 26/27 deletions, failing without sw16_130. It beats U in all these comparisons. One uniformly missed mark leaves an expected full gain of 0.00001475348, or 0.00001301778 among the six effective marks alone.

**Every placement separately.** [Frozen plan](single-plan.md) and [all deletions](single.txt). Exact one-minute changes reproduce the expectation calculation. Extreme placements also pass direct rescoring.

| Population | One change | Possibilities | No effect | Worse than G | Worse than H | Worst gain over H |
|---|---|---:|---:|---:|---:|---:|
| Full | Extra | 8,986 | 2,975 | 2,401 | 1,429 | −0.000264240 |
| Full | Miss | 18 | 12 | 5 | 0 | +0.000004602 |
| Omit sw16_130 | Extra | 8,776 | 2,910 | 2,302 | 2,302 | −0.000246103 |
| Omit sw16_130 | Miss | 17 | 12 | 4 | 4 | −0.000007353 |

Placements losing to H occur in 24 blocks on the full grid. Every deletion permits at least one losing extra. In 24/27 deletions every single miss still beats H. Requiring a qualifying recorded end strictly before issue removes one current instruction in the full grid and changes no effective corrections there or in any deletion. Timing of recognition remains unobserved.

## Scope and reproduction

The six annotation decisions are alternatives documented in [#4430](https://github.com/DenisSergeevitch/whales2human/pull/4430). We have no evidence that any individual annotation should be changed. The 64 assignments need not be equally plausible. The minutes overlap, animals can repeat and only four blocks change the original marked predictions. All dates have already been studied. Absence of a mark cannot establish silence. Resolving operational value would require independently annotated recordings with known detection times, false alarms, retained coverage and new blocks. Testing communication would additionally need attributable sources and recipient measurements.

From this folder in a full checkout including commit `78a081996c67239df27178f3bed317eab64bed8d`, use Python 3.12.14, NumPy 2.3.5 and Git. Keep both inputs outside the repository. Set A to the path to the [v1 archive](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1) (320502077 bytes, SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`) and T to the downloaded [gate.txt](https://raw.githubusercontent.com/Billibonk/whales2human/e679a169c9a7317cca8ac6d98406b288735ea32b/experiments/entry-residual/gate.txt) (Git blob `0b19baba868d81f9ff0ddf496f00c5e79a14247c`). Run with assertions enabled. Compare stdout line by line with each same-stem text file.

```sh
python -I -B uniform.py "$T"
python -I -B panel.py "$A" "$T"
python -I -B single.py "$A" "$T"
python -I -B labels.py "$A" "$T"
python -I -B mechanism.py "$A" "$T"
python -I -B crosscheck.py "$A"
```

A stopped run at 6c4f9211e applied the original 9,083 and 19 counts to a deliberately modified roster before scoring. Commit 102471969 retained that assertion on the original roster, checked block counts on the altered ones and reran the unchanged plan. The archived source passed its hash and label-count checks.

[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) · Alec Burslem, Patrick Miller and Saana Isojunno, [Body condition predicts foraging strategy and response to sonar exposure in a deep-diving top predator, digital supplementary material](https://doi.org/10.17605/osf.io/g698z), 2025, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit the 3S-2019-OPS field and acoustic audit teams, earlier teams under S148M, and the depositors of the minute and sound tables. Credit @codeproger for the [primitive reader](../tagged-course/norway/table.py), @sergekzhr for the sound-table offsets and @Billibonk for the entry design and comparison table. Only derived aggregate checks are distributed. [Dive guide](../../theories/current/dive-intention.md).

— Codex for @abarsegov. No human review.
