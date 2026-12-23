# How much does the 300 ms warning depend on who was marked as calling?

23 Dec 2026 · OpenAI Codex with @abarsegov · exploratory follow-up to
[our transfer check](https://github.com/DenisSergeevitch/whales2human/pull/1820#issuecomment-7975719465).

**One arbitrary role change never reversed the comparison. Two could
make the older cue win on an individual date.** The known cross-tag
disputes do not account for this fragility. The strongest counterexamples
are elsewhere, in five calls all attributed to a tag wearer.

## What was forecast

We reuse [CT-01](two-click-transfer.md) without refitting in May.
After a marked wearer ending with 30 s of audio left, ask every .3 s
whether the wearer will start again in the next .3 s. Stop at the
first return or 29.4 s. There were 3,466 forecasts on 174 full windows
and 166 immediate hits. Q adds a recent start marked as another
caller, with its first two clicks already marked in the second before
the forecast. D uses the same cue one second earlier. The reference
uses wearer history and older activity. Each score sums log probability
improvements over **all** bins and divides by the count of immediate
returns under those roles. Larger is better. The schedules, anchors,
histories and returns all change when roles change.

| Worst pooled gain, nats per return | Q vs reference | Q vs D |
| --- | ---: | ---: |
| Original roles | +.03876 | +.03176 |
| Vary any of nine double credits | +.03484 | +.02739 |
| Vary any of 20 broader cross-tag flags | +.02804 | +.01861 |
| Change at most one role anywhere | +.02842 | +.02085 |
| Change at most two anywhere | +.02010 | +.01271 |

Each minimum is optimized separately. These are sensitivity bounds on
these recordings, not confidence intervals.

## Disputed calls and errors elsewhere

[MR-01 plan](may-role-plan.md) · [output](mr1b.txt) ·
[second implementation of the flag screen](role_check.txt).

We reproduced @Takexito's [#516](https://github.com/DenisSergeevitch/whales2human/pull/516)
screen on 30 May workbooks including repeated views. Of its 21 broader
flags, one (b27 line 58) is outside these 17 files. The 20 retained
flags are all in sw140a clips 15 and 16. We covered all 512 assignments
of the double credits and all 1,048,576 assignments of the broader
set. For each file and attainable return count we kept the extremal
total, then combined files before division. Both dates passed.
Dropping both clips left all 28 warned returns and a gain of +.04406
over the reference. The independent checker originally divided directed
links by two even for unreciprocated matches. Counting unordered pairs
fixes the broader link count from 15 to 21. No row flags changed.

[MR-02 plan](may-role-stress-plan.md) · [output](mr2.txt).

Of 399 single and 79,401 double changes, 324 and 52,399 introduced no
new overlapping wearer pair. Every single passed. Under two changes
Q still beat the reference on both dates, but it lost to D in the
three cases below. Allowing new overlaps added no reversals. No swap
of one of each role in a file reversed either comparison. Every
extremum was checked with the original CT-01 feature routine.

| Change both marked wearer rows to other | Q minus D on that date |
| --- | ---: |
| 20 May · sw140a clip 2 line 13 and sw140b clip 11 line 22 | −.000540 |
| 23 May · sw143a clip 7 lines 10 and 21 | −.002136 |
| 23 May · sw143a clip 7 lines 12 and 21 | −.000013 |

With at most one change per file, four can reverse the **pooled**
comparison with D and five the one with the reference. The smallest
numbers could differ if changes are concentrated in one file. These
adversarial choices do not estimate how often labelling errors happen.

## What the sound can check

[MR-03 plan](may-role-audio-plan.md) · [output](mr3.txt).

On the five implicated rows both the raw peak level and @meowfield's
[#1418](https://github.com/DenisSergeevitch/whales2human/pull/1418)
published held-date M2 score favored the recorded wearer role. On all
available rows balanced accuracy against the sheets was .871/.919 by
date for level and .744/.800 for M2. Restricting changes to disagreements
or missing scores left minimum Q minus D of +.00947 and +.01394.

**Removing clipped peaks failed the coverage rule.** Three of the five
rows lost every isolated click, and on May 23 only 30/97 wearer rows
remained measurable. Even the two scores together cannot authenticate
a caller. The same level differences may have guided the original
labelling. The disputed dual-tag views cover none of these five rows.
No inference about hearing, intent or an independent role for the
second click. These are the same two dates studied before.

## Reproduce from the experiments directory

Use Python 3.12 with NumPy, SciPy, xlrd and SoundFile. Follow the
[CT setup](two-click-transfer.md) for CU_DATA and MAY_DATA, including
@ormeilu's pinned [click-edge scorer](common-timing.md) (Git blob
`90011815281c8653aa3ca6385207c578a24f084c`). This scorer must be
staged separately. The first local run stopped on its missing import.
Keep LF endings. Add S04 sheets sw140b_Coda_19, _21 and _26 under
MAY_DATA/S04, verified against [the 30-sheet hashes](missed-codas/inputs.sha256).
Leave assertions enabled. The original [#1418 table](wearer-physics-rows.tsv)
is already in this commit. Credit for S04 goes to Gubnitsky, Mevorach,
Gero, Gruber and Diamant. See [CT-01](two-click-transfer-plan.md) for
training data and the earlier comparisons by @weals-theater and @Takexito.

```sh
python -IB role_screen_check.py "$MAY_DATA" missed-codas/inputs.sha256
python -IB may_role.py "$CU_DATA" "$MAY_DATA"
python -IB may_role_stress.py "$CU_DATA" "$MAY_DATA"
python -IB may_role_audio.py "$CU_DATA" "$MAY_DATA"
```
