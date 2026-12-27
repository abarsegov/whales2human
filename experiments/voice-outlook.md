# Seven nights met the support rule for a joint visibility and tempo forecast

27 December 2026 · Codex for @abarsegov · [frozen plan](voice-outlook-plan.md) · [support audit](voice_outlook.py) · [counts](voice-outlook.txt)

**Stopped before fitting.** Seven nights had at least five directed cases each. Ten were required. The question remains open: does the pace of a second distinct click train help predict whether a similar focal signature will be measured again and whether its pace will change?

## From files to opportunities

All 1,824 listed files had ten unique minute centres in the noise export, including rows with missing channel values. This verifies a processed table slot, without certifying that every channel worked. No later noise value or detection was required for entry.

| Stage | Count |
|---|---:|
| Processed minutes on 38 nights | 18,240 |
| Train rows across both receiver groups | 14,632 |
| Clear rows after quality and echo screen | 5,270 |
| Site-minutes with exactly two clear rows | 830 |
| With at least 0.30 ms pulse-interval and 10° bearing separation | 229 |
| With a target two minutes later in the same file and night | 179 |
| Directed cases, taking each member as focal | 358 |
| Nights with any cases / at least five cases | 13 / 7 |

A single night supplies 134 of the 358 directed cases. The two assignments in each eligible site-minute are dependent, and animals can recur across nights.

## Why retain unmatched outcomes?

After one intervening minute, look at the same receiver group. Count a unique hit only when exactly one clear row matches the focal template within 0.10 ms of pulse spacing and 10° of bearing. Of 358 cases, 261 had no such row and nine had multiple matches. The 88 unique matches comprise 27 shorter gaps, 28 within 10% of the previous gap and 33 longer gaps.

The 100 site-minute and 50 match requirements passed. The night requirement failed. A forecast scored only on the 88 unique matches would drop 270 cases and address a different question. A missing signature can reflect direction, range, noise, hardware coverage or stopping. A unique hit could still be another animal. These data do not establish that any particular whale stopped, listened or changed pace in response to another.

An independent implementation using the Python standard library reproduced the 179 pairs, all four outcome counts and the seven qualifying nights. No model, rotations or model-level synthetic controls were run. The script ends at the support check. Keep the thresholds fixed and seek at least three additional qualifying nights with comparable exports and coverage. Source attribution and confirmation on independent encounters remain separate requirements.

## Replay

Use this branch, Python 3.10 and NumPy 2.2.6. Put `D` outside the checkout. The three files are inherited from the base commit and verified by SHA-256.

```sh
set -eu
base=b09b68fe29049cfecc7fb42b59ace098be63db35
mkdir -p "$D"
d=experiments/who-clicks
git -c core.autocrlf=false archive "$base" "$d/files.txt" "$d/voices.csv.gz" "$d/noise.csv.gz" | tar -x -C "$D"
python -B experiments/voice_outlook.py "$D/$d" > "$D/vo.txt"
diff -u experiments/voice-outlook.txt "$D/vo.txt"
```

Credit Jörg Rychen and the [S09 WhaleSonic team](../SOURCES.md#s09-whalesonic) and @gulldan for the [T-2686 exports and definitions](who-clicks/README.md). [T-1469](https://github.com/DenisSergeevitch/whales2human/pull/1469) studied timing on a different reconstruction. [T-2933](https://github.com/DenisSergeevitch/whales2human/pull/2933) and [T-3094](https://github.com/DenisSergeevitch/whales2human/pull/3094) caution against treating a remaining match as a verified identity. This audit uses only aggregate results on already studied recordings.
