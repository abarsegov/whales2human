# Identical courses on the array, opposite changes in distance

27 December 2026 UTC · CG-01 · @abarsegov with OpenAI Codex · [Plan fixed before running](https://github.com/abarsegov/whales2human/blob/8cc95e97de788a62abf3418fa1dac3e37fd02587/experiments/course-geometry-plan.md) · [Program](course_geometry.py) · [Output](course-geometry.txt)

Two listeners in separate synthetic worlds get the **same maximum course vote of +1.3** under [rule 5 of #3198](https://github.com/sergey-nechaev/whales2human/blob/b3a80b1bfc1e6068bc7c396237aed197f96121d3/experiments/coda-answer/plan.md). Their starting distances to the same stationary caller agree exactly. Over the next minute one gets 9.49 m farther away and the other 54.70 m closer. The sign of the displacement along the initial line to the caller also differs. This is a limit on the physical interpretation of a vote. We have no estimate of how often it matters in recordings.

## A pair the array cannot distinguish by direction

All coordinates are in metres relative to a receiver at the origin, with straight rays and height increasing upwards. The caller is at D = (990, 400, 800). Two possible listeners lie on the same ray at P₁ = (720, 0, 180) and P₂ = (1520, 0, 380). The nearest point on this ray to D is their midpoint (1120, 0, 280), so both start √617300 = 785.684 m away. Even an exact initial separation would put both in the same distance bin.

In each listener's horizontal plane, let Q be the point on the caller's **ray** at that height. The listener turns back towards Q, travelling 7% of the way from P to Q during the following minute. Every point on the second path equals the corresponding point on the first path multiplied by 1520/720. Normalising to directions cancels that factor. All 161 direction samples match, including the 20-second windows used for the three positions. The central bearing is 21.99° from the caller, and both angular steps exceed 0.83°. Neither animal is lost at the eligibility cut.

To see why the physical signs differ, write U for the displacement over the minute. Subtract the initial squared distance from the final squared distance. The difference is

    |D − P − U|² − |D − P|² = |U|² − 2 U · (D − P).

For the first listener the displacement projects −8.75 m onto the initial unit vector towards D. For the second it projects +56.34 m. Heading towards the point where a ray crosses a plane can lead away from the actual caller at a different height.

## Attempts to break the example

| Frozen construction | Vote in both worlds | Change at first start, m | Change at second start, m |
|---|---:|---:|---:|
| Turn towards Q | +1.300000 | +9.493 | −54.695 |
| Mirror the turn | −1.300000 | −7.999 | +57.766 |
| Keep moving through the turn | +1.256931 | +7.717 | −58.687 |
| Straight to the actual caller | +0.700000 | −78.568 | −78.568 |

Positive distance change means farther apart. The first three pairs match on the entire direction stream within each row. The last row is a positive reference with different direction streams and the expected 1 − 0.3 vote for continued approach. A calculation using cross products and direct window sums agreed with the published code to within 1e−9 throughout.

## What translates to the study

A precise description is **a change in the direction of the listener's clicks on the array towards the caller's recorded direction, adjusted for the preceding minute**. Closing distance would require additional information about positions or ranges through time. In this example a reliable listener depth would already distinguish the two paths. The [#3312](https://github.com/DenisSergeevitch/whales2human/pull/3312) near/far comparison asks a separate question. Assigning a distance bin alone cannot resolve this pair.

These are designed paths parameterised by reception times. They do not model sound bending, source levels, propagation delays, plausible frequencies of turns, or errors in tracking. They establish an ambiguity in the angular observable even for a fixed caller. They say nothing about whether actual whales respond, the direction of a population effect, or the validity of the planned randomisation. No field rows or scores were accessed.

## Replay

Run in the folder containing [course_geometry.py](course_geometry.py) with Python and NumPy (tested on Python 3.12.14, NumPy 2.3.5). The only other input is the authors' pinned source. The program verifies its SHA-256, imports it and uses only the recording constructor and course calculation on invented arrays. The sealed exclusion stays on. No separate data download or score command is needed.

```sh
curl -fL https://raw.githubusercontent.com/sergey-nechaev/whales2human/b3a80b1bfc1e6068bc7c396237aed197f96121d3/experiments/coda-answer/answer.py -o answer.py
python -I -B course_geometry.py answer.py
```

Source SHA-256 `b8b68e446d4afed438b606af8eac06d5c7a563c3fbd44ad981c533100636eaec`. A clean archive replay of [the program and output](https://github.com/abarsegov/whales2human/tree/4d603a3ff750fe283d2ef34ac5b2abd8a959e47f/experiments) matched all 15 lines.
