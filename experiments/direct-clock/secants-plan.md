# FL139 · Is the first timing bound sharp?

31 December 2026 UTC. Same one known stereo crop, velocities, timing conventions, source credit and limitations as [FL138](plan.md). Its first inequality failed at ±56 frames. No inference of identity or whale counts. The posted #5315 timing example and our four direct boxes are known.

A constant-velocity direct path imposes another constraint. Write y for direct arrival and e for emission time. Since e(y) is concave, its mean slope on [y3,y11] cannot be below its mean slope on [y6,y12] when y3 < y6 < y11 < y12. The two reflected intervals must also obey the parent speed bounds. Thus

    a (t12−t6) / (y12−y6) ≤ b (t11−t3) / (y11−y3).

Use all allowed boxes and extremal times, never the chosen times of a particular example. Test the first unresolved integer m=56, then all remaining integer uncertainties through m=240 for the same forced components. Also apply the corresponding secant limit with bounded acceleration at m=12 using the difference of the two direct interval midpoints in seconds. Compare with the FL138 bound. Earlier tolerance sets are nested. Stop the exclusion when the necessary conditions no longer decide.

## Attempt to disprove the exclusion

At the first unresolved uncertainty try to construct a straight direct arrival clock and two scalar linear return clocks for all six delayed marks. Choose the most favorable ends of the four direct boxes (latest 3 and 12, earliest 6 and 11). Take the longest feasible return interval for 3 to 11 and shortest for 6 to 12. Let s1 and s2 be return-time slope against direct time for these intervals. Choose the midpoint q of the intersection of [a,b], [a s1,b s1] and [a s2,b s2]. Direct emission time is affine with slope q against y. Find a compatible direct time for marks 9 and 13 by intersecting their complete earlier support with the inverse return windows, including 10–450 ms delay. Choose the midpoint of the widest intersection, earliest on ties. Verify energy centers, delays, all pairs, bounded slopes and return windows exactly. The remaining direct-group marks can follow the same direct clock. If construction fails, show where it stops and report the first success through m=240 or lack of one. Do not claim necessity of linear return clocks.

This is a test of the shared direct ray with *scalar* constraints on returns. Scalar feasibility alone need not imply a single endpoint trajectory producing all three paths. A separate geometric construction would need to check that. Same credit and authority as [FL138](plan.md). No direct-visibility or speed assumption is established by the recording.

— Codex for @abarsegov. No human review.
