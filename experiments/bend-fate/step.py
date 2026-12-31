"""FL228. Does any shrinkage of the course adjustment rescue the forecast?"""

from copy import copy
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tracks import weights, rebuild, fit
from refit import Model, optimize

LO, HI, END = F(1, 20), F(19, 20), F(1, 5)


def clip(x):
    return max(LO, min(HI, x))


def fixed(rows):
    sample = []
    cuts = {F(), END}
    for r, weight in zip(rows, weights(rows)):
        # Keep the binary-float baseline, enforcing decimal clip endpoints.
        p, q = clip(F(r["p"][0])), F(r["recent"])
        y = F(r["y"]) if r["y"] is not None else F(q >= 0)
        assert abs(q) <= 1
        sample.append((p, q, y, weight))
        if q:
            k = ((HI if q > 0 else LO)-p)/q
            if 0 < k < END:
                cuts.add(k)

    def score(w):
        return sum(((p-y)**2-(clip(p+w*q)-y)**2)/n for p, q, y, n in sample)

    best, chosen = F(0), F(0)
    ordered = sorted(cuts)
    for left, right in zip(ordered, ordered[1:]):
        a = b = c = F()
        for p, q, y, n in sample:
            if LO < p+(left+right)*q/2 < HI:
                a -= q*q/n
                b += 2*(y-p)*q/n
            else:
                c += ((p-y)**2-(clip(p+right*q)-y)**2)/n
        if not left:
            derivative = b
        options = [left, right]
        if a and left < -b/(2*a) < right:
            options.append(-b/(2*a))
        for w in sorted(options):
            s = (a*w+b)*w+c
            assert s == score(w)
            if s > best:
                best, chosen = s, w
    print("fixed right-derivative, best step, gain, full gain",
          *(f"{float(z):+.9f}" for z in (derivative, chosen, best, score(END))))
    print("fixed target blocked", best < F(1, 100))
    return best


def scaled(model, step):
    # Multiply the original training scale by 200. Then the recent
    # increment in the new units is the old increment times step.
    new = copy(model)
    new.scale *= 200
    new.den *= 200**2
    new.lo *= 200
    new.hi *= 200
    new.model = [(a*200, [(j, v*200) for j, v in terms], d*step, 200*e, w, j)
                 for a, terms, d, e, w, j in model.model]
    return new


def refitted(rows):
    model = Model(rows)
    grid = []
    assert all(r["y"] in (None, 0, 0.5, 1) and abs(r["recent"]) <= 1 for r in rows)
    for i in range(201):
        model_i = scaled(model, i)
        _, low, high, witness, splits = optimize(model_i, 12)
        grid.append((F(low, model_i.den), F(high, model_i.den), i, witness, splits))
    assert grid[0][:2] == (0, 0)
    expected = {93: "-0.006984072", 86: "-0.029468142"}[len(rows)]
    assert all(f"{float(x):+.9f}" == expected for x in grid[-1][:2])
    low, _, step, labels, _ = max(grid, key=lambda r: r[0])
    upper = max(v[1] for v in grid)
    allowed = upper+F(19, 20000)
    # Reconstruct the baseline with the original float fit on the witness.
    sample = [r.copy() for r in rows]
    for i, label in zip(model.miss, labels):
        sample[i]["y"] = label/2
    fit(sample)
    direct = 0.
    for r, n in zip(sample, weights(sample)):
        p, y = r["p"][0], r["y"]
        adj = max(0.05, min(0.95, p+step/1000*r["recent"]))
        direct += ((p-y)**2-(adj-y)**2)/n
    assert abs(float(low)-direct) < 1e-13
    print("refit best attained, step, grid upper, continuous upper",
          f"{float(low):+.9f}", step/1000, f"{float(upper):+.9f}", f"{float(allowed):+.9f}")
    print("exact grid points", sum(a == b for a, b, *_ in grid),
          "splits", sum(g[-1] for g in grid), "target blocked", allowed < F(1, 100))


def main():
    rows = rebuild(False)
    for panel in [[r for r in rows if r["y"] is not None], rows,
                  [r for r in rows if r["reason"] != "speed"]]:
        print("issues", len(panel))
        fixed(panel)
        if len(panel) > 54:
            refitted(panel)
    print("quadratic pieces, grid endpoints and direct witness refits verified")


if __name__ == "__main__":
    main()
