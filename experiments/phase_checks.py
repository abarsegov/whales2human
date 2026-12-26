"""Independent literal checks for the frozen stagger-phase calculation."""

from dataclasses import replace


def verify(parent, cases, span, integrate):
    """Check shifted excerpts against the parent and arithmetic against enumeration."""
    checks = 0
    for case, sequence in cases:
        assert case.complete
        original = case.b.t - case.a.t
        for mover in ("A", "B"):
            lo, hi = span(case, sequence, mover)
            assert isinstance(lo, int) and isinstance(hi, int) and lo <= original <= hi
            delays = {original, lo, hi, lo - 1, hi + 1, 500000, 500001,
                      1500000, 1500001, *range(500000, 1500001, 50000)}
            voice = case.a.who if mover == "A" else case.b.who
            for d in delays:
                offset = d - original if mover == "B" else original - d
                seq = sorted((replace(c, t=c.t + offset) if c.who == voice else c
                              for c in sequence), key=lambda c: (c.t, c.i))
                aid = (case.a.rec, case.a.i)
                bid = (case.b.rec, case.b.i)
                k = next(i for i, c in enumerate(seq) if (c.rec, c.i) == aid)
                valid = False
                if k + 1 < len(seq) and (seq[k + 1].rec, seq[k + 1].i) == bid:
                    row = parent["issue"](seq, k)
                    if row and 500000 < row.b.t - row.a.t <= 1500000:
                        found = {}
                        for c in seq[k + 2:]:
                            if c.t > row.z + 8000000:
                                break
                            if c.t > row.z:
                                found.setdefault(c.who, (c.rec, c.i))
                        valid = all(found.get(c.who) == (c.rec, c.i)
                                    for c in case.future)
                assert valid == (lo <= d <= hi and 500000 < d <= 1500000), \
                    "shift admissibility mismatch"
                checks += 1

    arithmetic = 0
    # Exhaustively cover ties, zero, both signs of z, and changes in ordering.
    for z in range(-12, 25):
        for lo in range(0, 16):
            for hi in range(lo, 21):
                count = total = 0
                for d in range(lo, hi + 1):
                    g = abs(d - z)
                    count += g < d
                    total += 2 * abs(g - d) - abs(2 * g - d)
                assert integrate(z, lo, hi) == (count, total), "integration mismatch"
                arithmetic += 1
    return {"shift_checks": checks, "integration_checks": arithmetic}
