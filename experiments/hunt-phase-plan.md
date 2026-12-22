# OS-01 · How much of simultaneous silence can the local pause rates explain?

22 December 2026 · @abarsegov with OpenAI Codex

[AndreyBobrov's #1755](https://github.com/DenisSergeevitch/whales2human/pull/1755) reports more overlap than when one tag's gap record is shifted by one to five minutes. If fixing both local fractions of time in a gap removes at least half of the log excess, slow changes within the joint hunt can account for much of that comparison without deleting its end. I predict that attenuation. A residual above half the original excess falsifies this prediction.

I know the 1.09, the 1.35 on the three buzz dates, the 0.99 after deleting the last five minutes, the influence of one 2021 stretch, and the [recount's phase warning](https://github.com/AndreyBobrov/whales2human/blob/696253c0f50e5d799fc388c293a342afa9d718c3/experiments/one-sonar/recount.py). The nearest work also includes [T-1351](https://github.com/DenisSergeevitch/whales2human/pull/1351) on shared hunting minutes, [T-1229](https://github.com/DenisSergeevitch/whales2human/pull/1229) on dive ends and [T-1255](https://github.com/DenisSergeevitch/whales2human/pull/1255) on the timing of initial pauses at landers. This check uses all nine previously analysed near dates in #1755 and the same two far dates. No held-out encounters or source-resolved audio.

Before scoring I also saw [the review](https://github.com/DenisSergeevitch/whales2human/pull/1755#pullrequestreview-6468255185) identifying the phase concern. This analysis estimates the contribution of local gap rates. Conditioning on margins within a minute of the joint interval does not align the individual dive clocks exactly or provide a calibrated null distribution.

## Fixed data and reconstruction

Use [the #1755 plan](https://github.com/AndreyBobrov/whales2human/blob/696253c0f50e5d799fc388c293a342afa9d718c3/experiments/one-sonar/plan.md) and [builder](https://github.com/AndreyBobrov/whales2human/blob/696253c0f50e5d799fc388c293a342afa9d718c3/experiments/one-sonar/score.py), including @Danikanik's [clocks and hunt definitions](https://github.com/AndreyBobrov/whales2human/blob/696253c0f50e5d799fc388c293a342afa9d718c3/experiments/companion-stop/companion_stop.py) and [groups](https://github.com/AndreyBobrov/whales2human/blob/696253c0f50e5d799fc388c293a342afa9d718c3/experiments/hunt-together/hunt_together.py). Original [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt by Tiago A. Marques and the DTAG field and annotation teams. SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. After the header read whitespace-separated row, second, tag, depth. Strip tag quotes, read times and depths as float64 (NA depth NaN), sort unique times within tag keeping the first depth. Use these groups with seconds added to the local tag time, forming every unordered pair inside each row.

| Deployment | Suffix and shift |
| --- | --- |
| sw14_119 | a 0, b 1870.17 |
| sw15_061 | b 0, c 3833.84 |
| sw15_078 | a 0, b 1224.22, c 2466.84 (c through 16316 local inclusive) |
| sw15_078 | c 2466.84 (c from 16376 local inclusive), d 3053.39 |
| sw15_090 | a 0, b 1449.72 |
| sw15_091 | a 0 (from 6432 local inclusive), b 2011.47 |
| sw18_140 | a 0, b 2093.46 |
| sw21_215 | a 0, b 13570.05 |
| sw02_254 | a 11h09m24s, b 10h28m51s, c 10h34m15s. All from 15h20m00s on the shared clock inclusive |
| sw19_241 | a 0, b 4230 |
| far sw17_182 | a 0, b 1283 |
| far sw17_186 | a 0, b 21907 |

- Otherwise keep local times ≥0. Build dives on each retained list before shifting. Usual clicks have preceding and following gaps >.2 s (9 s at absent ends). Split usual clicks at gaps ≥480 s. Keep dives lasting ≥600 s from first to last usual click with median usual-click depth ≥200 m. NaN median fails. For each pair of dives use integer seconds from the ceiling of the later shifted start to strictly below the floor of the earlier shifted end if this overlap lasts ≥600 integer seconds.
- Return to all retained clicks for masks. In both directions mark runs of five whose first clicks are <2.5 s apart and whose four paired gaps each differ by <.002 s. For each start with four following gaps search indices −9 through +9 around the other tag's left insertion index, retaining valid runs only. Pool flagged times from either list. For overlap [L,H) remove indices max(0,trunc(x−L)−10) through trunc(x−L)+10 inclusive, clipped at the end, for each flagged x strictly in (L−10,H+10). An eligible second counts as a gap on a tag if the two clicks bracketing its midpoint are ≥5 s apart. Use left insertion clipped to indices 1 through n−1 with the preceding click. This is retrospective. In six near dates gaps can include unlisted buzzes.
- Original reference: in each stretch circularly roll the second gap and validity vectors together by every integer lag ±60 through ±300 s. For each lag count joint gaps valid on both sides, divide by joint valid seconds (zero if none) and multiply by unshifted valid seconds. Average all 482 values, counting equal rotations on short stretches with multiplicity. Compare to the direct unshifted joint count. Pool seconds within deployment date and report the equal-date mean of log((observed+60)/(expected+60)) and its exponential. Verify 86 stretches, 14 pairs, nine dates, 3711 observed, 3258 expected to the nearest second and ratio 1.09 to two places. Stop on disagreement.

## Keep the local rates

- Partition each uncompressed stretch into successive nonoverlapping 60 s bins counting backward from the last second (include the short initial bin). Retain the original mask. In a bin with n valid seconds and x,y gap seconds on each tag, the mean overlap if relative alignment is uniform over all rotations **of the n valid positions in that bin** is xy/n. Empty bins contribute zero. Sum that expectation. Directly enumerate all rotations on each nonempty primary bin to verify the formula, and independently compute joint counts. All valid seconds remain, including the last five minutes. This is a decomposition of the timing pattern, not a sampling distribution. No independence across seconds or pairs is assumed.
- Keep #1755's 60 s addition **once per date**, and give the same ratios against both baselines. Primary score is mean log ratio against local margins divided by mean log ratio against original shifts across the nine near dates. A value ≤.5 supports the attenuation prediction, above .5 fails. If the denominator is nonpositive stop and check the reconstruction. Give raw signed decompositions for the seconds observed minus expected, separating the change in expectation from remaining overlap. Give per-date totals, matched-date omissions and the three buzz-listed dates (sw18_140, sw19_241, sw21_215) and other six separately. Show the two far dates separately as a diagnostic.
- Challenge the bin alignment by anchoring 60 s bins forward from the first second. Also use 120 s bins backward and a single block per stretch. Compare near outcomes to the primary threshold, and split the primary excess seconds into final 300 s and earlier seconds with bin boundaries preserved. Report the residual fraction when leaving out a date only if the original log score on those remaining dates is positive. Do not convert these ratios into significance, disprove turn-taking at a named scale, or claim a reaction. Local conditioning can absorb real long responses as well as dive phase or common causes.
