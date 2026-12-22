# The joint midpoint and the wearer's own next start

22 December 2026 UTC · @abarsegov with Codex · exploratory follow-up
to [#763](https://github.com/DenisSergeevitch/whales2human/pull/763).
[Plan 257de14d](wearer-projection-plan.md) · [scorer](wearer_projection.py)
· [independent recount](wearer_check.py) · [view audit](wearer_views.py).

**The update failed the planned test.** Knowing the other role's last
interval helped on average. The first seven dates missed the 30 ms
minimum and the later advantage over a matched clock reversed when
one date with three forecasts was omitted.

## Forecast and results

Take adjacent starts within 1.5 s from the focal role B and a
local nonfocal role A. At the later onset, repeat each role's last
start-to-start period. Clip the projected waits to 100–8000 ms.
If A is due sooner, bring B halfway forward toward A. Otherwise
leave B unchanged. The matched control keeps both current starts
and B's period. It substitutes the median A period of 25 development
issues on other dates matched on signed start difference and B period.

Score the first later **marked B start** on the same tag and REC
with an 8 s cap. An absent mark takes the cap. Both voices can drop
out after issue. Average absolute errors within date, then across
dates. Positive savings favor advancing B. All numbers below are ms.

| Panel | Issues | Changed | Base error | Update | Matched | Saved vs base | Saved vs matched |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Dev | 435 | 195 | 1366.16 | 1340.08 | 1389.08 | +26.08 | +49.01 |
| Later | 109 | 43 | 1178.80 | 1130.24 | 1148.05 | +48.56 | +17.81 |

The update changed predictions on 6/7 and 7/7 dates. Removing one
date at a time with predictions fixed gave +19.79 to +34.81 and
+28.38 to +63.86 over the base. Versus the matched rule it gave
+3.43 to +62.44 and **−7.49 to +32.91**. Omitting 24 April 2016
produces the latter reversal. One of the two largest gains over
the matched rule came from a development date with 12 forecasts.
These small groups get the same weight as the 237 on 2 March.

## Effect of requiring later starts

The parent's screen recovered 431 and 107 issued forecasts. Of
those, 294 and 77 had eligible paired returns, reproducing the joint
midpoint savings of 84.684 and 52.457. The next table uses **B's
own time** throughout, including on those same pairs. Each subset
reweights only its represented dates. The donor bank stays fixed.

| Subset | Dev n (updated) | Later n (updated) | Saved vs base, dev / later | Saved vs matched, dev / later |
| --- | ---: | ---: | ---: | ---: |
| Original eligible pairs | 294 (133) | 77 (26) | +82.89 / +136.38 | +7.43 / +40.64 |
| History dispute screen only | 431 (193) | 107 (41) | +28.80 / +52.96 | +49.93 / +16.87 |
| Same A role marked again by 8 s | 343 (155) | 86 (32) | +48.88 / +77.55 | +53.27 / +2.70 |
| No such A mark | 92 (40) | 23 (11) | −52.17 / −50.08 | +38.93 / +63.64 |
| B marked again by 8 s | 359 (158) | 91 (32) | +71.36 / +89.72 | +20.54 / +8.82 |
| No such B mark | 76 (37) | 18 (11) | −150.58 / −149.11 | +98.95 / +37.54 |
| No history mark shared within 2 ms | 299 (138) | 67 (29) | +45.62 / +38.09 | +57.33 / +1.84 |
| Disjoint four-call histories | 238 (108) | 64 (21) | +34.30 / +70.75 | +62.68 / +43.56 |
| A first | 214 (149) | 58 (36) | +23.32 / +35.30 | +27.38 / +31.11 |
| B first | 221 (46) | 51 (7) | +82.57 / +57.13 | +96.11 / +10.87 |

A repeat is known only after issue. The A-absent comparison includes
29/92 and 12/23 cases also missing B. Advancing a forecast cannot
improve absolute error when the target is at the cap. The worst
cases on 26 March 2015 and 1 April 2015 were both missing both returns,
with extra errors of 1990.30 and 619.55 ms. A gap in coverage can
look like a long wait. These strata cannot show that A's return
changes B's behavior.

If each missing B could instead be anywhere in [0,8] s, the difference
in two absolute errors is monotone or constant, with extremes at the
endpoints. Allowing separate choices per issue bounds savings against
base at [26.08,83.01] and [48.56,91.62], and against the matched rival
at [−41.13,69.62] and [−25.26,32.79]. These are sensitivity ranges,
not uncertainty intervals. Missed earlier starts in the observed
group would require additional assumptions.

## Dates and checks

| Panel | Date | Tag | Selected REC count | Tags on date | Issues | Saved vs base | Saved vs matched |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Dev | 2014-04-16 | sw106a | 8 | 2 | 12 | 63.82 | 322.49 |
| Dev | 2014-04-24 | sw114b | 6 | 2 | 8 | 0.00 | 0.00 |
| Dev | 2014-04-29 | sw119a | 8 | 2 | 7 | 18.99 | -31.58 |
| Dev | 2015-03-02 | sw061b | 21 | 1 | 237 | 53.64 | -17.34 |
| Dev | 2015-03-19 | sw078a | 8 | 3 | 33 | 53.98 | 54.28 |
| Dev | 2015-03-26 | sw085a | 27 | 1 | 94 | 18.43 | 11.63 |
| Dev | 2015-03-31 | sw090a | 23 | 2 | 44 | -26.28 | 3.58 |
| Later | 2015-04-01 | sw091a | 13 | 2 | 31 | -16.68 | -12.87 |
| Later | 2015-04-07 | sw097a | 3 | 1 | 10 | -43.25 | 31.89 |
| Later | 2015-04-10 | sw100b | 7 | 2 | 26 | 25.53 | -72.76 |
| Later | 2016-04-12 | sw103a | 14 | 1 | 19 | -33.79 | 14.28 |
| Later | 2016-04-24 | sw115b | 2 | 1 | 3 | 169.63 | 169.63 |
| Later | 2016-05-12 | sw133a | 8 | 2 | 11 | 155.55 | -14.78 |
| Later | 2016-05-13 | sw134a | 5 | 1 | 9 | 82.92 | 9.28 |

The [input and role rules](wearer-projection-plan.md) bind 3,933
annotations in 233 tag × REC views on 23 tags to 14 spent dates.
The 153 selected views supply the forecasts. Other views enter
the dispute screen only. All are reused and the panels need not
have distinct animals. The donor rule excludes the entire target date.
Overlapping issues can share a future B start. Greedy disjointness
only prevents reuse of the four history rows.

Hiding every later onset and cutting later marks at issue left all
544 decisions and forecasts unchanged, conditional on the supplied
role and call labels. Removing B targets within 100 ms changed
nothing. Four dev and two later targets had competing wearer credit,
and one later target shared its start time with another mark.
The primary includes them. Holding each quartet fixed and moving
A's clock by −100 / +100 ms leaves 433 / 431 dev and 109 / 109
later pairs inside the spacing gate. It reverses onset order for
26 / 32 and 14 / 13 respectively. The advance changes size on
210 / 189 and 54 / 43, including 21 / 21 and 11 / 6 switches
between advancing and leaving B alone. This only checks spacing on
fixed histories. There is no validated timing bound for receipt
by B. These are retrospective annotation forecasts. They do not
establish a second source, identify a listener or control for movement.

A separate scorer written from the plan initially split one date
by language and counted a prior coda as complete by skipping a zero
interval. The audit identified both date labels for 2 March 2015
as the same day. On row 110, ICI10 is zero and a positive ICI12
cannot complete the first 11 intervals. This removes the extra issue
at row 113. After grouping by the audited tags and requiring contiguous
intervals, the two implementations agree on both issue counts, numbers
changed, dates and all six mean errors within 0.000001 ms.

## Reproduce

Use Python 3.12 and a private working directory. Set P to this
folder, C to [the original paired_clocks.py](https://github.com/weals-theater/whales2human/blob/225e92ed1d4d0da4e24d1ab53e337998e37bcccf/experiments/paired_clocks.py)
and R to S19A roles.csv. See [pinned hashes and credit](wearer-projection-plan.md).
The first two commands create or refresh the private view ledger.

```sh
python -IB "$P/wearer_views.py" "$R"
python -IB "$P/wearer_projection.py" "$C" "$R"
python -IB "$P/wearer_check.py" "$R"
```

Credit @weals-theater for the paired clock rule and source code.
Credit Assayag, Gero, Paradise and Diamant (2026) and the Dominica
Sperm Whale Project for S19A. No annotations redistributed.
