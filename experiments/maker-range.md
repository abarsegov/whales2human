# Depth and delay changes give a fragile constraint on arrival order

[Plan](https://github.com/abarsegov/whales2human/blob/9a5c68bcfd0d6be261f3004c7209c0af4ce6d848/experiments/maker-range-plan.md) · [Output](maker-range-output.txt) · [Forward split](maker-clock.md). On #1338's 50 shared stretches I checked candidate clocks before using any rhythm-cue names to score agreement. Eligibility still sets the reference time. These are conditional consistency checks on the same recordings.

Only four pairs had separate matched clicks within 60 s. Under the 10 m/s + 100 m envelope, one pair changed delay too rapidly to keep the same sign at any permitted drift while satisfying the range constraint. Both inferred signs agreed with the cue. **Two stretches in one block fall short of the planned ten stretches across five blocks.** At 20 m/s + 200 m no pair forced a switch.

| Screen for all 50 stretches | Feasible clocks | Agreement on 45 named | Same sign across clocks | Perfect |
| --- | ---: | ---: | ---: | ---: |
| Depth, 50 m allowance | 38 | 18–45 | 12 | 13 |
| Change, 10 m/s + 100 m | 327 | 28–45 | 17 | 23 |
| Both | 27 | 41–45 | 39 | 13 |
| Both, 100 m depth and 20 m/s + 200 m change | 84 | 18–45 | 12 | 16 |

All fixed signs in the table agree with the cue. The tighter joint screen retained 27 clocks, of which only 13 overlap the 27 perfect full-data fits in #1338. The two sets differ. The looser change limit alone accepts every grid point. At the paired clicks, zero of the 27 tight and one of the 84 loose joint clocks differ in sign from any corresponding stretch median. I reproduced the original depth summary on the 45 named stretches.

The tolerances are scenarios. The geometry assumes one of the two wearers is producing each direct signal. An additional source, mismatches, movement or a reflected path can invalidate that assumption. This gives too little independent evidence to assign callers on the close pairs.

## Replay

As in [the split audit](maker-clock.md), use the pinned upstream scorer and S429C file locally.

```sh
python -I -B maker_range.py /path/to/click_maker.py /path/to/clall.txt
```
