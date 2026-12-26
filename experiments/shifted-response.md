# A simulated loudness change can also raise the shifted reference

26 Dec 2026 UTC · @abarsegov with OpenAI Codex · pre-score review for [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198). Synthetic inputs only. I used the plan and scoring code. I did not open the row list, listener files, recordings or scores.

## What differs

In [gate, tries and clicks](https://github.com/sergey-nechaev/whales2human/blob/2226004a9b776c7c601d00dadbf58ec22bd0440b/experiments/coda-answer/answer.py#L358-L385), a planted case is ranked against other moves measured before the response was added. In [score](https://github.com/sergey-nechaev/whales2human/blob/2226004a9b776c7c601d00dadbf58ec22bd0440b/experiments/coda-answer/answer.py#L459-L467) both sides use the same recording. If there is a real response, some shifts can see either edge of it. This matters for an **absolute** difference. It is separate from the already corrected rank centering.

**One artificial example.** A click at each second plus 0.5, coda from 150 to 151 s, +10 dB from 153 to 183 s, otherwise constant. For an onset a the score is the absolute difference between the medians in [a−10,a) and [a+2,a+12). At the intended onset this gives 10 dB. Among 269 legal integer onsets in 300 s, 13 see a rise and 13 see a fall. Each edge contributes 11 windows at 10 dB and two at 5 dB. The signed mean is zero. The absolute mean is 240/269 = 0.892 dB. So the contrast becomes 9.108 dB when the same artificial stream is used throughout. [Direct window checks](sr01toy.txt)

## Paired simulations

[SR-01](shifted-response-plan.md) uses 27 groups of four recordings, three evenly spaced opportunities per recording, one steady listener, Gaussian scatter of 4 dB per click and a ±10 dB change beginning at +3 s and lasting 30 s. A common random integer shift moves all three opportunities in each recording together. Each comparison uses the same clicks, responses, eligibility and 999 shifts. Only the shifted reference changes. The effect uses the mean of shifted cases in each group. The two-sided rank includes the observed row in the group centers and counts ties. In [SR-02](shifted-size-plan.md), planned after seeing saturation, there are one or two recordings per group.

At 10% response probability, 200 trials per cell. Each cell gives the percentage passing a single p ≤ .0125 screen with the old reference → with a reference rebuilt from the modified clicks.

| Opportunities | 300 s | 600 s | 1,200 s |
|---|---:|---:|---:|
| 324 | 100 → 100 | 100 → 100 | 100 → 100 |
| 162 | 99.5 → 93.5 | 99.5 → 97.5 | 99 → 98.5 |
| 81 | 92 → 69 | 92 → 82.5 | 91 → 87 |

At 324 opportunities the mean contrasts in dB went from 0.788 to 0.599, 0.791 to 0.697 and 0.812 to 0.765 respectively. The loss at 1,200 s is below the 0.05 dB diagnostic threshold. At 81 opportunities in 300 s, 46 paired trials lost a pass and none gained one, a difference of 23 percentage points (Monte Carlo SE 3.0 points). At 15% response probability the largest screen difference was seven points. Every unmodified control agreed exactly. Full results including controls, SEs and all rates in [SR-01](sr01.txt) and [SR-02](sr02.txt).

These examples show that the two power calculations need not agree. They do not estimate any error in #3198's percentages. They omit tracking, the detection floor, real timing and clustering, earlier looks, subset checks and final decisions. The proposed check is a small paired subset of simulated trials, remeasuring the shifted head windows on each trial's modified clicks under the existing safeguards. Alternatively label the power as conditional on a reference from unmodified recordings. Neither option requires changing the primary test or inspecting a true moment.

[Source](shifted_response.py) · Python 3.12, NumPy 2.3.5. The 40 s buffer correction was committed before the first run. From this checkout:

```sh
python experiments/shifted_response.py toy
python experiments/shifted_response.py sim
python experiments/shifted_response.py size
```
