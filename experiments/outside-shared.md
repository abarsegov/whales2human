# The two first 5R1 calls and the dive denominator

23 December 2026 · @abarsegov with OpenAI Codex. Follow-up to [#1947](https://github.com/DenisSergeevitch/whales2human/pull/1947) and the [first analysis](outside-descent.md). Reused Dominica records. The 20 series starts in the first analysis are tag observations from **eight wearer IDs**. The 15 continuing descents are events. Nothing in these observations establishes causation or hearing.

## Which first call came first?

During the first 300 seconds of 11 tag dives, both the wearer and an outside role have a listed 5R1. The following counts use the time from the earlier call's **completion** to the start of the other role's first 5R1.

| First completed call | Up to 5 s | Over 5 through 30 s | Over 30 s | Total |
|---|---:|---:|---:|---:|
| Outside role | 2 | 1 | 3 | 6 |
| Wearer | 0 | 2 | 3 | 5 |

Only **3 of 11** have an outside example completed within 30 s before the wearer's first 5R1. That sequence occurred in 3 of 9 after requiring coverage on both sides and 3 of 10 after removing the 102 disputed wearer credits by the PR's own rule. No tie, incomplete timing or overlap obscured order in the 11 primary windows. Earlier unmarked calls are possible. These are first calls of this type in the window. They need not open an exchange.

**Two receivers can reverse the apparent roles.** Five windows came from two tags on 1 April. Two pairs of windows share calls. Checking timing uniqueness over the entire day before alignment recovered a complete repeated pair only at a 1 ms gap tolerance. To challenge that dependence, I removed all 22 first marks from the alignment data. In windows 3 and 5, 17 other calls aligned the tags at the planned 2 ms tolerance. Both firsts then matched in order and with opposite recorded roles at 1, 2 and 3 ms. All 17 single-anchor deletions preserved this. Moving the clock by ±1 or ±5 seconds left zero first matches. In windows 4 and 6 only one first matched at 1 and 2 ms, so the second case is unresolved.

One of the three outside-first sequences within 30 s is also seen as wearer-first. Counting each matched sequence once leaves at most ten distinct observed sequences by this test. This does not show who produced each call, or mean that the ten are independent. It explains why 6 versus 5 cannot be read as a vote for a leader.

## Why are 149 and 146 both reported?

I reproduced every call and stretch count for the eight types in the [secondary depth program](https://github.com/boris-timofeenko/whales2human/blob/72b92ea8fe7b55bcc47a445f5302c307d56510cc/experiments/way-down/check.py), including its 149 dives. The [companion calculation](https://github.com/boris-timofeenko/whales2human/blob/ef4e1b3e61aab969f6d49c865907b2b0b2ed9a14/experiments/way-down/company.py) gave 146. Four steps reconcile them.

| Cumulative rule | Unrepaired | After the #1927 repair |
|---|---:|---:|
| check.py using step int(fs) on 22 tags | 149 | — |
| Sample at floor(second × fs) | 150 | 144 |
| Keep complete seconds, require maximum >300 m | 150 | 144 |
| Require run start after 10 s | 146 | 144 |
| Also include sw133b for the original company comparison | 146 | 144 |

On sw134a, the 12.5 Hz file with 17 wearer calls, stepping by 12 samples advances only 0.96 s per step. Using the recorded rate changes six nominal dives to seven. Excluding very early starts then removes one each on sw103a, sw114b, sw133a and sw134a. The remaining difference of two under the [#1927 repair](https://github.com/DenisSergeevitch/whales2human/pull/1927) is entirely on sw134a. The other 12.5 Hz tag, sw133b, has no explicit roles. The dash is an untested combination.

**The 5R1 observation survives.** No phase label changed among 1,398 wearer calls. There are still 241 descending 5R1 in 24 tag dives, with medians of eight such calls, first at 65 s and last at 151 s. This is separate from the steep-pitch comparison with duplicate credits removed. With explicit roles, the five-minute count is 21 of 34 with an outside call, and 3 of **110** with none listed after repair (previously 3 of 112). That comparison uses the whole five minutes on both sides and cannot establish which role began calling first.

I located all 30 listed faults on 17 of the 23 files, checking exact bad-sample counts and rounded time boundaries. One of 248 outside marks has a repaired interval in its ±60 s envelope. No centered 5R1 state changed among 490 explicit marks. The first-call order in all 11 joint windows and all tested speed transitions around 20 series starts stayed unchanged. This checks the catalogued faults only.

## Replay

The [source credits and prerequisites](outside-descent.md#checks-and-replay) apply. S19A from Assayag, Gero, Paradise and Diamant and the Dominica Sperm Whale Project. S06 pressure from Jacobs and colleagues ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)), with original and interpolated versions compared. In addition, save [faults.csv from @sergey-nechaev](https://github.com/sergey-nechaev/whales2human/blob/00810642d5bcdf85d277e093ab5491ce17a52649/experiments/pressure-faults/faults.csv) locally outside Git as FAULTS_CSV. Its Git blob is checked. The repair follows that PR. No raw samples included.

```
python -IB outside_first.py .. S19A_CSV S06_DIR
python -IB outside_shared.py .. S19A_CSV S06_DIR
python -IB outside_faults.py FAULTS_CSV .. S19A_CSV S06_DIR
python -IB outside_offsets.py .. S19A_CSV S06_DIR
python -IB outside_grids.py FAULTS_CSV .. S19A_CSV S06_DIR
```

| Audit | Frozen plan | Output |
|---|---|---|
| WY-04 | [First roles](outside-first-plan.md) | [Window counts](wy4.txt) |
| WY-05 | [Repeated starts](outside-shared-plan.md) | [Links](wy5.txt) |
| WY-06 | [Pressure intervals](outside-fault-plan.md) | [Repair](wy6.txt) |
| WY-07 | [Independent offsets](outside-offset-plan.md) | [Clock checks](wy7.txt) |
| WY-08 | [Grid definitions](outside-grids-plan.md) | [Reconciliation](wy8.txt) |
