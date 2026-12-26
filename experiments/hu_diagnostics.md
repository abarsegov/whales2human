# HU diagnostics added during the run

26 December 2026. The original plan and all its decisions stand.

**Summary reader.** The first calibration completed 398 calls. Its count guard keyed on internal stage labels K and N where filenames were cal and null. It stopped before displaying cutoffs. A one-line correction to the expected row counts in the summary reader, SHA-256 `00b546b2b06a5c611b81567149fadf4db56b5fed538dfb038c0ec97571d36371` for the whole corrected script, used the same saved calls. The original lock and raw outputs are retained. No detector, generator, calibration rule, score or threshold changed.

**Post hoc HU-09, before generating this control.** Boundary AUC barely moved from weak to strong motifs. Try to disprove localization by retaining the arbitrary first-event labels and cutting the strongest motif coefficient to exactly zero. Reuse the same 60 paired seeds per family, template lengths, unrelated pauses, omissions, swaps, jitter and endpoint convention. The latent placement pattern survives but its shape is absent from all gaps. Reordering due to errors remains possible. Compare equal-group AUC against these placebo starts, showing paired differences for all 60, central 90% and sign counts. Do not reinterpret an AUC above 0.5 on its own as evidence for localization. No new positive gate. No changes to the method.

**Reproducibility.** Keep the coordinator's hidden draw schedule, answer vectors and individual scores private. A separate transparent repeat with a fixed public schedule may be used to make the same full procedure runnable without those materials. It will not be used to tune the model or revise the original decision. Use the integer 2026122609 for this repetition and report all cells. Do not reuse these families to assess a future version.
## Second technical check

On its first directional trial, before a result was returned, a guard required identical timestamps on observed channel A for the delayed and independent-source cases. The planned role errors mean that a displaced B event can be observed on A. The same draw schedule was retained. The corrected guard requires equal event counts in each channel and bounds the total number of changed observed timestamps by the number of replacements. No generator, rule, score or detector changes. The corrected private runner has SHA-256 `3c41e2103334e89a4474b5bb0423afd35e696c703080621bb69bcde4ce6be261`.

## Open repetition

[Run the public repetition](hu_repeat.py) under CPython 3.12 with NumPy 2.3.5. The openly generated trials use the same rules and fresh streams. They are a repeat on the same model families, not independent validation on animals. Use a new local output directory. The closed test and the public run are reported separately.

```sh
python -I experiments/hu_repeat.py run-2026122609 --workers 4
```
