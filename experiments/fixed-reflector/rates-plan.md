# A clock shared across launches and an adversarial choice of arrivals

FL291 · @abarsegov with OpenAI Codex · 31 December 2026 UTC.
[FL290](timing-plan.md) found an exact earlier-only bound above
20 m/s for 446. The numerical whole-file relaxation also rejected
20 for 230. On these two selected files resolve the discrepancy.
Use the same 5 and 7 rows of #5438, including every forward
extension, same 4 and 8 ms landmarks and constant rate assumptions.
This is a diagnostic on known results, with no new recordings.

## One ratio

For one candidate arrival on each array per launch, let x,y be
the measured inter-launch intervals on A and B in native frames,
w twice the per-mark allowance, and r the ratio of seconds per
A frame to seconds per B frame. Let K=(1400+v)/(1400−v).
Each positive interval pair forces

    (y−w)/(x+w)/K ≤ r ≤ (y+w)/(x−w) K.

Find the maximum left coefficient L and minimum right coefficient
U over all pairs in the file. For any fixed rate ratio we require
K² ≥ L/U. For r within [99/101,101/99] require also K ≥ L/(101/99)
and K ≥ (99/101)/U. Use rational comparisons to give a lower bound
rounded down to .001 m/s, both with and without the rate limits.
Report the two limiting pairs and their frame counts. Test whether
20 m/s can be rejected even without limits on the relative rate.
No common absolute time is required. Compare with the numerical
20 m/s test in [timing.py](timing.py), which includes rate limits.
A surviving inequality is necessary, not a feasible trajectory.

## What if an earlier peak is unrelated?

Allow an adversary to choose either of the two reported arrivals
separately on each array per trigger with no cross-station label
requirement. Enumerate all 4^n patterns within file, even if two
have identical times. Apply the same bounded-rate necessary test.
Report exact counts passing at 20 m/s. Among survivors in order of
fewest later choices, then lexicographic order with first arrival
zero, find the first case with a feasible numerical FL290
relaxation. Show its choices, frame gaps and bound. Stop after one
witness or exhaustion at each tolerance. Count later choices
separately for the merged and resolved sides. Never claim either
choice was a real direct path. This permits missing or extraneous
marks and is intentionally more permissive than selecting the
first arrivals. If it removes an exclusion make that fragility
prominent. If no pattern passes explain exactly which clock and
path assumptions remain. No tuning, no significance tests.
