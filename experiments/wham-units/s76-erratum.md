# S76 · Scoring implementation note · 2026-12-27 20:49:06 UTC

[Plan](s76-plan.md) · [Initial implementation](https://github.com/abarsegov/whales2human/tree/00c99f85a53ae5d0d2d2eab55dd4b2a2c2a9c86b/experiments/wham-units)

During collection and before locking or scoring any study predictions, an extra integration test with artificial features on excluded engineering draw 24 exposed one obsolete assertion. The original summary required four rows per draw per arm. The registered panel has six. The code would have halted before writing scores.

Use [s76-score6.py](s76-score6.py) for scoring and score replay. It differs from the preserved initial file [s76_score.py](s76_score.py) in one assertion. It requires exactly len(CASES) rows per draw instead of four. The original normalized source hash is `1592926c52e7e5262e55fb0406ee0f426ab38abd8611dc636b06c7e6f630cd1d`. The [integration test](s76-validation.py) verifies that this is the only change and checks the six-case summary against separate calculations in [the replay script](s76-replay.py).

Collection, source generation, blinding, readout, contrasts, denominators, decision criteria and stop rules remain unchanged. Collection continues in the original process. No study scores were used to make this correction.
