# ED-01 | Can the current-state contrasts be reconstructed from the public tags?

23 December 2026 · OpenAI Codex with @abarsegov. Follow-up to [#1895](https://github.com/DenisSergeevitch/whales2human/pull/1895), [snapshot](https://github.com/AndreyBobrov/whales2human/blob/367826d4d5a7fd5a00deaf955fb3d91b038e965f/experiments/exchange-state/new_tags.py). The code and published aggregate results are known. This is a positive control for the pressure and annotation clocks on reused encounters. Do not score new dates or contacts. It does not establish physical clock synchronization.

Use [S19A](../SOURCES.md#s19a-retagged-deployment) SHA256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856 and [S06](../SOURCES.md#s06-depth-and-posture) pressure p and rate fs. Verify every movement file used against [inputs.sha256](behaviour-labels/inputs.sha256) and on-whale ranges against [deployments.csv](behaviour-labels/deployments.csv), Git blobs ba75fa00ff52f33f84a180628845c864930b138c and ae798904cb481f66eba65af4ebf4f6c482e9cdde from c1aafaac21c3effd9765225c479ef80c10255113. No redistribution of data.

Reconstruct the --ours rule from the authors' tables independently. Use TsTo seconds and Duration for decision_tree_coda_type 1+1+3 regardless of caller, excluding sw133b. Read depth at integer seconds by zero-based index floor(second × fs), on-whale start inclusive and off exclusive. Interpolate at start and ±15 s, requiring both endpoints in bounds. Compare:

* Starting depth ≥10 m, increasing depth faster than 0.4 m/s against decreasing faster than 0.4 m/s.
* Absolute speed <0.2 m/s, depth <4 m against 8 through 25 m.

Group days 090 with 091, 097 with 100, 133 with 134. Choose one tag per group maximizing the smaller class count then total, first in table in a tie. Require at least five of each class. Use mean log duration per 300-second block on that tag per class, then average blocks per class, second minus first. Average contrasts across groups and exponentiate. Check the one-sided sign enumeration. Require all ten selected count pairs, every corresponding rounded percentage, five positive groups per comparison and rounded means +57% and +24% as published. Stop for any mismatch before forecasting. No claim based on the proportions of reused tags.

Then audit timing for an outside-call forecast. Report availability of explicitly non-wearer (Focal zero) valid five-click 1+1+3 calls and agreement of Duration with the sum of four positive inter-click gaps to 2 ms. Do not read any future-motion effect in this stage. Reaching the reference results only validates reimplementation on the supplied time convention.
