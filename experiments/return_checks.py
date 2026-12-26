"""Independent issuance, target and coverage checks for the frozen RG panel."""
from types import SimpleNamespace

STEP = 250_000
HORIZON = 8_250_000


def _target(seq, k, role):
    t = seq[k].t
    return next((v for v in seq[k + 1:] if t + STEP < v.t <= t + HORIZON and v.who == role), None)


def _witness(seq, k):
    return any(v.t > seq[k].t + HORIZON for v in seq)


def _boundary_toy(api):
    def call(t, who, i):
        return SimpleNamespace(t=t, who=who, i=i, rec="toy", g=())

    base = [call(t, who, i) for i, (t, who) in enumerate(
        [(0, 0), (2_000_000, 1), (4_000_000, 0), (6_000_000, 1), (8_000_000, 0)])]
    t = base[-1].t
    issue = api["issue"]
    assert not isinstance(issue(base, 4), str), "toy setup must issue"
    assert issue(base + [call(t + STEP, 1, 5)], 4) == "restart", "decision boundary"
    for offset, expected_bin, expected_witness in [(STEP + 1, 0, False), (HORIZON, 31, False), (HORIZON + 1, None, True)]:
        seq = base + [call(t + offset, 1, 5)]
        assert not isinstance(issue(seq, 4), str), "toy issue after decision"
        u = _target(seq, 4, 1)
        observed_bin = None if u is None else (u.t - t - STEP - 1) // STEP
        assert observed_bin == expected_bin, "toy target boundary"
        assert _witness(seq, 4) == expected_witness, "toy witness boundary"
    return 4


def verify_panel(api, clips, rows, witnesses):
    """Raise on mismatch; return aggregate counts without source records.

    Rows must be the complete, unspaced output of grid.build(clips), in order.
    """
    if len(rows) != len(witnesses):
        raise ValueError("row and witness counts differ")
    toy_checks = _boundary_toy(api)
    n = opportunities = returning = extended = 0
    for clip in clips:
        seq = sorted(clip, key=lambda v: (v.t, v.i))
        for k, v in enumerate(seq):
            opportunities += 1
            full = api["issue"](seq, k)
            prefix = [u for u in seq if u.t <= v.t + STEP]
            # Sorting preserves the original position even for tied onsets.
            cut = api["issue"](prefix, k)
            if full != cut:
                raise ValueError("issuance differs on decision prefix")
            if isinstance(full, str):
                continue
            if n >= len(rows):
                raise ValueError("missing issued row")
            row = rows[n]
            if row.c != full:
                raise ValueError("issued cue or row ordering differs")
            target = _target(seq, k, full.roles[1])
            line = None if target is None else target.i
            wait = None if target is None else target.t - v.t
            if row.line != line or row.wait != wait:
                raise ValueError("first return line or onset differs")
            if target is not None:
                expected_bin = (wait - STEP - 1) // STEP
                if not 0 <= expected_bin < 32 or row.bin != expected_bin:
                    raise ValueError("return bin differs")
                returning += 1
            witness = _witness(seq, k)
            if bool(witnesses[n]) != witness:
                raise ValueError("witness differs")
            extended += int(witness)
            n += 1
    if n != len(rows):
        raise ValueError("extra issued rows")
    return {"opportunities": opportunities, "issued": n, "returns": returning,
            "witnesses": extended, "boundary_cases": toy_checks}
