"""Secondary label-only audit. Keep original predictions, dates and histories fixed."""
from collections import Counter
from itertools import product
import sys

import numpy as np

from conditional import ref, sample
from listed import heldout


def first(stream, issue, within_bout):
    after = [a for a in stream if a.start > issue["at"] + ref.EPS]
    if not after:
        return "end", None
    a = after[0]
    if a.start > issue["at"] + 4 + ref.EPS:
        return "late", None
    if within_bout and a.bout != issue["key"][2]:
        return "other-bout", None
    if len(after) > 1 and after[1].start - a.start <= ref.EPS:
        return "tie", None
    if a.disputed or not a.role:
        return "ambiguous", None
    return "known", int(a.role == 1)


def audit(paths):
    rows, day, x, c, z = sample(paths)
    p = heldout(x, c, z, day, day)[0].prod(axis=2)
    counts = Counter(day)
    w = np.array([1 / (len(counts)*counts[d]) for d in day])

    def score(labels):
        h, r = ((p - labels[:,None])**2).T
        return np.dot(w, h-r)

    g = score(z)
    assert abs(g + .00009182) < 5e-9
    calls = sorted(ref.calls(paths)[0], key=lambda a: (a.start, a.row))
    categories, alternatives, seen = [], [], set()
    for a in ref.extract(paths)[0]:
        key = a["key"]
        if key not in seen:
            seen.add(key)
            continue
        tag = [v for v in calls if v.tag == key[0]]
        rec = [v for v in tag if v.rec == key[1]]
        name, label = first(rec, a, True)
        row = rows[len(categories)]
        assert row["episode"] == key[:3] and label == a["target"] == row["target"]
        assert a["day"] == row["day"] and a["repeat"] == row["x"][-2]
        categories.append(name)
        alternatives.append([first(s, a, False)[1] for s in (rec, tag)])
    cat = np.array(categories)
    assert np.array_equal(cat == "known", c)
    contrib = ((p[:,0]-z)**2 - (p[:,1]-z)**2) * w
    assert abs(sum(contrib)-g) < 1e-12
    print("primary", f"{g:+.8f}")
    print("category n dates weighted contribution")
    for label in ("known", "end", "late", "other-bout", "tie", "ambiguous"):
        m = cat == label
        print(label, sum(m), len(set(day[m])), f"{sum(contrib[m]):+.8f}")
    print("scope changed-labels known B gained-B lost-B gain")
    for name, labels in zip(("REC", "tag"), zip(*alternatives)):
        alt = np.array([i == 1 for i in labels], int)
        print(name, sum(i != r["target"] for i,r in zip(labels, rows)),
              sum(i is not None for i in labels), sum(alt),
              sum(alt > z), sum(alt < z), f"{score(alt):+.8f}")
    uncertain = np.flatnonzero(np.isin(cat, ["tie", "ambiguous"]))
    unresolved = np.flatnonzero(~c)
    assert (len(uncertain), len(unresolved)) == (3, 107)
    delta = 2*w*(p[:,1]-p[:,0])

    def flip(indices):
        test = z.copy()
        assert not test[indices].any()
        test[indices] = 1
        result = score(test)
        assert abs(result - g - delta[indices].sum()) < 1e-12
        return result

    single = np.array([flip([i]) for i in unresolved])
    print("single >0 >=.005", sum(single > 0), sum(single >= .005))
    three = [flip(uncertain[np.array(bits, bool)]) for bits in product([0,1], repeat=3)]
    print("three-only range", f"{min(three):+.8f}", f"{max(three):+.8f}")
    low = flip(unresolved[delta[unresolved] < 0])
    high = flip(unresolved[delta[unresolved] > 0])
    print("all unresolved range", f"{low:+.8f}", f"{high:+.8f}")
    best = unresolved[np.argsort(-delta[unresolved])]
    best = best[delta[best] > 0]
    curve = g + np.cumsum(delta[best])
    assert abs(curve[-1]-high) < 1e-12
    for criterion, hit in ((">0", curve > 0), (">=.005", curve >= .005)):
        k = 1 + np.argmax(hit) if hit.any() else None
        if k:
            assert abs(flip(best[:k])-curve[k-1]) < 1e-12
        print("min hypothetical changes", criterion, k if k else "unreachable")


if __name__ == "__main__":
    audit(sys.argv[1:])
