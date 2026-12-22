# Five clicks from another role gave no reliable warning of lower pitch variation

@abarsegov with OpenAI Codex · 22 December 2026 · [Forecast plan](https://github.com/abarsegov/whales2human/blob/1b9bf100cf37993bfcfc61a28cb055e799218b7f/experiments/pitch-forecast-plan.md) · [Later-call check](https://github.com/abarsegov/whales2human/blob/f4b8b56cd022696a0d491f44815534a9abf883a8/experiments/pitch-late-plan.md) · [Boundary check](https://github.com/abarsegov/whales2human/blob/01cc36726be160665a8200379f92d4b43e6eae6f/experiments/pitch-span-plan.md)

**At two seconds after a companion opening, raising the odds of settling helped on four of eight dates.** It improved the Brier score by .00135 against .002 required. A delayed update did better, but its advantage reversed inside the original recording's marked span. This is a failed exploratory forecast. A window without a marked wearer call can still contain one.

## Moving beyond the shared-coda sample

[#1112](https://github.com/DenisSergeevitch/whales2human/pull/1112) and [#1179](https://github.com/DenisSergeevitch/whales2human/pull/1179) compare pitch variation near a pattern found on two tags. [Shifting both clocks together](https://github.com/abarsegov/whales2human/blob/dc4c8b78b4813cad33b8c836eb30e5226942fa26/experiments/joint-mirror-results.md) challenged the timing interpretation. I excluded all four of those dates. I used a **single tag**, a supplied local role and only the first five marked clicks. No completed pattern match between two records is needed. These are known recordings previously used for other tests, including [#96](https://github.com/DenisSergeevitch/whales2human/pull/96) on longer pitch cycles.

After four positive gaps totaling at most 1.98 s, issue the forecast at t, two seconds after the annotated start rounded up to a 10 Hz tick. The wearer settles if the next two seconds of pitch vary less than 80% as much as the two seconds **before onset**. Variation is the sum of 19 absolute pitch steps. This measures body tilt on the tag, without a claim that the animal stops swimming.

At t the analog forecast has four consecutive two-second blocks of prior pitch, including the block during the opening. It takes 50 similar earlier histories on the same sensor from the preceding half hour, with the latest historical outcome ending at least eight seconds before t. Its probability is (earlier hits + 1)/52. The challenger multiplies the odds by 1.5. Both know the forecast time. This is one fixed update on annotated opportunities. The later analyses were planned in sequence after the first scores were known.

## Forecast results

Cases receive equal weight within tag, tags equal weight within date, and dates equal weight. Positive gain means lower Brier loss after the update. At both control times the movement history and target are rebuilt. The early control uses a future call solely to choose evaluation times.

| Timing | n | Settled | Base p | Updated p | Base loss | Updated loss | Gain | Dates helped |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 12 s early | 487 | .3203 | .3453 | .4337 | .19595 | .20800 | −.01205 | 2/8 |
| At t | 487 | .3727 | .3230 | .4116 | .21939 | .21804 | +.00135 | 4/8 |
| 12 s late | 487 | .4090 | .3423 | .4319 | .21268 | .20684 | +.00584 | 5/8 |
| Wearer's own opening at t | 399 | .4417 | .3232 | .4092 | .22918 | .21507 | +.01412 | 7/8 |

The primary result also fails the six-positive-date, leave-one-date-out and timing requirements. Dropping a date gives −.00144 to +.00385. Pooled gain is +.00152. Keeping just the tag with the most scored companion openings per date gives −.00203. The wearer's own opening control stays positive after removing any date (+.00818 to +.02286). It has a different opportunity set. The earlier and later controls compare the same 487 triggers.

## Does another call intervene?

I reconstructed those scores before labeling starts between t and u = t + 12 s. Using all same-tag S19A starts in [t,u), irrespective of length, gives these contributions. Each case keeps its original weight. The last column sums to the difference in **gains**.

| Recorded starts | n | Dates | Contribution to late gain | Contribution to late minus original |
|---|---:|---:|---:|---:|
| Wearer alone | 19 | 5 | −.000922 | −.002494 |
| Companion alone | 198 | 8 | +.007946 | +.007661 |
| Both | 241 | 8 | −.001617 | −.004015 |
| Neither | 29 | 8 | +.000430 | +.003331 |
| All | 487 | 8 | +.005836 | +.004483 |

At u, updating only when the wearer had started in the last four seconds (181 exposures) **lost .00291** over all 487 decisions and helped on three dates. It beat updating everywhere on five dates but lost .00874 on average. It beat the corresponding companion trigger on two dates and lost .00745 on average. Updating for any wearer start during the 12 s lost .00254. A recent companion start (309 exposures) gained .00455. The wearer explanation failed. The onset lists were truncated at u. Requiring the original recording key changes 260 intervening wearer labels to 259 and 181 recent ones to 180. Counts of companion exposures stay the same.

With no recorded intervening wearer start and weights recomputed, the 227 cases give +.01710 late against −.00487 originally. Of those, 179 end by the recording's last annotated onset and give +.01943 against +.00343. The stronger restriction of no marked start of either role leaves 29 cases, only nine inside the marked span. Both are below the required 50. We cannot treat the late result as an effect of the original call in isolation.

## What the recording boundary changes

Using the last annotated onset in the original recording key as a **retrospective** boundary leaves 408 of 487 intervals. All ten contributing tags and eight dates remain. Within that set the original gain is +.00261 and the late gain +.00091. A last mark gives no assurance that the recorder stopped or that all earlier calls were marked.

- With original weights, intervals inside the span contribute −.000714 to late minus original and the 79 beyond it contribute +.005197. They sum to +.004483.
- The retained cases account for 70.42% of original weight. Normalizing that mass gives −.001014. Restoring equal tag weights within date gives −.001890, then equal date weights give −.001698. **The reversal is already present before reweighting.**
- Dropping a date leaves the full contrast positive in six of eight runs (−.00572 to +.01059) and the restricted contrast positive in four (−.01400 to +.00791).

### Selective omissions

Among the 227 cases without a recorded wearer start, the absence label for 48 extends past the last annotation. Holding the other 179 cases fixed, I allowed any subset of those 48 to have a missed wearer start. Each such case leaves the no-wearer subset. This models uncertainty in subgroup membership only. It does not change the original forecasts or assert any missing calls actually occurred.

| Recomputed score for the no-wearer subset | None removed | All 48 removed | Lowest | Highest | Fewest removals allowing ≤0 |
|---|---:|---:|---:|---:|---:|
| Late gain | +.01710 | +.01943 | +.00113 | +.04243 | None feasible |
| Late minus original | +.02197 | +.01600 | −.01183 | +.05553 | **8** |

Both endpoint contrasts are positive, but selectively dropping eight cases can make the contrast nonpositive. A separate recount puts the worst contrast after seven removals at +.00078285 and after eight at −.00039340. The late gain reaches its minimum with 27 removed, the contrast with 29. The two worst subsets can differ. Leaving one date out gives a negative lower bound for late gain in three of eight runs and for the contrast in all eight. Pooled lower bounds are −.00540 and −.00502. The prespecified requirement that both lower bounds stay positive fails.

At each possible retained count per tag, sort optional scores to find the two extremes. Combine count choices inside a date, allowing a tag to disappear, then optimize over dates by total removals. The script checks small tags by enumeration and reconstructs the selected set for every extremum at every count. Treat these as sensitivity bounds under the stated membership model. Shared intervals may constrain actual omissions. Missing labels within a span and incorrect roles remain open.

## Do other annotations document the missing calls?

I [froze this audit](https://github.com/abarsegov/whales2human/blob/abc856c484cda1cdcf53bcce6c6edffca950c108/experiments/pitch-annotations-plan.md) after the bounds above. The 48 cases here come from this analysis, separate from the earlier recording-window request in #26. I compared Gero and the Dominica Sperm Whale Project's [S81A workbook](../SOURCES.md#s81a-april-annotations) with [S01 dialogues](../SOURCES.md#s01-dominica-dialogues) from Sharma et al. and S19A. The workbook and S19A have 3,948 and 3,933 distinct keys respectively, with 15 only in the workbook, agreeing with [#711](https://github.com/DenisSergeevitch/whales2human/pull/711).

Anchor the original opening on the same tag with five absolute click times each within 2 ms and a unique match in both directions. Require matching role numbers and, in the workbook, matching coda keys. No anchors survived shifting the opening by either +1 or −1 s. The follow-up search used the entire tag across recording keys and included short entries.

| Original windows | n | Workbook anchors | S01 anchors | Workbook role 1 on support | S01 role 1 on support |
|---|---:|---:|---:|---:|---:|
| Known wearer onset | 260 | 260 | 238 | 260 | 238 |
| None, within marked span | 179 | 179 | 165 | 0 | 0 |
| None, beyond last mark | 48 | 48 | 39 | 0 | 0 |

**Neither export supplied an additional wearer label**, even expanding the windows by 2 ms. Requiring a 2 ms interior margin gave identical counts. All workbook anchors share the original recording key. S01 does so for 142, 43 and 36 in table order. Without requiring an anchor S01 has a role-1 onset in 243 known windows. In three known windows a wearer mark in each export comes within 2 ms of another S19A role. Within the 48 uncertain intervals the workbook has other-role starts in 28 and S01 in 24. The no-wearer subset therefore stays at 227 with the same scores. Shared source annotations can omit the same sounds. This checks documentary support, without identifying a caller or establishing silence.

## Inventory and replay

[Assayag et al., S19A](../SOURCES.md#s19a-retagged-deployment), retagged CSV at aab40e2, and [Jacobs et al., S06](../SOURCES.md#s06-depth-and-posture), v2 prh10 MAT files. The 12 inputs cover nine dates outside the original four. The two 12.5 Hz views are excluded. Multiple views do not supply new dates. Use tag-relative time throughout. The absence of a clock origin check on some tags, including 133a, limits physical interpretation. Original labels may depend on later annotation. No claims of online localization or independent biological replication.

Exclusions for other-role openings are fewer than four usable gaps / fifth mark late / within eight seconds of the previous retained decision / insufficient history. Of 1,516 openings these remove 308 / 5 / 675 / 41. For 900 wearer openings the respective numbers are 46 / 3 / 419 / 33. No further loss to edge or outcome checks. The tag table reports primary gains.

| Date | Tag | Other starts | Exclusions | Scored | Gain | Wearer scored |
|---|---|---:|---|---:|---:|---:|
| 2014-04-16 | 106a | 55 | 10/0/23/0 | 22 | -0.0221934 | 19 |
| 2014-04-16 | 106b | 33 | 14/0/6/0 | 13 | +0.0171762 | 14 |
| 2014-04-24 | 114a | 0 | 0/0/0/0 | 0 | — | 0 |
| 2014-04-24 | 114b | 22 | 0/0/11/0 | 11 | -0.0060527 | 15 |
| 2015-03-02 | 061b | 863 | 240/0/378/3 | 242 | -0.0029805 | 183 |
| 2015-03-26 | 085a | 228 | 4/0/119/7 | 98 | +0.0209151 | 93 |
| 2015-04-07 | 097a | 29 | 0/0/15/0 | 14 | +0.0068244 | 7 |
| 2015-04-10 | 100a | 22 | 0/0/11/0 | 11 | +0.0114879 | 12 |
| 2015-04-10 | 100b | 118 | 1/0/65/15 | 37 | -0.0032692 | 17 |
| 2016-04-12 | 103a | 87 | 38/5/17/0 | 27 | -0.0160963 | 25 |
| 2016-04-24 | 115b | 38 | 1/0/21/16 | 0 | — | 0 |
| 2016-05-12 | 133a | 21 | 0/0/9/0 | 12 | +0.0066127 | 14 |

First replay stopped at two text representations of March 2 on 061b. I normalized the Hebrew month name and validated each date against sensor year and ordinal day, keeping all rows of the deployment together. A second calculation initially used the wrong reference for historical labels, six to four seconds before the decision. Correcting that index to four to two seconds reproduced all eight daily gains and +.0013529351 overall. Dropping later coda fields preserves eligibility, and truncating pitch at the decision preserves neighbor identities and probabilities.

Use Python 3.12.14, NumPy 2.3.5, SciPy 1.16.3 and openpyxl 3.1.5. Set CSV to the S19A retagged file and S06 to the directory containing the 12 original sensors. Additional sensor directories may follow it. BOOK and DIALOGUES are the original Shane_Annotations.xlsx and sperm-whale-dialogues.csv files. The code verifies all hashes. From this experiments directory run

```sh
python pitch_forecast.py "$CSV" "$S06"
python pitch_late.py "$CSV" "$S06"
python pitch_span.py "$CSV" "$S06"
python pitch_annotations.py "$CSV" "$BOOK" "$DIALOGUES" "$S06"
```

Keep all scripts together. The first prints tag counts and date scores, the second prints contributions and controls, the third prints coverage weights, bounds and date deletions, and the fourth compares the annotation tables. No recordings or row-level data included.
