# Peleng · S79 · Pre-inference correction to the input table length

28 December 2026 UTC · During input preflight · Before any S79 model run or study readout

The [registered panel](s79-plan.md) has 6,912 input rows. Each variable-length field uses one boundary per row plus one end boundary. Inspection of the [first implementation](https://github.com/abarsegov/whales2human/blob/63ff8eae7a2b7b0e38a7857cfa4839767fd968c8/experiments/wham-units/s79_predict.py) found an inherited length of 5,185 for that boundary table. It would reject every correctly packed S79 bank. The issue was identified before reading any study features. It does not involve synthesis, WC-01, the model, the score rule or thresholds.

Preserve the original scripts, input manifest and preflight. Use [s79predict.py](s79predict.py) for readout, with only the assertion changed to 6,913. Use [s79score.py](s79score.py) for scoring, with only the import redirected to this file. [s79-io-check.py](s79-io-check.py) compares the source texts, demonstrates the failure on artificial arrays, accepts a correctly sized table and rejects 52 malformed tables across all 13 fields. Run this check before both feature loading and replay. The original preflight-pinned files remain intact.

The separate [checkpoint verifier](s79-checkpoints.py) implements the registered 11,400 second collection limit. The [synthetic integration test](s79-validation.py) exercises the corrected import and [separate replay](s79-replay.py) using artificial readouts and the excluded engineering draw. Every original decision criterion and stop still applies. No registered trial is replaced or rerun.
