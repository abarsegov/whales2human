"""PO-04. Alternative per-split fitting, direct pair comparisons and rank controls."""
import csv
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pam_order as main


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def literal(sources, blocks, groups, y, folds, bins):
    base, pred = [None] * len(y), [None] * len(y)
    for i in range(7):
        training = [j for j, k in enumerate(folds) if k != i and k != (i + 1) % 7]
        n, hits = Counter(), Counter()
        for j in training:
            for key in (sources[j], (sources[j], bins[j])):
                n[key] += 1
                hits[key] += y[j]
        for j, k in enumerate(folds):
            if k != i:
                continue
            s = sources[j]
            m = (s, bins[j])
            base[j] = (hits[s] + 1) / (n[s] + 2)
            pred[j] = (hits[m] + 10 * base[j]) / (n[m] + 10)
    a, d = defaultdict(list), defaultdict(list)
    for b, v, p, q in zip(blocks, y, base, pred):
        d[b].append((v-p)**2 - (v-q)**2)
    for g in groups:
        pos = [pred[j] for j in g if y[j]]
        neg = [pred[j] for j in g if not y[j]]
        if pos and neg:
            wins = sum((u > v) + 0.5 * (u == v) for u in pos for v in neg)
            a[blocks[g[0]]].append(wins / (len(pos) * len(neg)))
    out = (mean(v for x in d.values() for v in x), mean(map(mean, d.values())), mean(map(mean, a.values())))
    return base, pred, out


def deciles(groups, order, n):
    result = [-1] * n
    for g in groups:
        for j, key in enumerate(order(g)):
            result[key] = int(10 * ((j + 0.5) / len(g)) + 1e-12)
    assert all(0 <= k < 10 for k in result)
    return result


def confirm(path, sec, file, rng):
    data = read(path/file)
    y = [int(x["Label"]) for x in data]
    src = [x["Dataset"] for x in data]
    names = [x["FileName"] for x in data]
    day = [x[len(s)+1:len(s)+9] for x, s in zip(names, src)]
    byday = defaultdict(list)
    for i, pair in enumerate(zip(src, day)):
        byday[pair].append(i)
    groups = list(byday.values())
    lookup = {(r["source"], r["day"].replace("-", "")): r for r in read(path/"days.csv")
              if r["seconds"] == str(sec)}
    calendar = [lookup[key] for key in zip(src, day)]
    blocks = [d["block"] for d in calendar]
    rules = [list, lambda g: sorted(g, key=names.__getitem__),
             lambda g: sorted(g, key=y.__getitem__), lambda g: rng.sample(g, len(g))]
    features = [deciles(groups, r, len(y)) for r in rules]
    s, _, _, ff, xx, labels, _ = main.package(path, sec)
    assert s.tolist() == src and labels.tolist() == y and xx.tolist() == features[:2]
    print(sec, "row and lexical bins differ on", sum(x != z for x, z in zip(*features[:2])), "files")
    for j, name in enumerate(("fold", "alt")):
        f = [int(d[name]) for d in calendar]
        assert f == ff[j].tolist()
        for k, tag in enumerate(("row", "lex", "planted order", "random order")):
            p, q, out = literal(src, blocks, groups, y, f, features[k])
            x = main.np.array(features[k])
            a, b, _ = main.forecast(s, ff[j], x, labels)
            err = max(max(abs(a - p)), max(abs(b - q)))
            assert err < 1e-12
            print(sec, name, tag, "gain,block gain,AUC", *(f"{v:+.8f}" for v in out), "max error", float(err))


if __name__ == "__main__":
    root = Path(sys.argv[1])
    main.check(root)
    rng = random.Random(26122608)
    confirm(root, 240, "4minDataset.csv", rng)
    confirm(root, 30, "30secDataset.csv", rng)
