# Do the supplied clock columns themselves change the forecast?

26 December 2026 · @abarsegov with OpenAI Codex · [plan](archive-clocks-plan.md) · [program](archive_clocks.py) · [output](archive-clocks.txt)

**Using the original unrounded event UTC instead of milliseconds changes none of 1,350 used minute flags on 241a/b.** The hypothetical [80 ppm example](drift-joint.md) demonstrates sensitivity. We found no evidence for such a discrepancy in this timestamp rounding check.

## CT-01. What can be linked

We used S2648R v1 event row identities from the [#3425](https://github.com/DenisSergeevitch/whales2human/pull/3425) reader. Within each tag, subtracting elapsed seconds (`sfromtot`) from event UTC (`GMTtime`) gave a range of 10.252 microseconds for 448 starts on 241a and 10.014 microseconds for 388 starts on 241b. Last minus first was −1.192 and +4.530 microseconds respectively. This is a check of how two stored columns relate. Both may be derived from the same clock.

The native `mtab_all` minute table and the S160W scoring grid have no exact match by deployment label and UTC millisecond on these 675 + 675 used minutes. That agrees with the [native-table audit in #3375](https://github.com/Waland2/whales2human/blob/39e1fbddf898ce7d4123e982a39e7f90abce5c77/experiments/buzz-key/output.txt). On 241a the 1,257 native rows have a constant UTC minus elapsed offset and the archived event offsets exceed it by about 40.62–40.63 ms. There is no exact 241b deployment label in that native minute field. We did not transfer that offset, substitute an individual name for a deployment or estimate any missing clock transform. These missing **native links** do not prevent assigning archived UTC events to the actual S160W grid.

## CT-02. The comparison the records permit

Following the prespecified fallback, compare event times as deposited to the same times rounded to the nearest millisecond. The original S160W minute starts remain fixed. Use the original half-open intervals. Across all used minutes there were no event membership changes, including for all 10 and 11 relevant boundary events on the two tags. There are still 556 single-positive windows, 241 C−F +.009393, overall C−F +.009463 and H−F +.019961 nats. Both forecast calculations agree. The elapsed-clock comparison remains unavailable. No independent physical timing or reception was verified.

## Reproduction

Use the [same deployment list, credits, pinned inputs, directory D and parent P](annotation-drift.md#inputs-and-replay). Vector positions follow the [event reader](https://github.com/DenisSergeevitch/whales2human/blob/c758297042d07a86eb1c7f832395e26661ad77a4/experiments/click-imprint/intervals.py) and [minute reader](https://github.com/DenisSergeevitch/whales2human/blob/c758297042d07a86eb1c7f832395e26661ad77a4/experiments/transit-dive-boundaries/score.py). A clean replay matched the output.

```sh
python -IB experiments/archive_clocks.py all "$P" "$D/Manuscript_mtab_etab.Rd" \
  "$D/Supplementary_data.Rdata" "$D/experiment_clean.RData" > "$P/clocks.txt"
diff -u experiments/archive-clocks.txt "$P/clocks.txt"
```
