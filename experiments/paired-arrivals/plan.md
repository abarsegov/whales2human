# Can the short replay actually recover both arrivals?

FL270 · 31 December 2026 UTC · @abarsegov with Codex.
Offline engineering test suggested in @TeaOwl's
[#5426](https://github.com/DenisSergeevitch/whales2human/pull/5426)
after [#4624](../across-the-gap/README.md). Parent Blake results and
the asymmetric fit window in [lander.py](../adeon/lander.py) known.
No claims of two whales, assigned listeners, or a behavioral effect.
The immediate question is whether an apparent interruption in a
click train can arise or disappear inside that detector when the
second arrival is present by construction.

## Fixed inputs

[34 archived files](files.txt) on 34 recorder-days. First by filename
per recorder and UTC date among 52 locally available verified 16 kHz
sample files in the three deployments WIL2018-504, SAV2018-509 and
SAV2019-679. The source table contains another 31 sample files for
these deployments outside this local set. Confirm SHA-256 from
[sound.csv](../depth-elsewhere/from-sound/sound.csv). Use the first
six seconds of real four-channel audio as background. These archives
are already used in the project. Distinct from the Blake panel,
unreserved here, no outcome selection, no training or optimization.
Dates can coincide across deployments. No behavior labels.

Use the same detector, local geometry, 6° cone and direction filters
as #4624. For each local unit vector u invert that recorder's
calibration to find its apparent vector v. At vertex i center the
packet at t − (vertex_i · v) / 1500 s. Cross-check delays by a
second construction from measured orthogonal arms. Inject a 3400 Hz
cosine under a Gaussian with 0.12 ms standard deviation at common
center t. Work in floating point with no playback. A amplitude
32 times the median absolute bandpassed background sample over
all channels and times. B has 0.5, 1 or 2 times this amplitude.
Use directions in the local xy plane, A at 0, 90, 180 or 270° and
B rotated by +30° or +90°. Use one slot for each combination in
that nested order, amplitude innermost, t = 0.7 + 0.2 i s, i = 0…23.
Shift B alone through −12, −6, −4, −3, −1, +1, +3, +4, +6, +12 ms.
Use identical background samples for each perturbation and control.
Review possible background interference and eligibility by condition.

## Scoring and stop

Run both alone, together and neither. Require that with **each**
of the ordinary (8 ms minimum spacing) and short (2 ms) replays,
A alone and B alone return their respective marks within ±1 ms
of truth and 6° of direction. Exclude a slot if the background
alone gives either such match on either replay. Keep a census
before exclusion as a check. A joint hit requires two distinct
outputs satisfying both tolerances simultaneously, in correct
temporal order. Also tabulate each return separately. Check unique
assignment by two methods. Compare a half-second noise-grid shift
at ordinary spacing. All mixtures and controls use the same filter
history up to each insertion apart from effects of earlier slots.
No fitting. Test recovery, not the mechanism of an individual miss
in the parent data.

Primary comparison is at ±3 ms, still inside the ±4 ms search of
#5426. Average percentages over eligible slots within recorder-day,
then days within deployment, then deployments equally. Require at
least four recorder-days per deployment with ≥12 of 24 eligible
slots per sign. For reliable separation demand ≥80% joint recovery
on short and ≥50 percentage point gain vs both ordinary and shifted
per sign on every deployment and after dropping any one UTC date
from the combined score. Require ≥90% joint ordinary recovery at
each ±12 ms control on each deployment and ≤10% joint short at each
±1 ms. Stop on inadequate support. Report these falsifiers even
if an earlier check fails. Report other spacings, relative levels,
order and angular splits as diagnostics. In particular ask whether
the later signal survives while the first loses a correct bearing.
Allow failure and keep zero-yield slots. No post hoc substitution
of delay, level, direction, detector or success criterion.

Dependence across replays and recorder-days rules out interpreting
these as thousands of trials on animals. Known inputs are ideal
direct paths with a prescribed wave shape and calibration. The test
cannot estimate the frequency of such mixtures in the field.
