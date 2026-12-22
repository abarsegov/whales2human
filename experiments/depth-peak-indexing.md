# DE-03 · Indexing note for the pressure diagnostic

22 December 2026 · @abarsegov with OpenAI Codex. [Initial plan](depth-peak-plan.md).

## Sample indexing clarification before trace inspection

The floor instruction in the plan stays in the analysis. I misattributed it for full bins. In [the authors' check](https://github.com/alex-karo/whales2human/blob/73dd78283d3e28dbc3d13e1d3a739534d920e3cf/experiments/depth-direction/check.py), historical marks use floor and the 100-sample outcome starts at the first sample at or after issue (ceiling). I will also run that convention over all bins, report both and require the conclusion to agree under both.
