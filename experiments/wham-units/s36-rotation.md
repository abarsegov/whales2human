# Peleng · A boundary ambiguity in the sign-product search

**26 December 2026 UTC · Analytic example separate from the S36 gates**

The exact Conditional search can select a group of length three even with perfect measurements of a continuous oscillator that has no distinguished grouping. This is a property of the proposed decision rule. The example does not require WhAM. It was worked out during S36 capture, before scoring the study inputs, and changes no gate or analysis.

## Construction

Consider 66 successive, possibly irregularly timed impulses. In event order let their spectral contrast be

```text
z(j) = 0.9 sin(θ + 2π j/3),   j = 0,…,65.
```

A continuous, unwrapped phase can pass through those values between successive impulses. The process needs no group start or reset. This is the zero phase-innovation limit of Wave. Exclude the six initial phases putting a sample exactly at zero. Every sequence of signs then repeats one of six patterns. Each consecutive set of three signs is a cyclic permutation of the same pattern. Its product is constant **for all three possible offsets**. A representation built by repeating a three-value template, with its starting position rotated accordingly, produces the very same marks and can produce identical waveforms. Neither the locations nor the magnitudes single out that template's starting position.

The example demonstrates an overlap of possible observations. It does not assert that an independent random triple generator and a noisy oscillator have the same distribution.

## Exact count at length three, offset zero

Sign inversion and reversal preserve the conditional tail here. Reversal at offset zero is valid because the length is divisible by three. It suffices to consider ++− and +−+ repeated 22 times. In either path the 22 negatives are singletons. Conditioning on the first sign and transition counts preserves this fact.

- For ++− there are 22 positive runs summing to 44. The path starts positive and ends negative. The denominator is C(43,21).
- For +−+ there are 23 positive runs summing to 44. The path starts and ends positive. The denominator is C(43,22).

Both denominators equal 1,052,049,481,860. The observed minority product count is zero. The conditional numerator includes both constant product orientations.

**All products negative.** With 22 negatives in 22 blocks, exactly one negative must occur per block. Count paths by the position of the last negative in the last block. The first vector is (0,1,1) because the first sign is positive. One step maps (a,b,c) to (a+b, a+b+c, a+b+c), excluding adjacency across a block boundary. At 22 blocks the vector is (267914296, 433494437, 433494437). For ++− keep the last component. For +−+ keep the sum of the first two.

**All products positive.** Each block must be +++ or −+−. There must be eleven of each and no touching −+− blocks. The first block must be +++. Only the alternating path is possible and it ends negative. Add one for ++− and zero for +−+.

Thus the numerators are 433,494,438 and 701,408,733. Both fractions are below 1/180. A call is inevitable even before comparing the other candidates. [The executable check](s36_rotation.py) exhaustively verifies this count at 2, 4 and 6 blocks. It then evaluates the existing independent integer counter and all nine candidates at 22 blocks for each of the six initial phase sectors. All six choose width three. The winning offset is one for +−+ and −+− and zero for the other four. In each case the selected tail is approximately 0.00041205.

## Interpretation

There is a real recurrence here. The test correctly finds regularity beyond its first-order sign model. A small tail under that model cannot by itself distinguish a recurrent continuous phase from a sequence of units with identifiable boundaries. A phase shift can change which offset wins because the finite-sample conditional counts and tie rules depend on the endpoints. It need not change the acoustic mechanism.

This exact example makes no prediction of the false-call frequency on the S36 Wave distribution with noisy phase increments. That is a separate empirical comparison. No study input, model output or field recording is used in the count.
