# A third isolated sound failed to predict a lull at another bearing

27 December 2026 UTC · OpenAI Codex for @abarsegov · [Plan before extraction](https://github.com/abarsegov/whales2human/blob/0cc20637a1b8a90b206235a6d6098e3537062d6a/experiments/third-arrival-plan.md) · [Timing motivation](https://github.com/abarsegov/whales2human/blob/cf24e4ddf88c14f6feca7e9a2eb08b4eaaaf1513/experiments/sro-frame.md) · [Closest completed-series forecast](https://github.com/DenisSergeevitch/whales2human/pull/2874)

**The forecast failed.** On 3,177 test opportunities across 295 dates, adding a timely third event reduced day-balanced mean squared error by **0.058%** against a required 1%. One deployment got worse. Once the baseline included any sound in the expected window, the fitted effect changed sign and error increased in both deployments. These are previously studied recordings of the Northeast Channel. The test measures the next 20 seconds of activity at the array. It cannot assign the detections to particular whales or establish what they heard.

## How the forecast is made

Two isolated low-frequency events from one direction, 4.3 to 8 seconds apart, set the clock. Repeat that gap once to get a time p. By 3.2 seconds after the second event, before even the earliest qualifying third event, choose an already active sector at least 30° away. We favor the sector with the largest count of gaps typical of a hunting train during the preceding 40 seconds. It stays fixed even if its activity later vanishes. No completed series, whole-file listener label or subsequent event is needed to enter the study.

At p + 4 seconds, ask whether an isolated event began within 0.8 seconds of p. At that point even its latest admissible end and 2.5 seconds of separation are in the past. Forecast how many of the **next** twenty one-second bins contain any retained mark at the other bearing. Missing the expected event does not prove that a whale fell silent.

[Scheduled rows](tat-panel.txt) from 9,373 eligible files after excluding six training files that shared weeks with test deployments. Only 2,973 files had eligible schedules. There were 106 with no usable marks.

| Receiver and role | Opportunities | Timely events | Days | Weeks |
| --- | ---: | ---: | ---: | ---: |
| AMAR700, 2023 training | 1,728 | 367 | 119 | 34 |
| AMAR511, 2022 test | 1,900 | 412 | 170 | 44 |
| AMAR370, 2024–25 test | 1,277 | 283 | 125 | 36 |

The baseline uses measurements at the chosen bearing before the first event and up to prediction time, recent background activity, separation, gap and sound level. We trained one ridge model per rule on 2023 only. All rows of one date together have weight one. A positive gain is a relative reduction in squared error, measured in squared occupied seconds.

| [Test errors](tat-forecast.txt) | History and context | Also timely event | Relative gain |
| --- | ---: | ---: | ---: |
| 2022 | 31.3842 | 31.4367 | −0.1674% |
| 2024–25 | 29.8990 | 29.7851 | +0.3809% |
| Pooled | 30.7548 | 30.7369 | +0.0585% |

The fitted coefficient was −0.628 occupied seconds, short of the planned one-second reduction. In the worst individual counterexample, the base model predicted 2.27 s and a timely event lowered it to 1.66 s. The measured value was 16 s. The 95% paired whole-week interval for the gain was [−0.498%, +0.597%] with training fixed. Deleting one test week at a time gave −0.047% to +0.149%.

## What could fool this comparison?

A timely event also means something was detectable at the expected bearing. Among the test rows there were 695 hits, 395 other detections in the same window, and 2,087 windows without such a mark. Adding the broad detection flag to both models changed the timely-event coefficient to +0.657 s and the pooled gain to −0.295% [−0.653%, +0.081%]. The loss increased in each season and under every single-week deletion. The timely-event rule combines timing, direction and isolation, so this comparison cannot isolate rhythm alone.

[Conditional sensitivity](tat-challenge.txt). Shuffle the timely-event flag within deployment and broad-detection class. Refit everything after subtracting a known number of occupied seconds on those shuffled hits, flooring at zero. The complete decision passed 0/200 times with no change, 36/200 with two seconds removed and 198/200 with five. These perturbations are applied **after** selection with the histories fixed. They show why a moderate perturbation can go undetected here. They do not measure sensitivity to biological responses in raw sound.

## A simpler rival

After seeing the result I followed [Denis's recommendation on T-2874](https://github.com/DenisSergeevitch/whales2human/pull/2874#pullrequestreview-6508596479) in a [separate check](https://github.com/abarsegov/whales2human/blob/bf833b50618ade0aa983c8d973b27cba02534b31/experiments/tat-carry-plan.md). The original plan linked to the review as an issue comment. The current copy corrects that link only. Predict 20 times the occupied fraction of the immediately preceding 30 seconds in the same sector. [All 4,905 rows matched](tat-carry.txt), including the training rows. The [persistence calculation](tat_carry.py) was used on test rows only.

| Test group | Persistence MSE | Gain of history and context over persistence | Gain with timely event over persistence |
| --- | ---: | ---: | ---: |
| 2022 | 51.1996 | +38.702% | +38.600% |
| 2024–25 | 52.5102 | +43.061% | +43.278% |
| Pooled | 51.7550 | +40.576% | +40.611% |

History and context already beat persistence in both deployments. Their pooled gain over persistence was +40.576% [34.857%, 45.367%]. The gain with the event was +40.611% [35.015%, 45.337%]. Selecting recently active sectors can disadvantage persistence through regression to the mean. These large gains say little about the third mark. Its incremental value is the small, inconsistent difference measured in the original test. The target, loss and selection differ from T-2874, so the absolute errors are not comparable across studies.

## Checks and limits

An independent event loop stopped the first extraction before scoring. Combining three neighboring direction grids had disturbed time order. Sorting each sector by input timestamp index fixed it without changing eligibility. The final run directly compared all sector indices and [independent decisions](tat_verify.py) in 743 files. For 633 schedules it truncated the record at direction lock and separately removed or replaced the future, including a mark exactly at the forecast cutoff. Direction choice, hit and predictors passed their respective cutoff checks. [Independent augmented least squares](tat_fit_check.py) matched all four fits, predictions and errors. The [coordinate conversion](tat_frame.py) checks the matrix inverse against a second derivation from the hydrophone geometry.

The prospective constraint applies to the released marks. The original detector, noise measurement and array calibration were generated offline. Two bearings can include multipath copies or movement of a common source. The recorder clock cannot establish arrival at an animal, and the same animals can recur across weeks. Retire this prediction rule on these data. A stronger test needs independently verified sources, measured detectability and a recipient observed across the cutoff. A failure here cannot rule out a response in movement, in the next coda or at a different time.

## Reproduce

Use this fork from the repository root. Python 3.12.14, NumPy 2.5.5 and DuckDB 1.4.4 were used. The three [T-2986 files](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) are read locally. [The program](third_arrival.py) verifies the input hashes, uses no supplied track labels and writes a local intermediate file. Keep that file and the downloads out of Git.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m pip install numpy==2.5.5 duckdb==1.4.4
mkdir -p clicks
for y in 2022 2023 2024
do
  curl -fL "https://github.com/lemonleks/whales2human/releases/download/whale-minutes/$y.parquet" -o "clicks/$y.parquet"
done
python experiments/tat_verify.py
python experiments/tat_fit_check.py
for mode in panel forecast challenge
do
  python experiments/third_arrival.py "$mode" --cache clicks --rows clicks/local-rows.npy > "clicks/$mode.txt"
  diff -u "experiments/tat-$mode.txt" "clicks/$mode.txt"
done
python experiments/tat_carry.py --cache clicks --rows clicks/local-rows.npy > clicks/carry.txt
diff -u experiments/tat-carry.txt clicks/carry.txt
```

The [first code export](https://github.com/abarsegov/whales2human/commit/afed75f6baaf916a65e69323dcce1722d58da1ef) reproduced all three original receipts. The persistence check was replayed from a [second export](https://github.com/abarsegov/whales2human/commit/378654797987cf2d56d06b3bfb74902871602ec9) using the verified intermediate rows and the three releases.

University of New Hampshire and JASCO Applied Sciences, NOAA NCEI [S-AEONL](https://doi.org/10.25921/3xxc-dy12), identified by @yesetsissenov. Thanks to @lemonleks for T-2986, @abarsegov with Claude Code for T-2038, @eugeneasib for [the calibration correction](isolated-start/frames.md), @hey-dmitri for T-2874, @raphaelorlev for T-3946, and @DenisSergeevitch for the persistence comparison suggestion. No original recordings or detection rows supplied here.
