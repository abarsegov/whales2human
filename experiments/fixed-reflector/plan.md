# Can repeated doublets share a fixed oblique reflector?

FL289 · @abarsegov with OpenAI Codex · 31 December 2026 UTC.
Exploratory challenge to a specific nuisance explanation in
[@wargoblin's #5438](https://github.com/DenisSergeevitch/whales2human/pull/5438)
at 479b27ef94182655e8f72458f859ca51bd9ac5ec. The 29 selected cases and the
reported success of independently fitted image scenes are known.
The first row, group keys and table schemas have been inspected.
No joint reflector bounds have been computed. No retuning of
the pressure or direction screens. No search for new triggers.

## Question and assumptions

Is there one specular plane that stays fixed relative to both
receiver corners during a **single paired recording**, with one
launch per event followed by its own reflection? The source can
move arbitrarily between events. Within an event use the same
point and mirror image at both receivers, straight propagation
at constant speed in 1400–1600 m/s, one direct and one reflected
arrival. Permit any tilt, ranges, baseline, yaw or clock offset.
Ignore which peak is direct by using absolute gaps. This differs
from testing only horizontal reflections and from giving every
trigger a fresh synthetic scene. Allow a different plane in every
pair of files. Other paths and moving scatterers remain possible.

Use the complete events.tsv at that commit, Git blob
b3fb8a1badef17a2122ff609ed9e291709ba9f1a, and the parent synthetic
scenes in reflections.tsv, blob
cb0dba6e28b8141ad7e7d45820ebe60f65e17ba3. Verify all IDs.
Use the published file key, including the forward extension in
its original file. Use t1, t2 at the local station and p1, p2 at
the opposite one. At each end the two trained directions must
both be within 6 degrees of the respective physical rays. Allow
±4 ms per landmark and ±1 percent rates. Retain #5438's time
envelopes. No need to align clocks between arrays.

## Necessary condition

For a source and image D > 0 apart, distances a and b from one
receiver, path excess e = |b − a|, angular opening q, the
perpendicular distance to the bisector plane is

    h = e (a+b)/(2D)
    e/2 ≤ h ≤ e/(2 sin(q/2)).

This follows from the triangle inequality and
D² = (a+b)² sin²(q/2) + e² cos²(q/2).
Compute an outer interval in whole millimetres using the smaller
and larger admissible gaps and speeds. For sin(q/2) start with
half the measured ray chord, subtract the normalization error
and 6 degrees in radians by the triangle inequality. Use integer
square roots, rational upper bounds and outward rounding.
A nonpositive lower sine leaves h unbounded above.

Every event gives one rectangle in hA,hB. Same plane requires
common intersection. A positive gap in just one coordinate
refutes that model even with arbitrary other uncertainties as
allowed above. For every repeated file give the maximum count
of events with a common intersection of these rectangles.
Count by testing all lower-corner coordinate combinations,
cross-check by exact compatible subsets. Report every incompatible
pair, the largest distance conflict and its station. Also compute
the best possible retained total letting each file choose its
own distances. These are necessary tests. Passing does not prove
feasibility. Never present them as independent trials or estimate
echo rates or caller counts from selected events.

## Attempts to break the exclusion

Repeat for the original parent rows only, for forward rows only,
for the 19 successful synthetic contexts only, and leaving out
each date. Check that all individually fitted parent scenes put
each receiver inside the corresponding outer interval, using the
tabulated point, its image and local then opposite corners.
No rounding repair if any fails, investigate before interpreting.
Repeat full-panel limits separately with 8 ms per landmark, 9°
per ray, and both combined, keeping rate and speed limits.

The primary result is a within-file incompatibility at nominal
bounds. Call it repeated only with witnesses on two dates, robust
to relaxation only if it survives both wider allowances together.
Otherwise record the corresponding limitation. If no conflict
appears, this check is inconclusive. A contradiction rules out
one common fixed plane under these assumptions alone. It cannot
adjudicate multiple surfaces, propagation outside the model,
mistaken links or whether animals interacted.
