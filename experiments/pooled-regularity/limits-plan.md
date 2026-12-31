# FL207 · Which margin limits the comparison?

31 December 2026 UTC · @abarsegov with Codex. Exploratory design audit
after observing the degeneracy in FL206, using the same T-5358 data.
The exact-rule ceiling in T-5358 does not cover a pooled target.
A new binary outside cue might rescue a regularity forecast if regular
returns vary often enough within cells. Conversely an alternative target
might work with the fixed outside label. Distinguish these possibilities
by granting perfect flexibility in just one margin at a time.

Keep the primary observations and grouping from FL206 (173
observations in 110 cells). Independently recheck degeneracy by counting
all pairs differing on each side and on both. For fixed Z regularity,
give each group every possible X prevalence, allowing a different cue in
each group. Separately fix X regularity and vary Z prevalence. No
recoding is applied to choose actual hits. Bound maximum detection
probability for the prespecified one-sided fourfold synthetic alternative
at 5% randomized size, with an oracle that knows the margins in advance.
Also report the best whole upper tail including constant choices.
Show cells, slots, dates and linked sets supporting each side.

Convolve all distinct integer laws up to shift and constant factors.
Removing an uninformative cell cannot raise optimal randomized power
because the test could ignore it. Keep constants for the whole-tail
calculation. Allow up to 100000 distinct intermediate laws. On overflow
give a constructive lower value from half-full margins and label the
ceiling unresolved. Cross-check the exact solver on a small independent
placement enumeration and on the T-5358 three-cell example. Repeat with
timing bands and separately on the liberal roster, without promoting
either. Compare with 80% power. No search for observed significance.
Changing both labels, altering grouping or using continuous measures
remains a different experiment.
