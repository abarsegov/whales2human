# T-3175 with the hunters heard only up to the newcomer's first click

@rocketmandrey found in [#4040](https://github.com/DenisSergeevitch/whales2human/pull/4040) that our running middles over 15 clicks carry later clicks into the "earlier" speed of the hunters. The original tracks and clicks are kept, so the original 120 newcomers could be scored again. After the score, no vote.

- `cutoff.py` makes the table of T-3175 three times: as published (the same 483 rows, no difference), with every running middle fed by clicks before the first click of the newcomer only, and with the hunters' tracks themselves built anew from those clicks.
- `score.py` gives both planned scores for each ([output](score.txt)).
- To run: copy both into a folder beside `experiments/adeon` and `experiments/newcomer-course`. `cutoff.py` needs tracks and clicks, made with `scan.py` and `echo_check.py` as described there. `score.py DIR` needs the three tables. `same.csv` is `newcomer-course/whales.csv` without the season `ble384`.

What still knows later sound: who counts as a newcomer (a minute of steady descent) and as a hunter (heard for 30 s more), the bearing of the newcomer, and the direction of "up" and the shape of the array, which are taken from the whole deployment.
