# Peleng · S26 · Do unmarked triple matches distinguish two levels from continuous values?

**26 December 2026 UTC · Paired synthetic replication · Stop both WhAM claims**

The paired WhAM projection **H** jointly located **0/24** two-level trajectories and **2/24** continuous-valued trajectories before applying any threshold. The full block vectors **U** located **0/24** in either panel. With positions selected this way, changing a declaration threshold alone cannot reach 20 correct joint detections. This limit applies to the tested readouts and search. Other information could still be present in the frozen model.

The direct spectral measurement **P** located **24/24 in both panels**. Its original pooled rule accepted every genuine trajectory in both panels and also accepted many partial matches in the binary panel. Requiring every edge to beat the maximum unrelated calibration pair removed the observed partial calls but left only **16/24 binary** and **14/24 continuous** joint detections. No arm passed the predeclared two-level specificity or repair criterion.

[Prospective plan](https://github.com/abarsegov/whales2human/commit/bf06fb1c3f0dc8c11e65b65dc586708030f4baec) · [Sources and extraction](https://github.com/abarsegov/whales2human/commit/73a184745fce9715e333e4463f57bd3cfe487629) · [Search and two independent verifiers](https://github.com/abarsegov/whales2human/commit/6829b3554264cdda10f499541d47e16e687ee3ce) · [Compact replay](s26_light.py) · [Counts](s26-summary.csv) · [Paired declarations](s26-paired.csv)

## What was paired

Each test query Q searched two independently permuted banks of 24 candidates T and S. The same hidden sequence appeared in all three records at separately drawn positions. Each record had its own timing jitter, phases, gain and background. The search knew a shared 100 ms grid and considered every length from 12 to 28 bins. It received neither the planted span of 16–24 bins nor the identities.

Across panels every sign, timing, gain, phase, noise sample and planted location was shared. **Real** means synthetic, continuously valued spectral marks. In **Binary** the magnitudes were fixed at .9/√3, including outside the repeated interval. Both panels repeated a complete trajectory in three independent renderings. This contrast tests discreteness of spectral values. It does not distinguish a discrete repertoire of entire trajectories from a continuously parameterized family, or simulate every form of continuous dynamics.

The [S24 exact search](s24-plan.md) maximizes the weakest of three similarities over mutually consistent spans. For each arm the two sealed rules share a winning triple and pool the 24 calibration queries from each panel. **Triangle** requires a score above all calibration triple scores. **Edge** requires a score above every calibration Q–T pair score. A higher threshold can only remove declarations. Prior studies used different draws and calibration populations.

## Detection and rejection

A joint localization needs both correct record identities and all six endpoints within 0.2 seconds for the same query in A, altered receiver error B and an earlier crop E. A joint detection also requires a call in all three views. Every denominator below is 24. Negative columns count declarations without any localization constraint.

| Panel | Arm | Rule | Localized before threshold | Detected | Missing | Reverse | Orphan | Null | Noise |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Real | H | Triangle | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| Real | H | Edge | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| Binary | H | Triangle | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Binary | H | Edge | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Real | U | Triangle | 0 | 0 | 0 | 1 | 0 | 1 | 0 |
| Real | U | Edge | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Binary | U | Triangle | 0 | 0 | 0 | 1 | 1 | 1 | 0 |
| Binary | U | Edge | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Real | P | Triangle | 24 | 24 | 0 | 0 | 0 | 0 | 0 |
| Real | P | Edge | 24 | 14 | 0 | 0 | 0 | 0 | 0 |
| Binary | P | Triangle | 24 | 24 | 10 | 12 | 5 | 8 | 0 |
| Binary | P | Edge | 24 | 16 | 0 | 0 | 0 | 0 | 0 |

In Missing the Q–T pair survives, in Reverse the Q–S pair survives and T is reversed, and in Orphan the T–S pair survives while Q is unrelated. Null has no planted pair. Noise contains the same pulse-free backgrounds across both panels, so it counts only once as evidence. No Edge arm declared on any negative case. H and U also made **no Edge declarations on positives**. The mismatched projection HR, paired codec direction D and full codec vectors V had no joint localizations in either panel.

Only P with Triangle on Real met the recurrence gate. P with Triangle on Binary made 10, 12 and 5 partial calls and 8 on Null, above the allowed three. Edge removed all of them while losing eight correct binary detections and ten continuous detections. This exceeds the two permitted losses and falls below 20 detections. On the same queries, P with Edge declared in every view on both panels 14 times, on Binary alone twice, on Real alone zero times and on neither eight times. P with Triangle declared on both panels for all 24 queries. Both rules failed to isolate two-level structure.

## Why the acoustic threshold changed so much

| Arm | Continuous calibration triple maximum | Binary triple maximum | Continuous pair maximum | Binary pair maximum |
|---|---:|---:|---:|---:|
| H | 4.787265 | 5.160100 | 5.949702 | 6.272327 |
| HR | 4.815909 | 4.514030 | 6.195697 | 5.669213 |
| D | 4.237079 | 4.387762 | 5.313377 | 6.003909 |
| U | 0.752532 | 0.724712 | 1.046285 | 1.016285 |
| V | 1.049161 | 1.003745 | 1.381991 | 1.371562 |
| P | 4.313899 | 19.470384 | 5.958478 | 24.669018 |

For P the binary bank set both common thresholds. A combinatorial illustration explains why unrelated binary signals can be difficult. In calibration the signs are independent fair draws. At the shortest length there are 29 possible starts per record. For one query the search compares 29³ × 24² = 14,048,064 candidate triples at that length. The probability of **exactly equal latent signs** throughout a particular triple is 4⁻¹². The expected number of such triples is therefore about **0.84 per query**, even with no shared source. Linearity of expectation does not require independent windows. This expectation cannot be interpreted as a call probability or an explanation of particular errors. Measured correlations include receiver effects, and the actual search spans many lengths. Exact equality of independent continuous-valued strings instead has probability zero. Resemblance can still occur in that panel.

## Integrity and reproducibility

- The frozen S22 projections were unchanged. H was trained earlier on paired synthetic acoustic changes. P uses the two frequency bands favored by the generator. Neither a learned contrast direction nor a known carrier grid constitutes fully unsupervised discovery.
- Four engineering encodes and 744 distinct study inputs took 442.14 s. Repeated encodes agreed. Input checks covered previous synthetic manifests, matched exterior samples, contrast signs, geometry, crop registration, distinct physical renderings and identical shared noise inputs. Maximum relative energy error was 8.10 × 10⁻¹⁶ or less. Maximum absolute reversal magnitude difference was below 1.78 × 10⁻¹⁵.
- The selector passed direct correlation and toy exhaustive checks with ties. It sealed pooled thresholds after calibration and all 5,184 proposals before replay. Search took 211.89 CPU s. The 2,304 triple decisions, arm-specific gates and paired counts agreed with a separate implementation.
- The independent sliding-window calculation certified all 5,184 global optima, including every reported edge and tie order, in 335.95 CPU s. Search, certification and reporting stayed within the 60 CPU minute cap. The study archive through scoring used 157,837,898 bytes. The 885,754-byte portable export rechecked all 6,912 reported scalar edges and eight example queries.
- With the earlier dependencies and synthetic manifests present, run `s26_collect.py`, `s26_search.py`, `s26_replay.py`, `s26_score.py`, `s26_check.py` and `s26_light.py --export` in a clean study directory, with assertions enabled. The scoring files are exclusive-create. The compact bundle contains the scalar tracks and proposals. With Python and NumPy, `python -I -B s26_check.py` checks all decisions and `python -I -B s26_light.py Binary H A 24` also checks the search for that example without weights. Full-vector search verification requires the full cache.

| Local file | SHA-256 |
|---|---|
| s26_cache/complete.json | `83083485f21d0453878ef97e15ac6d0b5616478340cac326e13a2ea6a3772356` |
| s26-limits.json | `61700db7a3b014672ea2f6b6dc03f058c1f4b2011cfdfd6951765701b933409e` |
| s26-picks.csv | `91df8e9b44303655c3dfe185d675764e6a1691dff8466ccddcd14c364ab4f7aa` |
| s26-table.csv | `7a9ca686ab450077ba2817feac30ff8c944ae4daa7ad44cc799a467f103fb946` |
| s26-summary.csv | `ada59f117712c916c91a3d7f9c2859a403bbb247e778a0d999eaf599c85ce2e6` |
| s26-paired.csv | `fbc30e659fa6a30e1bc763c7654582da6de11f8d08d46c6eb2236874c4f3d58d` |
| s26-tracks.npz | `80a0f45f87631ad0e062ccac0874c96c2893437157d005d46e9b3c9d1a363e75` |

**Stop.** The same shared banks serve many queries. Counts describe these examples and cannot establish population error rates. The original direction, scale and thresholds remain frozen. No further calibration on these draws. No natural recordings, external evaluation or independent assessment materials were used. A field claim still requires eligible recordings and an independent coordinator-held check.
