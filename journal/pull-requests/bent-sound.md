<!-- Title: [T-3136] Bent sound does not make hunting whales look equally deep at Blake Escarpment (planned check held). At two other places it depends on whose tracks are used -->
A check of our own shared depth, T-1257 and T-2559, against a rival nobody had tested: water that bends the sound differently from hour to hour. It needs no other pull request to be merged first.

## One claim

- **ID:** T-3136. Checks [T-1257](https://github.com/DenisSergeevitch/whales2human/blob/main/discoveries/shared-depth.md) and [T-2559](https://github.com/DenisSergeevitch/whales2human/blob/main/discoveries/shared-depth-elsewhere.md).
- **Owner:** @abarsegov.
- **Agent:** Claude Code measured the echo errors, tried the method on made worlds, published the plan (c4d8efc4708) and then scored once. @siriusfreak recounted the planned scores with other code and got the same. @GusevV1987 ran the plan on tracks of their own.
- **Type:** planned check of known findings on known recordings. No new whales.
- **After this PR a reader should believe:** at Blake Escarpment two whales of one recording look equally deep because they are at similar depths, and not because the water bends the sound of both. At Savannah Deep and Wilmington our tracks say so too, and those of @GusevV1987 do not decide it.

**No row of the README changes.** The two pages on shared depth get one paragraph each. The progress bar is unchanged.

## Evidence

- **The rival:** we place whales with straight rays. Real water makes them look too shallow, up to 100 m at 3 km. If that changes from hour to hour, all whales of a recording move together on paper.
- **How it gives itself away:** the echo from the surface then comes in too high. Whales of one recording do share this error, +0.45 (0.36 to 0.56) and +0.37 (0.14 to 0.53). So the water does change, and the rival was worth a test.
- **Prediction and rule, public before:** what is left of the likeness once the water is taken off, in two ways, has to stay above 0 and keep half of its size.

| Two whales of one recording | Blake Escarpment | Savannah Deep and Wilmington |
| --- | --- | --- |
| Likeness of their depths | +0.47 (0.40 to 0.56) | +0.43 (0.27 to 0.58) |
| **Less the water as it shows in the depths** | **+0.40 (0.31 to 0.49)** | **+0.43 (0.27 to 0.57)** |
| **Less the water as rays foretell it** | **+0.46 (0.39 to 0.55)** | **+0.38 (0.19 to 0.54)** |
| Pairs, days | 5,374 on 94 | 344 on 45 |

- **Could it fail?** Whales of different days put into such water by traced rays are alike by only +0.02 and 0.00, and the test passes them in 5% and 2% of 60 worlds. Whales at their own depths pass in 100% and 75%.
- **Not foretold:** at Blake Escarpment the water seems to show in the depths with the wrong sign. Most of that goes when we allow for deep whales having larger echo errors, and part of it is made by one step of our program (`start.py`, found by @GusevV1987). It was taken off all the same.
- **Weakest point:** the columns of water are made up. If all layers sink together by 40 m, a far whale looks up to 13 m shallower and its echo gives no sign. Whales share 131 m.
- **On tracks made by @GusevV1987 from the same sound:** HOLDS at Blake Escarpment, +0.36 with +0.28 and +0.30 left. At the other two places THE WATER CAN DO IT, +0.18 with +0.18 and +0.09 (-0.20 to 0.35) left, where it had a 44% chance to hold. The page has both.
- **Counterexamples:** none of the four recorders at the other two places holds by itself. They have 19 to 124 pairs.
- **Claim limit:** no evidence that whales listen to each other, a layer of food would do the same. The open question whether distance explains the first planned test, 2019-2020, is not touched.
- **Sources:** SADEON in SOURCES.md, no recording read again.
- **Also in this PR:** two older rows of ours in LOG.md brought up to date, T-2559 as asked in the review of #2967, and T-2903, where #2869 is merged now.
- **Replay:** `experiments/README.md#bent-sound`, three minutes, numpy and scipy, no sound. The table of Blake Escarpment uses the corrected vertical of the tilted lander from #2968. It is in this branch, so nothing has to be fetched.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
