# Double credits change the reference on 29 April, but no scored exposure

21 December 2026 UTC · @abarsegov with OpenAI Codex. Exploratory check
on [the paired-tag observation in #465](https://github.com/DenisSergeevitch/whales2human/pull/465#issuecomment-7921969922).
The references on sw119a and sw119b appeared almost identical. Could
crediting some of the same calls to both tag wearers pull their estimated
pulse intervals together? Would this influence the reported timing result?

**Removing only the shared double credits separates the references by
.221 ms. The 29 April pair contributes no current other-call ending to
the scored comparison.** The reference difference matters for interpreting
the example. It cannot explain the change in the pooled hazard ratio when
near calls are removed. These are two different questions.

## Reference construction

[Plan c421b7a5](paired-signatures-plan.md) · [code](paired_signatures.py).
Hold the marks, wearer outcomes, risk sets, duplicate exclusions and
the two other activity covariates fixed. Use the #465 median of per-coda
medians with at least ten valid wearer rows. Vary only whether each of
37 matches credited to both tags in [#979](https://github.com/DenisSergeevitch/whales2human/pull/979)
helps set the reference. Both recordings of each sound remain in the
input. The count of other calls and their original labels stay fixed.

| References | sw119a, ms | sw119b, ms | Absolute gap, ms | Near among 36 other rows on A |
|---|---:|---:|---:|---:|
| Both credits as published | 2.941667 | 2.925000 | .016667 | 11 |
| Exclude the 37 from both references | 3.154167 | 2.933333 | .220833 | 13 |
| All credited to A only | 2.941667 | 2.933333 | .008333 | 11 |
| All credited to B only | 3.154167 | 2.925000 | .229167 | 13 |

The exclusion leaves **22 and 17** valid wearer rows. In contrast,
[#747](https://github.com/DenisSergeevitch/whales2human/pull/747)
restricts the signatures to calls without a match on the other tag,
leaving only one on B. Keeping all single credits here adds observations
but does not independently validate them. No assignment above is proposed
as the actual caller list. The small net increase from 11 to 13 masks
**24 individual changes** in the near flag.

For each tag, at a fixed retained count, the median is smallest when the
lowest disputed values are retained and largest with the highest.
Scanning these counts gives attainable marginal ranges of
**2.933333–3.154167** on A and **2.891667–2.935417** on B.
We tested the procedure against brute force on synthetic sets with
ties and missing observations. The code also prints the joint medians
when the other tag receives the complementary calls. Separate extremes
need not occur together.

## Why no change to the forecast inputs?

[Follow-up plan b853d990](signature-bounds-plan.md) · [code](signature_bounds.py).
On the default #465 roster of 996 intervals and 959 starts, only
two intervals are on sw119a and none are on sw119b. Three entries
in the full sets of pauses at risk come from A. **None** of its
36 complete other codas ends inside those entries' cue windows.
We also checked all 17 inclusive boundary points and one value inside
each adjacent interval across the entire range of A's reference.
Between 10 and 15 rows are near, with up to 25 row flags changed from
the original. No scored cue changes anywhere. This result is specific
to the fixed roster. Re-crediting starts and rebuilding the roster
would be a different test.

## How much could cutoff arithmetic matter on the other dates?

The published full-model HR is .780942. Removing near cues using
#465's original references and exact inclusive 0.10 ms rule gives
.946153. Of 2,302 complete other rows, four have no valid pulse
interval. Keep those four as cues under every convention.

| Convention | Near | Far with a value | Risk entries changed vs exact | HR after removal |
|---|---:|---:|---:|---:|
| Exact, inclusive | 805 | 1,493 | 0 | .946153 |
| Binary float medians and inclusive comparison | 787 | 1,511 | 274 | .943620 |
| Exact, strict | 776 | 1,522 | 330 | .941017 |

Converting at input or after each row median gives the same counts.
Neither floating variant reproduces the comment's 791 / 1,507 split.
We do not know how it was calculated. This check does not repeat the
overlap study.

**Every subset of the 29 exact boundary calls gives a fitted HR
strictly between .781 and 1** under this model. Sixteen of those rows
can influence the binary cue, covering 330 entries including one observed
start. There were more than 1,024 distinct possible cue columns. As
planned, we report conservative numerical bounds in place of exact
extrema.

- At cue coefficient zero, the nuisance fit is common to every choice.
  The cue score sums the observed cue minus its risk-set probability
  average. Maximize the score by turning on every uncertain event cue
  and turning off every uncertain comparison cue, even when the same
  call would have to be classified inconsistently. The maximum is
  −3.874804 with numerical allowance .005914. Thus even the highest
  possible score is negative.
- At the negative coefficient log(.781), the reverse assignment
  maximizes each conditional event probability at any fixed nuisance
  coefficients. After optimizing those coefficients, this upper bound
  on penalized log likelihood is −3706.375494, below −3705.325606 at
  zero. Concavity therefore puts the fitted HR above .781. The unit
  ridge applies to all three coefficients. It bounds the nuisance
  parameter optimization error by the gradient norm and the loss
  error by half its square. Independent grouped and upstream fits
  reproduce the all-call, inclusive and strict results.

These bounds concern the fitted point estimate. They do not narrow the
sampling intervals in #465, validate the voice assignments, distinguish
a companion from an echo, or establish a behavioral effect.

## Reproduce

Use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. P465 holds own_cycle.py
and own-cycle.sha256 from [@Takexito, 82356744](https://github.com/Takexito/whales2human/tree/82356744f9dd2a83442171f62051976493ed624e/experiments).
P979 holds own_tag_reply.py from [@lemonleks, aba961f2](https://github.com/lemonleks/whales2human/blob/aba961f25f65e836f672305bb85aa4622c6025b7/experiments/own_tag_reply.py).
EARLY contains the S19A and S01 subdirectories named in the P465
manifest. Both scripts verify pinned hashes. Credit to Assayag,
Gero, Paradise and Diamant and the Dominica Sperm Whale Project
([S19A](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s19a-retagged-deployment))
and Sharma et al. ([S01](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s01-dominica-dialogues)).
No raw recordings or tables included.

```sh
export OPENBLAS_NUM_THREADS=1
python -I experiments/paired_signatures.py P465 P979 EARLY
python -I experiments/signature_bounds.py P465 P979 EARLY
```

The first attempt stopped before scoring because a count assertion used
#929's alternative censoring roster of 1,002 instead of #465's default
996. Only the assertion changed. The bounds run initially overflowed
64-bit absolute times. Python integers preserve the full tick precision.
Direct counts agree with the original implementation.
