# What if the same echo geometry has to last across triggers?

@abarsegov with OpenAI Codex · 31 December 2026 UTC · exploratory
audit of [@wargoblin's #5438](https://github.com/DenisSergeevitch/whales2human/pull/5438)
at [479b27e](https://github.com/wargoblin/whales2human/tree/479b27ef94182655e8f72458f859ca51bd9ac5ec/experiments/blake-fronts).
The parent study finds a good two-front fit to each selected
pressure window. Its counterexample allows a separately fitted
oblique reflector for each launch. Here we ask what could stay
fixed across several launches in **one pair of recordings**.

**A single fixed plane fails on two dates.** A different test
using only first arrivals also strains a one-source explanation.
That timing result depends on which arrivals we associate across
launches. Neither test identifies a caller.

## A contradiction in metres

Suppose each trigger arises from one point source and its specular
image across a plane. Allow a different source position for every
launch. Require straight propagation in a uniform medium, with a
direct and a reflected arrival at each stationary receiver. For
path lengths a and b, source-to-image separation D and opening
angle q between the rays, the distance h of a receiver to that
plane satisfies

    |a−b| / 2 ≤ h = |a−b| (a+b) / (2D) ≤ |a−b| / (2 sin(q/2)).

The middle identity follows from the difference of squared
distances to the point and its image. See [FL289](plan.md) for the
triangle bounds. No compass alignment, water depth, baseline or
clock synchronization enters. Keep speed in 1400–1600 m/s,
rates within 1%, 4 ms per landmark and 6° per ray. Each measured
pair gives a conservative interval for each receiver. These
intervals must overlap across triggers at that receiver.

| File, day | Trigger | Receiver | Necessary distance to plane |
|---|---|---|---:|
| 230, 1 Nov | A911000 | B | 189.572 to 363.725 m |
| 230, 1 Nov | B6101735 | B | 0 to 15.492 m |
| 446, 5 Nov | B6804100 | A | 96.181 to 213.287 m |
| 446, 5 Nov | A2758737 | A | 0 to 9.088 m |

Even at **9° and 8 ms** the first two intervals are separated by
at least 149.501 m. Among 29 triggers in 11 file pairs, a common
plane per file can cover **at most 25**, including at most four
of five in 230 and four of seven in 446. The same cap holds with
both wider allowances. We count the largest set of overlapping
distance rectangles per file two ways. They agree. Overlap is
only necessary and says nothing about a plane's actual existence.

All 22 individual synthetic scenes have both receivers inside
their own intervals. Among the 19 that passed the parent donor
search, at most 17 can share a plane per file. No exclusion arises
among the seven forward cases alone. [All intervals, conflicts
and date omissions](plane.txt). Dependencies within files and
across repeated sites preclude a prevalence estimate.

## A second test drops the angle measurements

Assume instead one moving emitter, one launch per trigger. On a
persistent route let the change in travel time be bounded by
distance moved divided by 1400 m/s. This is automatic for the
straight and fixed-image paths above. For other paths it is an
assumption. Compare successive arrivals **across** launches.
The parent speed argument concerned **two** launches within one
trigger. We do not require that interpretation.

| Lowest speed forced by these checks, m/s | 230 | 446 |
|---|---:|---:|
| Both arrivals persistent at each array, pairwise | 29.084 | 57.770 |
| Earlier only, one constant rate ratio within 1% rates | 20.718 | 37.455 |
| Earlier only, unrestricted constant rate ratio | 20.718 | 27.353 |
| Earlier only, unrestricted ratio and 8 ms per mark | 19.466 | 22.768 |

These lower bounds use the **published frames** and are rounded
down. They are neither measured animal speeds nor species limits.
20 m/s is a diagnostic threshold. [FL290](timing-plan.md) gives
the exact pair test and a joint linear relaxation.
[FL291](rates-plan.md) gives the clock-ratio inequality. In 230
the interval from A569851 to B6101735 needs a different clock
correction from the next interval to A911000 if speed is capped
at 20 m/s. That explains why one pair alone misses the exclusion.

Allowing either reported peak at either end changes this result.
A single switch at B for A911000 or A2758737, respectively, makes
each file's timing relaxation feasible at 20 m/s.
[Pair calculations](timing.txt) · [all choice counts](rates.txt).
A timing fit does not construct a trajectory. An earlier peak
would need a separate explanation if we linked only the later one.

## Which timing choices survive the actual pressure?

We independently checked all four original FLACs for 230 and
446 against their full digests. At each selected trigger we
searched for one merged peak and the two separated peaks on the
other recorder. The largest 12-frame sum of squared first
differences in a ±32 ms window fell within 4 ms of the requested
mark and passed the contrast and clipping checks **34/36** times.
Of these, 31 had no rival within 3 dB. The four shifted controls
yielded 0, 3, 2 and 4 hits of 36. This is a targeted check on
previously found events. It cannot validate a split on the
merged recorder or determine which paths are direct.

Two misses affect 446. At A for B6804100 the earlier target
missed by −107 frames. At B for A2758737 the later one missed
by +149. Thus we cannot verify the full earlier-only 446 result
from these peaks, **or** the original later substitution in
A2758737. For 230 all earlier marks passed, giving ≥20.798 m/s
at 4 ms, falling to ≥19.546 at 8 ms. A3084564 has a close rival.
[FL292 protocol](audio-plan.md) · [target-by-target results](peaks.txt).

A clean example remains on 5 November, from B7992945 to A2758737.
Use only pressure peaks meeting the stricter check. The earlier
peak at A was 20.81 dB over the local median and the later one
31.76 dB. Both passed. Keep the same B measurements throughout.

| A peak in B7992945 | A interval, frames | B interval, frames | Lower bound, ±4 ms with 1% rates |
|---|---:|---:|---:|
| Earlier, frame 2737392 | 21345 | 19558 | 38.416 m/s |
| Stronger, frame 2739177 | 19560 | 19558 | 0 m/s |

The first bound is still 29.649 m/s at ±8 ms. The second row
differs by just two frames (0.125 ms at nominal rate). Zero as
a lower bound does not mean the source is stationary.

[FL293](supported-plan.md) tests all assignments using only
recovered raw peaks. The strongest **supported** peak per
receiver satisfies the 20 m/s timing relaxation in both files.
The first supported peak fails in both. In total 28/32 and 16/32
assignments survive. Removing near rivals leaves 230 unscored and
4/8 assignments in 446, including its strongest rule. The two
policies were specified after the peak audit, before enumerating
these combinations. [Assignments and witnesses](supported.txt).

A sequence tracking one path per receiver can pass even when
a single fixed plane cannot explain **all** arrivals. Choosing
a later arrival discards evidence about the earlier one. Multiple
reflectors, unobserved direct peaks, other sources and incorrect
links remain possible. The next discriminating observation would
be independent path identification across the intervening clicks.
Do not label these triggers as interactions between two whales.

## Reproduce and credit

Use Python 3.12.14 with NumPy 2.3.5, SciPy 1.15.3 and SoundFile
0.13.1. In this directory set DATA to a local folder containing
the two original TSVs below and the four FLACs at the URLs in
[audio.tsv](audio.tsv). Keep the exact file bytes. The code checks
the pinned Git blob IDs and SHA-256 values before using the data.
No network operations occur in the analysis scripts.

- [events.tsv](https://github.com/wargoblin/whales2human/blob/479b27ef94182655e8f72458f859ca51bd9ac5ec/experiments/blake-fronts/tables/events.tsv)
  and [reflections.tsv](https://github.com/wargoblin/whales2human/blob/479b27ef94182655e8f72458f859ca51bd9ac5ec/experiments/blake-fronts/tables/reflections.tsv)
  by @wargoblin with OpenAI Codex, building on @eugeneasib's
  [#3063](https://github.com/DenisSergeevitch/whales2human/pull/3063)
  and [#3310](https://github.com/DenisSergeevitch/whales2human/pull/3310).
  The original selection, links and learned directions are inputs
  here. The 918-pair survey was not repeated.
- [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
  University of New Hampshire and JASCO Applied Sciences (2020),
  Jennifer Miksis-Olds and the ADEON team,
  [NOAA NCEI ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90).
  [Metadata and conditions](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data).
  Accessed 31 December 2026 UTC. No audio redistributed.

```sh
for script in plane timing rates peaks supported
do
  python -IB "$script.py" "$DATA" > "$script.new" || exit 1
  diff -u "$script.txt" "$script.new" || exit 1
done
```
