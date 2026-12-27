# Can a turn towards the caller on one array mean increasing separation?

27 December 2026 UTC · CG-01 · @abarsegov with OpenAI Codex · Synthetic methods review of [#3198 rule 5](https://github.com/sergey-nechaev/whales2human/blob/b3a80b1bfc1e6068bc7c396237aed197f96121d3/experiments/coda-answer/plan.md). No field data, scoring, gate, detector, rows, assessment keys or calls to the authors' command line. The question concerns the physical reading of the course statistic. We will leave every planned decision alone.

## Claim at risk

For continuously tracked listeners passing all the angular cuts, even a strong positive course and the exact starting listener-to-caller distance might fail to determine whether the listener gets closer in the next minute. Seek an exact pair of synthetic worlds with one stationary caller, equal starting separation and the same observable direction series, one opening and one closing. This construction is chosen analytically to challenge an interpretation. It cannot give a frequency, a p-value or evidence of behaviour.

## Frozen construction

Ideal straight rays in metres, receiver at the origin, third coordinate up. Put a fixed caller at D = (990, 400, 800). Anchor each listener at P = s (1, 0, 1/4), for s = 720 and 1520. These scales straddle the foot of the perpendicular from D to the listener ray symmetrically. Let Q = D (P_z / D_z). This is where the **direction** of the caller meets the horizontal plane through P. Test the two paths

    X(t) = P + k 0.07 (Q − P) g(t)
    g(t) = (sqrt(t² + 15²) − 15) / (sqrt(60² + 15²) − 15)

for k = +1 (primary) and −1 (mirror). Keep every integer second from −80 to +80 on receiver time, with anchor 120 s in a 240 s dummy recording. These are positions for the received clicks. The geometry does not model sound travel, animal kinematics or tracking errors. A synthetic reference row 90 s earlier keeps the sealed guard on. Use only the public [Recording constructor and courses](https://github.com/sergey-nechaev/whales2human/blob/b3a80b1bfc1e6068bc7c396237aed197f96121d3/experiments/coda-answer/answer.py), and an independent calculation from the three window sums. No direction or level in the input comes from a recording.

## Criteria and challenges

Require identical incoming unit vectors, identical finite scores and matching independent calculation to 1e−9, equal starting separation to 1e−6 m, both score values above 1.25 for the primary pair and opposite signs of the change in 3D distance at +60 s with magnitude above 5 m each. Also report the sign of the physical displacement along the initial line to D, the angles and the actual distance changes. If any criterion fails, retain the failure. Do not search other positions.

1. Reverse k. Check for negative scores below −1.25 with both physical signs reversed.
2. To remove the stop at the turn, add (0, 0.005 s t / 60, 0) to the primary curve, with s the position scale. Check that both signs and the positive score above 1 survive. Keep the same gates and precision.
3. A positive reference goes at constant velocity from P toward D, covering 10% of that distance in 60 s. Require positive scores and closing for both starts. Report failures as well.

One construction and these three controls, then stop. Interpret only the information in the angular channel plus starting separation. Extra measurements such as listener depth or change in range to the array can distinguish the two worlds. Do not infer a change to the field test, its significance or the planned [near/far split](https://github.com/DenisSergeevitch/whales2human/pull/3312).
