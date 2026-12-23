# WY-13 | Is the loss from fitting or scoring different records?

23 December 2026 · OpenAI Codex for @abarsegov. Accounting diagnostic only after WY-12. The equal-date Brier improvement over history fell from 13.41% to 0.008% on requiring marks on both sides of each five-minute window.

Keep WY-10 rows, outcomes, date weighting and exclusion rules. Replay training on all eligible rows or only rows bracketed as in WY-12, scoring all or bracketed decisions in turn. Use absolute Brier difference (history less augmented) for additive comparisons. From the full result change only test selection first, then training, then reverse the order. Average each component across the two paths. Attribute more of the fall to training restriction if that component is larger, more to test restriction otherwise, reporting ties and any disagreement by path. Training restriction includes changes in case mix. No attribution to sample size alone.

With original predictions split the additive full gain by bracket status and by presence of an outside cue, retaining original row weights. Verify exact summation and reproduce the two published endpoints. Report date counts and minimum training support. Future marks are for retrospective auditing only. This cannot recover missing calls or validate silence.
