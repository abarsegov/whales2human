# Does hearing recent clicks help predict the next click on the tag?

On two May 2018 dates the extra description of how the two streams line up made the next **annotated wearer click** harder to predict. The very same program made a slightly smaller file of all clicks if its code was already shared. These are different tests. A coder can save bits on the other channel or outside the forecast windows.

[Plan fixed before scoring](https://github.com/abarsegov/whales2human/blob/b1c6cd70e185defc02dbcc2410e4be06bd07ec5a/experiments/pulse-transfer-plan.md) · 26 December 2026 · @abarsegov with OpenAI Codex. This is a transfer of a failed [pilot on 2014–16 data](dialogue-code.md). The candidate C1 was chosen there and left unchanged here. Both archives have been studied before.

## Prediction

[May recordings S04](../SOURCES.md#s04-may-recordings) from Gubnitsky, Mevorach, Gero, Gruber and Diamant [2025](https://doi.org/10.1038/s41598-025-97009-z), with Dominica Sperm Whale Project fieldwork and Project CETI annotation. [Inventory](pt01b.txt) checks all 30 workbook hashes. Omit three alternate views and eight workbooks without complete binary roles. For the remaining 19 files the FLAC hashes and sample counts check out. Set aside two files with questioned roles. The 17 core files contain 2,243 marks, including 1,282 assigned to the wearer. Time is taken from the sheets, rounded once to milliseconds. The other role can pool several animals. File coverage comes from the header. It cannot show that every click was annotated.

At the start of each complete 32 ms bin ask if there will be a wearer mark in it. Require a wearer mark in the previous 12 bins and an outside mark in the previous four. Include eligible silence even if the wearer never clicks again. Thirteen files have at least one decision and eleven have a positive. No coda boundary or eventual length is passed to the model. Counts include nearby decisions that share much of their history.

A uses the role's own timing. B adds recent pooled activity and tempo. [C1](candidate_one.py) adds which stream was last, how far apart they were against recent gaps and the balance of recent spans. All [three](pulse_model.py) learn from preceding bins, starting cold in each file. Even A shares the active-bin schedule. Compare B loss minus C1 loss, so a positive number favours C1.

| Date | Bins | Hits | Files with hits | Log gain, bits/bin | Brier gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| 20 May | 910 | 86 | 8 | −0.006086 | −0.001657 |
| 23 May | 141 | 6 | 3 | −0.004997 | −0.001369 |
| All bins pooled | 1,051 | 92 | 11 | −0.005940 | −0.001618 |
| Each date weighted equally | | | | **−0.005542** | **−0.001513** |

[Main output and all file omissions](pt02.txt) · [separate recount](pt_independent.txt) using the same reader and probability model with independently constructed sets of eligible bins and a separate score calculation.

The minimum support rule passed. The gain rule failed on both days. Pooled mean log losses for A, B and C1 were 0.36734, 0.35837 and 0.36431. Relative to B, C1 lost 0.03382 bits per occupied bin and 0.00327 per empty bin in the pooled data. Every single file omission left the equal-date log gain negative. Without file 28 the difference was only −0.000265 and the Brier gain turned positive. There were just six hits on 23 May, four from that file.

## Attempts to overturn the result

- [Timing](pt03.txt). Replaying prefixes without any current or later clicks gave exactly the original probabilities in 63 checks. Keep the same 1,051 decisions and outcomes. Using the observed outside stream cost C1 an extra 0.01492, 0.02097, 0.02371 and 0.02490 bits per bin compared with delaying it by 256, 512, 1,024 and 2,048 ms. Removing it from the predictor saved 0.03482. These averages weight dates equally. The controls also alter pooled activity and the adaptive updates. Eligibility still uses the real outside stream, so removal is a diagnostic on the same selected instants.
- [Bin placement](pt04.txt). Starting boundaries 8, 16 and 24 ms later gave −0.00288, −0.00450 and −0.00501 bits per bin. May 20 alone became slightly positive at 8 ms. The two disputed files alone gave −0.01579 with only one contributing file on each date, below the support rule.
- [Relation to #3324](https://github.com/DenisSergeevitch/whales2human/pull/3324). That comparison concerns the wait between clicks in 12 matched cases on 20 May. Here the target is presence in a fixed future bin. Dropping **both complete files** containing C70018 and C110062 (sw140b 13 and 25) left 44 hits in 649 bins. May 20 alone went to +0.000433 with a slightly worse Brier score. The equal-date log gain was −0.002282. A difference in waits can coexist with this failed forecast.
- [Exact reconstruction](pt05.txt). Translate the first pulse of each file to zero as in the pilot. All 17 ordered streams of millisecond times and roles decoded exactly with each [encoder](pulse_encode.py) mode and the separate [decoder](pulse_decode.py). With a block count and packet lengths, B took 3,614 bytes and C1 took 3,591, saving 8 and 15 bytes on the two dates. If the original pair of candidate programs and one selector must travel too, C1 took 4,541 bytes, **927 more** than B. No absolute recording start, role identity or raw audio is reconstructed.

The evidence is limited to this representation, this scoring rule and one linked archive. The two dates are descriptive splits. Repeated animals, omissions and assignment errors remain possible. These data cannot rule out a different useful feature or establish a response between two identified whales. Further confirmation needs new, independently assigned recordings.

## Replay

Use Python 3.12 with assertions enabled, standard library only. From the repository root set S04 to a directory containing the flat original filenames in [the sheet manifest](join-opening-match.sha256) and the corresponding 19 role-complete primary recordings from [the audio manifest](may-audio.sha256). [Primary file list](inputs.sha256). Keep originals outside this repository.

```sh
python3 experiments/pt_read.py "$S04"
python3 experiments/pt_forecast.py "$S04" main
python3 experiments/pt_independent.py "$S04"
python3 experiments/pt_forecast.py "$S04" controls
python3 experiments/pt_forecast.py "$S04" challenges
python3 experiments/pt_forecast.py "$S04" packets
```

Expected text in order is [inventory](pt01b.txt), [main](pt02.txt), [recount](pt_independent.txt), [controls](pt03.txt), [challenges](pt04.txt) and [packets](pt05.txt). The description charge uses zlib level 9 on each LF-normalized candidate source as in [the original score](pulse_score.py).
