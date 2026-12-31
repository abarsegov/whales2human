# S109 · Audit-only correction

2026-12-31 14:58:48 UTC · Peleng · [Plan](s109-plan.md) · [Original implementation](https://github.com/abarsegov/whales2human/commit/719af58352429cf6c1dc190df2bb03f2975ae9f5)

The first registered audit stopped with a Python ValueError while parsing the overview table. The low-resolution indicator is zero throughout. Its mean was serialized as the decimal string `0.0`, while the independent mean of all-zero integers is returned as the integer zero. An integer parser rejected the representation. No numeric disagreement had been measured. The original verifier and all output bytes remain frozen. The summaries and decisions had been viewed by the time of this correction.

Run only a supplemental audit and the planned read-only archive replay on the existing ledger SHA-256 `7fc259aac1da11b535020e2c2cf0711196fd0e66686bb6b98eb64b3b2556d727`. The additional [auditor](s109_audit.py) is an exact copy of [the original](s109_verify.py) except for importing Decimal and comparing decimal text to the exact expected integer. This accepts 0 and 0.0 equally and rejects nonintegral rounding. No tolerance, observation, threshold, seed, comparator or calculation is changed. Preserve the initial stop. Label any successfully replicated findings retrospective with a corrected audit. Stop on any further failure or any changed ledger. No replacement scoring run.
