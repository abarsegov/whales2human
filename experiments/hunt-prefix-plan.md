# HP-02 | Can past clicking pace on A predict the next five minutes on B?

23 December 2026 · @abarsegov with OpenAI Codex. [#2003](https://github.com/DenisSergeevitch/whales2human/pull/2003) and HP-01 give r = 0.375 for overlapping whole hunts. [#775](https://github.com/DenisSergeevitch/whales2human/pull/775) tested much shorter forecasts. Here ask if A's earlier regular gaps help beyond B's recent pace and both depth histories. These are four previously examined dates and six pairs. They were selected using overlap in #2003. This is exploratory and conditional on observation.

## Time and eligibility

Use both directions, all pairs on pm10_222, pm10_228, sw03_253 and sw14_114 with the original HP-01 offsets. On each date use a 300 s grid starting from tag a's zero. Do not select whole hunts. Keep the first listed depth for duplicate times with nonmissing depth. For each gap between successive retained marks, use the later timestamp. Require 0.3 < gap < 2 s, depth >150 m and ≥300 s since the first mark of its run (new run after gap >300 s). In each left-closed minute with ≥15 such gaps, take the log of their median and the log of median endpoint depth. In a five-minute block require ≥3 qualifying minutes. Average each log equally across qualifying minutes and count those minutes.

At decision t use B in the last five minutes and the preceding five. Use the analogous A blocks ending at t−60 s to accommodate printed minute precision. Predict B's log pace over [t,t+300), conditional on a qualifying block there. Count decisions before follow-up selection and report retention. A future block on A is never required. The target concerns pace during continued observed clicking. It cannot distinguish silence from missing records. Use no future centering, full-run length or depth coefficients from HP-01.

## Fixed forecast

Predict change from B's most recent block with these models. Use recent level and recent minus previous change for each named quantity.

* Zero change (persistence).
* B log pace, B log depth and qualifying minute count.
* Same plus A log depth and qualifying minute count.
* Same plus A log pace.

Fit ridge on the other three dates, equal weight to each training date then equal within date. Standardize inputs with weighted training moments (zero spread gets scale 1). Weighted mean squared error plus 0.1 times squared coefficient norm, unpenalized intercept. Score squared error equally by date, also pooled. Report direction of A coefficients, per-date performance, and repeat the entire fit omitting each date. Verify predictions with a second numerical formulation.

Require ≥10 scored rows on each date and ≥80 overall. Otherwise insufficient support. A lead needs ≥2% reduction against each baseline, positive gain over the joint depth model on at least three dates and under each deletion. A surviving lead must face displaced A, duplicate detections and phase controls before interpretation. A failure remains a failure. No p-value, new encounter or assumption that A was heard.
