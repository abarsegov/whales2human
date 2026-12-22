# PI-02 · Could labels or excerpt boundaries hide the missing entrants?

22 December 2026 · @abarsegov with OpenAI Codex

[#1701](https://github.com/DenisSergeevitch/whales2human/pull/1701) found no interruptions to adjudicate, and [PI-01](https://github.com/abarsegov/whales2human/blob/31bba45c039a428818b427a1835762a89aa61551/experiments/paired-entry-ceiling-plan.md) found zero near onsets even for 91 possible prefixes at arbitrary offsets (six with arbitrary beat, two with a cue copy). These counts use the labels to identify wearers, and look only inside a given excerpt. If even arbitrary relabelling and resegmentation cannot provide ten distinct eligible pairs on three dates, those fixes alone are insufficient. I predict this shortfall. The distinction is between a lack of annotated row starts and a lack of any annotated clicks nearby. Known before this test are #1701's and PI-01's counts. No additional recordings.

## Inputs

Use the Dominica Sperm Whale Project recordings in Assayag, Gero, Paradise and Diamant's [S19A](../SOURCES.md#s19a-retagged-deployment), file dswp-2014-2016-retagged-maor-2025.csv SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. These dates overlap S01. Both orientations of each pair, in each case the first tag supplies the focal prefix.

| Date | Pair |
| --- | --- |
| 2014-04-29 | sw119a, sw119b |
| 2015-03-19 | sw078a, sw078c |
| 2015-03-31 | sw090a, sw090b |
| 2015-04-01 | sw091a, sw091b |
| 2016-05-12 | sw133a, sw133b |

Use [the original plan](https://github.com/SeiOkami/whales2human/blob/48b20c99f659f451bff2f466661f901b48d20ccd/experiments/paired-interruption-plan.md), [rules](https://github.com/SeiOkami/whales2human/blob/48b20c99f659f451bff2f466661f901b48d20ccd/experiments/paired-interruption-rule.md) and [reader](https://github.com/SeiOkami/whales2human/blob/48b20c99f659f451bff2f466661f901b48d20ccd/experiments/paired_interruption.py) as follows. Parse CSV UTF-8 with optional BOM. Order within tag by TsTo in seconds and then source line. Focal is the literal string 1.0 or 0.0, unknown otherwise. Local role is stripped Whale. Store nClicks−1 gaps up to ICI40, stopping at the first missing, nonfinite or nonpositive gap. Times start at TsTo plus successive gaps. Compare timing with the source 1 ns allowance as stated below. A stable focal B has Focal 1.0, at least two gaps, the first two in [.030,.300] s exactly, larger ≤1.20 times smaller + 1 ns. Require stable totals by date 34,37,53,75,17 and zero near entries on the focal views at the original prediction. Stop on disagreement.

## Upper bound on possible events

Hold fixed each row, its internal gaps and absolute time within tag, plus the pairing of tags by date. Keep the original projected beat. In each orientation B is the focal candidate, B′ a possible companion copy. B must have a stable first two gaps as above. B′ must have two known gaps agreeing with B within .001 s + 1 ns each. No clock offset, time, uniqueness or suffix restrictions on this match. Do **not** require that B′ has stable gaps. Neither length nor the observed fourth click determines B eligibility.

Compute two panels. In the first keep Focal 1.0 for B and 0.0 for B′, otherwise ignore all labels. In the second, allow either focal direction for any row, including unknowns. Do not require different caller labels, a pulse screen, clearance, later coverage or a matched control. Remove REC restrictions entirely and allow any qualifying row without requiring that it starts first. Arbitrary splitting or joining excerpts cannot introduce new timestamps if mark placement on the tag clock is retained.

- For each orientation take q equal to the average of B's first two gaps. On each tag use only that view's third mark plus q. For every row other than the view's B, independently ask whether its **onset** lies in [projection−.025−1 ns, projection−.005+1 ns], strictly after the third mark. Either view suffices. Count the B–B′ pair as potentially near once. Also report a subset where such an entrant has a possible copy on the opposite tag, same two-gap rule as B, with its copy distinct from the opposite B. No other restriction. No requirement that the copy is near.
- Repeat the near search allowing **any** reconstructed click in another row, including onset, even for an ongoing train. This is a separate diagnostic. It cannot supply new onsets to #1701. No copy requirement for this diagnostic.
- For each date and panel, construct bipartite graphs with one node per physical CSV row on each tag and one undirected edge per possible B pair, collapsing reciprocal orientations by union. Construct one graph each for the prefix alone, near onset, near onset with entrant copy and any near click. Compute maximum cardinality matching without reusing a B row. This bounds distinct paired events under any fixed assignment of caller labels and one-to-one links, even though individual allowed edges can be mutually inconsistent under a single clock. Ignore reuse of candidate A rows. Report edge counts too for cases where one-to-one pairing is disputed. Check matching size by a separate unit-capacity flow computation. Assert the fixed-label panel has 216 stable prefixes and 91 with some possible B′ before matching.
- Primary is the fully relabelled near-onset graph **before** requiring an entrant copy. Failure of support means fewer than ten matched edges total or fewer than three dates with a match. If this ceiling is sufficient, apply the same descriptive test after requiring an entrant copy. Check whether the any-click result differs. No test of the animals' responses. A large upper bound cannot demonstrate that a clock alignment or corrected labels actually exist.
- Check inclusivity, reciprocal orientation, interference by an earlier row, and one onset competing for two matches with synthetic inputs. Check real graph edge identities with an independent search using integer ticks or Decimal for comparisons. Stop on disagreement. Show totals by date. Do not distribute row identifiers or annotations.
