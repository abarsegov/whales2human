"""Leave the evaluated group out of the search over linear movement axes."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import read_inputs, arrays, cases_at
from predict import forecast, compare, rows, loss, saving
from oracle import minimize, moments
from independent import check


def selection(data, hold, verify=True):
    # Use only group labels to select training rows before even forming inner folds.
    train = rows(data, data[3] != hold)
    assert hold not in train[3] and len(np.unique(train[3])) == 4
    f = forecast(train)
    if verify:
        compare(train, f)
    e, u = train[1] - f[0][:, 2], train[2] - f[1]
    weights, v, _, low, high = minimize(*moments(e, u, train[3]))
    if verify:
        hi, lo = check(e, u, train[3], weights, v)
        assert abs(hi-high) < 1e-9 and abs(lo-low) < 1e-9
        low, high = lo, hi
    if low <= 0 or high-low > 1e-6:
        v = None
    return v, low, high


def challenge(data, name=None):
    x, y, c, g = data[:4]
    outer = forecast(data)
    e = y - outer[0][:, 2]
    u = c - outer[1]
    if name:
        compare(data, outer)
        w, v_all, _, _, _ = minimize(*moments(e, u, g))
        hi, lo = check(e, u, g, w, v_all)
        print(name, "rows", len(g), "early", int(c.sum()), "refit full-answer worst-group bracket %",
              f"{lo*100:.9f}", f"{hi*100:.9f}")
        print("held group n inner_low% inner_high% shared_MSE corrected_MSE held_gain%")
    gains = []
    for k in np.unique(g):
        mask = g == k
        v, lo, hi = selection(data, k)
        if name:
            alt_y, alt_c = y.copy(), c.copy()
            alt_y[mask] = 1000000 - y[mask]
            alt_c[mask] = 1-c[mask]
            altered = (x, alt_y, alt_c, *data[3:])
            other, l, h = selection(altered, k)
            assert lo == l and hi == h and np.array_equal(v, other)
            fit2 = forecast(altered)
            # The fourth forecast takes C itself as input. Changing test C
            # must leave the chosen axis, the baseline and p unchanged.
            np.testing.assert_array_equal(outer[0][mask, :3], fit2[0][mask, :3])
            np.testing.assert_array_equal(outer[1][mask], fit2[1][mask])
            np.testing.assert_array_equal(outer[2][mask], fit2[2][mask])
            # Overwriting outcomes alone must leave every forecast unchanged.
            only_y = forecast((x, alt_y, c, *data[3:]))
            for original, modified in zip(outer, only_y):
                np.testing.assert_array_equal(original[mask], modified[mask])
        if v is None:
            if name:
                print(k, mask.sum(), 100*lo, 100*hi, "abstain")
            continue
        before = e[mask] @ v
        after = before - u[mask]
        baseline = np.mean(before**2)
        adjusted = np.mean(after**2)
        assert baseline > 0
        gain = 100*(1-adjusted/baseline)
        direct = 100*(2*(u[mask]@before)-u[mask]@u[mask]) / (before@before)
        assert abs(direct-gain) < 1e-8
        gains.append(gain)
        if name:
            print(k, int(mask.sum()), f"{100*lo:.7f}", f"{100*hi:.7f}", f"{baseline:.7f}",
                  f"{adjusted:.7f}", f"{gain:+.6f}")
            print("  axis", *(f"{x:.11g}" for x in v))
    if name:
        print("verified inner/outer fits and invariance to overwritten held labels")
        print("improved", sum(x>0 for x in gains), "scored", len(gains), "of 5")
        if len(gains) == 5:
            print("minimum and arithmetic mean %", f"{min(gains):+.6f}", f"{np.mean(gains):+.6f}")
    return (len(gains) == 5 and min(gains) >= 1), (len(gains) < 5)


def diagnostic(data):
    g = data[3]
    f = forecast(data)
    def gap(z):
        return z[2]-z[3]
    def values(d, fit, mask=None):
        return loss(d, fit, mask)[0].mean(1)
    original = gap(values(data, f))
    print("Direct loss differences, shared minus extended. Omission then refits.")
    print("omit original fixed_rows refit_with_old_scales refit_with_new_scales gain%")
    tests = []
    for k in np.unique(g):
        keep = g != k
        subset = rows(data, keep)
        fit = forecast(subset)
        compare(subset, fit)
        fixed = gap(values(data, f, keep))
        mid = (*fit[:2], f[2][keep])
        updated = gap(values(subset, mid))
        final = values(subset, fit)
        print(k, *(f"{v:+.9f}" for v in [original, fixed, updated, gap(final), saving(final)]))
        part = {}
        for j in np.unique(subset[3]):
            part[j] = (gap(values(subset, mid, subset[3] == j)) - gap(values(data, f, g == j))) / 5
        assert abs(sum(part.values()) - (updated-fixed)) < 1e-12
        print("  contributions", *(f"{j} {v:+.9f}" for j, v in part.items()))
        if k in ("255", "259"):
            other = "259" if k == "255" else "255"
            net = updated-fixed
            ok = fixed <= 0 < updated and net > 0 and part[other] > net/2
            tests.append(ok)
            print("  other group share %", f"{100*part[other]/net:.5f}" if net else "undefined",
                  "first flips with predictions", fixed <= 0 < updated)
    print("Both predicted reversals accounted for", all(tests))


def main(data):
    no244 = rows(data, data[3] != "244")
    clear = rows(data, data[6] == "clear")
    assert len(no244[1]) == 245 and len(clear[1]) == 206
    results = [challenge(d, label) for d, label in [(no244, "without 244"), (clear, "copy screened")]]
    print("both pass", all(x[0] for x in results))
    diagnostic(data)


if __name__ == "__main__":
    db = read_inputs.read(*sys.argv[1:])
    data, _ = arrays(db, cases_at(db)[0])
    main(data)
