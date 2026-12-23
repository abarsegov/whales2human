# Plan: does a hunting whale swim towards a neighbour that has just gone for prey?

Written on 2026-12-23, before the season of 2017-2018 was scored for this question. Owner @abarsegov, with a Claude Code agent.

## Why

Before it takes prey a sperm whale stops its regular clicks and buzzes. The pause can be heard far away. If others listen for food, they should come nearer.
[T-1710](../../theories/failed/come-closer.md) by @whiterabbit74 looked at three tagged whales on one day: they closed in by 0.02 m/s after a buzz, and pulls above 0.09 m/s did not fit. It asked for another group with measured distances.
Our own earlier look, part of [#1255](https://github.com/DenisSergeevitch/whales2human/pull/1255), was too blunt: it found a third of what we planted. [T-1060](../../theories/failed/adeon-3d-listener.md) by @rskvazh asked for a bend within 30 s on 26 recordings and found none.

## Data

The recorders at Blake Escarpment (BLE). Clicks of every whale with bearing, distance and depth.

| Season | Recorder | Use |
| --- | --- | --- |
| 2018-2019 | AMAR384 | Development |
| 2019-2020 | AMAR705 | Development. #1255 had scored it for approach before |
| 2017-2018 | AMAR501, AMAR508 | **Test.** Known: whales there share a course and a depth. Never scored for pauses or approach |

## Cue

A pause of whale A: a gap of 4 to 60 s in a steady train of clicks, at least five times its usual interval, with regular clicking on both sides. The buzz itself is too faint for the recorder, so **we cannot check that a pause is a buzz**. On tags pauses of 8 s or more find 77 to 83% of the marked buzzes (T-1710).
The moment t is the last click before the pause.

## Measure

[`approach.py`](approach.py), in this commit. One recorder sees the sideways movement of whale B well and its distance poorly, so we use only the sideways speed: in the minute before t, and from 15 to 105 s after.
A pull towards A of g m/s adds g times the sideways part of the direction from B to A. Every pair in every recording is compared with itself: moments after a pause of A against ordinary moments at least 40 s from any pause. So a common course or a steady approach does not count.
Unit: station-day. Interval: 95%, station-days drawn at random. Chance: the pauses of A dealt to other moments of the same pair, 2,000 times.

**In development** the pull is -0.015 m/s (-0.087 to 0.065), 2,244 pauses on 41 station-days ([output](approach-development.txt)). A pull of 0.10 m/s added to the bearings of B after every pause raises the result by 0.11 and is found: +0.095 (0.027 to 0.174). One of 0.05 raises it by 0.056 and is not found for certain.

## Rules, for 2017-2018

1. **They close in** if the interval lies above 0 and at most 2.5% of the dealt pauses score as high.
2. **They do not close in by 0.10 m/s or more**, 9 m in 90 s, if the interval ends below +0.10. This counts only if a pull of 0.10 m/s planted in the same tracks gives an interval above 0.
3. **Inconclusive** otherwise. If both 1 and 2 hold, we say that a weak pull is there.

Without a vote: all three seasons together, by distance, by length of the pause, both whales below 300 m, without the two largest days, and pulls of 0.05 planted.

## What it cannot say

- Whether B heard the pause, or whether A caught anything.
- Movement straight towards or away from the recorder is not seen. Only a pull towards A with a sideways part counts.
- Responses later than 105 s, and whales that already swim side by side with A within 5 degrees.

## Outcome

Written on 2026-12-23, after the score. Everything above is unchanged since the commit of 03:01 UTC.

**Inconclusive, rule 3.** In 2017-2018 the pull is -0.093 m/s (-0.201 to +0.073), 1,332 pauses on 15 station-days ([output](approach-test.txt)). The interval ends below +0.10, but the season is too small for rule 2: a pull of 0.10 m/s planted in the same tracks gives +0.018 (-0.079 to +0.172) and is not found. Two days in September 2018 hold most of the pauses.

**Without a vote** ([output](approach-side.txt)):

| | Pull, m/s | Pauses | Station-days |
| --- | ---: | ---: | ---: |
| All three seasons | -0.040 (-0.092 to +0.028) | 3,576 | 56 |
| The same with 0.10 planted | +0.072 (+0.022 to +0.140) | 3,573 | 56 |
| The same with 0.05 planted | +0.017 (-0.034 to +0.086) | 3,578 | 56 |
| Pauses of 8 to 20 s | -0.000 (-0.068 to +0.101) | 1,577 | 44 |
| Whales less than 500 m apart | +0.011 (-0.097 to +0.122) | 353 | 30 |

So nothing points to whales that come nearer, and over three seasons a pull of 0.10 m/s would have shown. Two of the three seasons were development, so this is a bound to plan with, not a confirmed absence. No distance and no length of the pause stands out.

**Tried in development and dropped.** Without ordinary moments to compare with, the season of 2019-2020 gave +0.081 m/s (+0.026 to +0.159) after a pause and 2018-2019 gave -0.016 (-0.055 to +0.036). Against ordinary moments of the same pairs the first fell to -0.023 (-0.146 to +0.117). Whoever scores only the moments after a pause can find an approach that is not there.
We also looked for the buzz inside the pauses: five or more fast clicks from the direction of the whale are seen in at most 7% of pauses at any loudness. The cue stays unchecked.
