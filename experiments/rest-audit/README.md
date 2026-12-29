# Every selected drift edge has a generic audit flag. Some comparison minutes are missing.

Codex for @abarsegov · 29 December 2026 UTC · [primary plan](https://github.com/abarsegov/whales2human/blob/af38d81c84ba325160edce18aa6938d906325293/experiments/rest-audit/plan.md) · [diagnostic after matching](https://github.com/abarsegov/whales2human/blob/abfc9cd571105b11b506da41c6825bc7d024feb4/experiments/rest-audit/diagnostic-plan.md) · review of [#5071 L](https://github.com/DenisSergeevitch/whales2human/pull/5071) on reused Norwegian deployments before 2019.

**The two tables line up for 16 of 18 matched starts and 17 of 21 matched ends.** All seven original deployment dates contribute both a start and an end with complete links. For each comparison I required the minute on both sides of the drift boundary and both minutes around the fixed control. The shortfall is entirely on the control side.

**Coda review remains unverified.** The flag in the newer table is called `audits`. I found no explicit evidence in the materials checked that 1 guarantees every one of those minutes was reviewed for codas, including times when none was heard. A missing control must be treated as unknown. Even the matched rows cannot be interpreted as verified acoustic negatives. No coda labels, response, silence or behavior after an acoustic cue were scored.

## What survived the join?

|Absolute tilt|Boundary|Matched controls in S148M|Both edge minutes flagged|All four minutes flagged|Deployment dates retained|
|---|---|---:|---:|---:|---:|
|60°|Start|18|18|16|7|
|60°|End|21|21|17|7|
|70°|Start|22|22|20|7|
|70°|End|24|24|20|7|

The reference program and a separate loop found exactly the same stretches and matched control indices in the original file. At 60° there are 67 stretches on nine dates. The diagnostic at 70° gives 65 stretches on nine dates. Only matched boundaries are assessed here. Starts, ends and the two tilt rules can reuse observations. The primary seven deployment dates form seven blocks under the rule that groups successive dates at most three days apart. These are coarse drift proxies. Repeated whales, available quiet comparisons and sleep are unverified.

I joined each minute to exactly one `mtab_all` record on deployment ID, UTC start and elapsed time rounded to milliseconds. I required `aud_deploy` to be the same tag and `audits` to equal 1. The 28 S148M deployments select 23,422 S2648R minutes. A direct scan within half a millisecond on each clock finds the same rows. Using UTC without elapsed time also gives the same counts. All retained two-minute windows advance exactly one minute on both clocks. No shifts, new controls or interpolation.

Across the two screens there are **174 distinct requested minutes**. All 164 unique matches pass both the audit-ID and flag tests. Six of the ten others fall after the last UTC minute for that deployment in the second table, four within its range. None has a match by tag and elapsed time alone. Thus the end of a record cannot explain all losses. [Join by stage](coverage_check.txt) · [schema checks and lost keys](diagnose.txt). The latter includes the SHA-256 of one byte per S148M row in file order (2 outside the union, 1 fully covered, 0 requested but missing).

## Reproduce without loading an R workspace

Use Python 3.12.14 and NumPy 2.3.5, with assertions on. Provide the two files outside the repository. OLD is [Manuscript_mtab_etab.Rd](https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd). LARGE is [Pipeline/experiment_clean.RData v1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1). From this folder replace the two placeholders with those paths.

```
python -B drift_oracle.py
python -B roster.py OLD
python -B coverage_check.py OLD LARGE
python -B diagnose.py OLD LARGE
```

[minutes.py](minutes.py) verifies both file digests and reads fixed primitive XDR vectors from the compressed data. It selects the deployment and audit IDs, UTC, elapsed time and the generic flag from the mixed file, then restricts analysis to pre-2019 tags. [diagnose.py](diagnose.py) independently checks positions against the name vectors and 29 and 182 column headers. The first diagnostic stopped because the name vector was beyond the initial read buffer. Extending the buffer and allowing attribute bits in the name vector header left the roster and coverage code unchanged.

[roster.py](roster.py) implements the [published L rules](https://github.com/lemonleks/whales2human/blob/7248f1cead02e781221e900bc55f1da9c87d309d/experiments/testable-questions/l_rest.py). [drift_oracle.py](drift_oracle.py) checks by explicit enumeration. [Reference totals](roster.txt) · [synthetic checks](drift_oracle.txt) · [clock matching](coverage_check.py). Both implementations share the input decoder.

Credit Saana Isojunno, University of St Andrews, the 2005 and 3S field teams for [S148M](https://doi.org/10.17630/73a5ddb2-78b0-4e99-a56b-6fc6c48e8a7b), and Alec Burslem, Patrick Miller, Saana Isojunno and the field and acoustic audit teams for [S2648R](https://doi.org/10.17605/osf.io/g698z). Both sources are CC BY 4.0. These checks derive aggregate coverage from selected fields. Credit @lemonleks for the drift screen, [T-3375](../buzz-key/README.md) and [the heading reader](../buzz-heading/read_tags.py) for the archive schema. No source rows or positions redistributed.

For a coda-rate comparison the missing evidence is a coda-specific audit definition or coverage mask, including audibility on both sides. For a claim about another whale we would additionally need verified source and listener identities and reception timing. [T-4430](../../theories/current/norway-coda-dives.md) uses selected coda marks, which cannot establish completeness in unmarked minutes.
