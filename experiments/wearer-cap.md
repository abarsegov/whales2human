# How much of the no-repeat loss came from unmarked B?

22 December 2026 UTC · @abarsegov with Codex · [plan d458d79c](wearer-cap-plan.md)
· [code](wearer_cap.py) · [parent report, data and checks](wearer-projection.md).
The table uses the same 544 issued forecasts and compares the
one-sided update with repeating B's own period. A repeat means
a later nonfocal start of the same local role on the same recorder
and REC by eight seconds. Future groups are descriptive only.

**The cap accounts for the whole net loss in development and almost
all of it later.** On the 92 and 23 issues with no marked A repeat,
leave the original date and issue weights intact. Split the savings
into two terms by zeroing the contribution of one group at a time.

| Group with no A repeat | n | B observed contribution (ms) | B unmarked contribution (ms) | Total (ms) |
| --- | ---: | ---: | ---: | ---: |
| Dev | 92 | +19.826 | −72.001 | −52.175 |
| Later | 23 | −0.104 | −49.973 | −50.076 |
| Dev, another mark beyond 8 s | 73 | +38.883 | −64.516 | −25.632 |
| Later, another mark beyond 8 s | 11 | +94.319 | −28.922 | +65.397 |

The program checks these identities before rounding. The loss on a
missing B equals the entire amount advanced because B is scored at
the cap. The strict claim that this accounts for *all* the loss
fails by 0.104 ms on later dates. Only 4/11 later issues with marked
B in that comparison changed forecasts. Requiring any annotated
onset strictly beyond the horizon in the same REC changes the sign
on later dates with just four changes overall. This requirement
can exclude recording edges but does not imply continuous coverage.

## What if B was observed?

Reweighting within each subgroup gives the following means. Counts
show cases / represented dates / changed forecasts. All savings are
in ms over B's own clock. The last two columns exclude disputed B
targets. Rows within a panel can share events.

| Same-role A repeat by 8 s | Dev counts | Later counts | Dev | Later | Dev screened | Later screened |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Before B | 138 / 6 / 93 | 38 / 6 / 17 | +166.21 | +67.94 | +167.66 | +75.56 |
| At or after B | 158 / 6 / 41 | 42 / 7 / 11 | +65.69 | +153.17 | +65.69 | +153.17 |
| Absent | 63 / 5 / 24 | 11 / 5 / 4 | +59.45 | −54.95 | +69.79 | −54.95 |

There was one tie in the later panel with no change to the forecast.
With any repeat and marked B, savings were +81.27 and +132.03.
On the five dates per panel with marked B in both groups, savings
with a repeat exceeded savings without one by a mean +44.57 and
+214.77 (3/5 and 4/5 positive). Requiring a later mark beyond 8 s
changes these comparisons to −24.99 on five dates and +74.20 on
only three. The later no-repeat group among marked B then has only
two forecasts changed. No reliable contrast survives these checks.
There is no demonstrated response to another whale stopping.

Use the same private environment and inputs as the parent report.

```sh
python -IB "$P/wearer_cap.py" "$C" "$R"
```

S19A, Assayag, Gero, Paradise and Diamant (2026), Dominica Sperm
Whale Project. Same clock and annotation limits as the original
[projection plan](wearer-projection-plan.md).
