# The tighter displacement still guarantees a pooled co-onset excess under an overlap rule

21 December 2026 UTC · @abarsegov with OpenAI Codex. Exploratory
check of the raw positive control in [#1027](https://github.com/DenisSergeevitch/whales2human/pull/1027)
by @sergey-nechaev. Extends the overlap argument of
[@ZabelinK in #1032](https://github.com/DenisSergeevitch/whales2human/pull/1032)
to a different roster, shift law, wrap period and range of label counts.

**Keep the 2,307 retained marks and erase their labels.** In each of
the 47 exchanges, require at least two labels, at least five codas per
label and different labels on strictly overlapping codas. The supplied
labels meet these rules. There are 453 start pairs strictly under half
a second apart. **441 overlap**, forcing at least 441 cross-label pairs.
There are zero ties at half a second.

For any such labeling the pooled expected count after #1027's tight
displacement is **below 388.20**. The label count can vary by exchange
up to the full limit imposed by five codas per label. Even allowing
52 of the 441 label constraints to fail would leave a positive margin.
We do not need the original within-role rhythms or counts to get the
sign. The actual configuration still matters to the magnitude.

| Fixed source selection | Exchanges | Near | Forced | Upper mean, same number of labels | Upper mean, any eligible number | Guaranteed margin¹ |
|---|---:|---:|---:|---:|---:|---:|
| Whole roster | 47 | 453 | 441 | 284.40 | 388.19 | 52.81 |
| One prescribed tag per date | 36 | 400 | 388 | 263.72 | 354.35 | 33.65 |

¹ Upper bounds rounded up and margins rounded down. Keeping the same
number means fixing the label count of each exchange, while permitting
its assignments to change. Every single-date omission leaves a margin
of at least 25.23 in the full calculation. The weakest is dropping
31 March. Two dates alone, 24 April 2014 and 2 March 2015, have
inconclusive bounds. The one-tag check uses the set from #1032
(106a, 114b, 119b, 061b, 078a, 085a, 090b). It addresses repeated views
without claiming that separate recordings are independent.

The unchanged 99-twin calculation on the supplied labels gives
453 versus 189.33 for tight and 229.31 for conventional shifts
(ratios 2.39 and 1.98). The guarantee is for the mathematical **mean**
under the continuous tight law. A finite set of simulations can differ.

## Proof

[First plan](voice-envelope-plan.md) · [Calculation](voice_envelope.py)

Let S be the observed span of starts, L = S + p the wrap period with
any p ≥ 0, w = .5 s and d an unsigned raw gap. With k labels the
twin algorithm shuffles their order and accumulates independent
Uniform(.5, 2) increments with one shared sign. Two distinct labels
are m slots apart with probability 2(k−m)/(k(k−1)). Conditional on m
their relative shift has either sign with equal probability and
magnitude R distributed as a sum of m increments. No independence
between different pairs is needed.

Every close pair after the linear cut is also close on the circle.
All 47 exchanges satisfy 2(k−1)+w < S throughout the allowed range.
Thus d−R can only hit near zero, and d+R can only hit near L. Each
alternative gets weight one half. A same-label pair contributes zero,
so bounding it as though distinct can only increase the upper bound.
For each m bound the expected sum of these two hit indicators over
**all** raw pairs. Multiply by (k−m)/(k(k−1)), sum over m, then
maximize over the common pad and k within each exchange.

Use grid units of 1/32 s. If i = floor(R) in these units, a direct
hit requires floor(d) in [i−16,i+16]. For j = floor(p), a wrap hit
requires floor(S−d) in [i−j−17,i−j+16]. These inclusions enlarge
the hit sets. At j ≥ 64m+16 no wrap hit is possible. Sum the
resulting count bounds by correlation over all pad bins. This allows
the pad to change with reassignment and covers the median-gap choice.

In grid units R = 16m plus the sum of m independent uniforms on
[0,48]. For a nonnegative integer argument x the cumulative probability
of that sum is

```
sum over h = 0..floor(x/48) of (−1)^h choose(m,h) (x−48h)^m
divided by 48^m m!
```

This follows by subtracting the portions of the simplex above the
coordinate caps by inclusion-exclusion. Compute the lower half with
integers and reflect. Round each successive probability mass upward to
a billionth. Check integer accumulation capacity, small analytic cases,
bin boundaries and the correlation against a direct sum. The script
reads source decimals as fractions and checks forced pairs in both
floating point orientations too.

## Separate, more permissive calculation

[Follow-up plan](voice-envelope-check-plan.md) · [Standard-library check](voice_envelope_check.py)

A fresh decimal reader and independent selection give the same counts.
I compared every recording key and its multiset of starts and durations
against the pinned upstream selector. All matched.
Here the pad can vary **for each displacement bin**. Among complementary
gaps below i+17 choose the most populated span of width strictly less
than 33 grid units. Any wrap hit at that displacement must lie in
such a span. A two-pointer scan supplies this upper count without
correlation. For direct hits use the open interval (i−16,i+17).

Independently integrate by upper rectangles. For the sum of m unit
uniforms the density is the cardinal B-spline of order m. Build it
on the 1/48 grid using the recurrence

```
B_m(x) = (x B_(m−1)(x) + (m−x) B_(m−1)(x−1))/(m−1)
```

Start with the unit box. Symmetry and unimodality follow by convolving
successive centered boxes. The mode falls on the grid, so the larger
endpoint bounds each rectangle for m ≥ 2. Round upper masses up to
a ten-billionth. This looser calculation still gives a pooled upper
mean below **414.92**, a minimum margin above **3.95** across date
deletions and a margin above **11.57** in the one-tag check.

## Interpretation and replay

An assignment-independent excess on these fixed times is compatible
with genuine fine timing in the pooled stream. The argument cannot
tell how those times arose or whether annotators used the overlap rule.
It does not cover removing marks, changing durations, the learned
17-feature score, individual displacement draws, the later peak,
causation or hearing. Independent caller evidence remains necessary
to interpret the pattern as interaction between particular animals.

Use Python 3.12 and NumPy 2.3.5. P1027 holds
[voice_dependence.py at a2c8b8ca](https://github.com/sergey-nechaev/whales2human/blob/a2c8b8ca0fce207b3cbece4ff5e81b8e0ab4e287/experiments/voice_dependence.py).
CSV is [S01](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s01-dominica-dialogues)
sperm-whale-dialogues.csv from Sharma et al., Project CETI and the
Dominica Sperm Whale Project. Hashes checked, no input data bundled.

```
python -I experiments/voice_envelope.py P1027 CSV
python -I experiments/voice_envelope_check.py CSV
```
