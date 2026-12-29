"""Compute exact min/max Brier differences over shared ordered forecasts."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from model import CELLS, F, STEP, clip, data, samples, weighted

ZERO, ONE = F(0), F(1)


def designs(test):
    for label, rows in samples(test).items():
        yield label, "date", weighted(rows)
        yield label, "case", weighted(rows, True)
        for d in sorted({r.date for r in rows}):
            yield label, "drop-" + d, weighted([r for r in rows if r.date != d])


def contrasts(pairs):
    # Signed wins of tempo over progress, split by actual outcome.
    out = {c: [ZERO, ZERO] for c in CELLS}
    for r, w in pairs:
        delta = w * (r.tempo - r.progress)
        out[r.cell][1-r.y] += delta if r.y else -delta
    return out


def loss(E, L, low, high):
    return (high - low) * (E * (2 - high - low) + L * (high + low))


def candidates(E, L, family):
    if family == "fixed":
        cuts = (ZERO, STEP, ONE - STEP, ONE)
        for a, b in zip(cuts, cuts[1:]):
            yield clip(a)
            yield clip(b)
            # Interpolate in t = (p-a)/(b-a) on [0,1].
            c, m, end = [loss(E, L, *clip(p)) for p in (a, (a+b)/2, b)]
            quad = 2 * (c + end - 2*m)
            linear = end - c - quad
            if quad:
                t = -linear / (2 * quad)
                if 0 < t < 1:
                    yield clip(a + (b-a)*t)
    elif family == "free":
        # F(high)-F(low) with F(x)=2E*x+(L-E)*x*x.
        # The diagonal gives zero, also attained at (0,0).
        points = [ZERO, ONE]
        if E != L and 0 < E / (E-L) < 1:
            points.append(E / (E-L))
        for low in points:
            for high in points:
                if low <= high:
                    yield low, high
    else:
        raise ValueError(family)


def extrema(E, L, family):
    choices = [(loss(E, L, *pair), pair) for pair in candidates(E, L, family)]
    return min(choices), max(choices)


def envelope(effects, family):
    by_cell = {c: extrema(E, L, family) for c, (E, L) in effects.items()}
    for i in (0, 1):
        yield (sum(x[i][0] for x in by_cell.values()),
               {c: x[i][1] for c, x in by_cell.items()})


def report(path):
    _, test = data(path)
    for label, design, pairs in designs(test):
        effects = contrasts(pairs)
        print(label, design, "E,L:", *(f"{c}={e},{l}" for c, (e, l) in effects.items()))
        for family in ("fixed", "free"):
            (a, lo), (b, hi) = envelope(effects, family)
            print(" ", family, f"{float(a):+.8f} {float(b):+.8f}", a, b)
            if design == "date":
                for side, witness in (("min", lo), ("max", hi)):
                    print("   ", side, *(f"{c}={l},{h}" for c, (l, h) in witness.items()))


if __name__ == "__main__":
    report(sys.argv[1])
