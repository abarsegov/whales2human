"""PO-01. Check the published roles against a forward shuffle and rebuild date components."""
import csv
import datetime as dt
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pam_tables import check


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def split(n, seed):
    # Raw 32-bit words, forward swaps. No sklearn, torch or detector code.
    rng = np.random.RandomState(seed)
    order = list(range(n))
    for i, v in enumerate(rng.randint(0, 2**32, size=n-1, dtype=np.uint32)):
        j = i + int(v) % (n - i)
        order[i], order[j] = order[j], order[i]
    roles = [""] * n
    train, val = int(.7*n), int(.15*n)
    for k, i in enumerate(order):
        roles[i] = "train" if k < train else ("val" if k < train + val else "test")
    return roles


def parse(name):
    source, date, _ = name.rsplit("_", 2)
    return source, dt.datetime.strptime(date, "%Y%m%d").date()


def verify(directory):
    check(directory)
    parents, short, children, calendar = [read(directory/n) for n in
        ("4minDataset.csv", "30secDataset.csv", "short_clips.csv", "days.csv")]
    keys = [x["FileName"] for x in parents]
    assert len(keys) == len(set(keys))
    for file, seed in (("hc-dataset.csv", 0), ("vae-dataset.csv", 1)):
        saved = read(directory/file)
        lookup = {x["FileName"]: x["split"] for x in saved}
        assert len(saved) == len(lookup) and set(lookup) == set(keys)
        roles = split(len(parents), seed)
        assert [lookup[name] for name in keys] == roles
        print(file, "roles match", dict(Counter(roles)))
    test = {k for k, role in zip(keys, roles) if role == "test"}  # VAE
    current = set(keys)
    orphan = [x["ParentFile"] for x in children if x["ParentFile"] not in current]
    linked = [x["ParentFile"] for x in children if x["ParentFile"] in current]
    training = [x["ParentFile"] for x, role in zip(children, split(len(children), 1)) if role == "train"]
    exposed = test.intersection(training)
    print("children, unmatched, absent parent IDs", len(children), len(orphan), len(set(orphan)))
    print("VAE test, exposed, positive exposed, training children", len(test), len(exposed),
          sum(int(x["Label"]) for x in parents if x["FileName"] in exposed),
          sum(k in test for k in training))
    # This descriptive check uses all training children, including historical references.
    train_days = {parse(k) for k in training}
    print("same source training child on adjacent day", sum(
        any((s, day+dt.timedelta(days=k)) in train_days for k in (-1, 1))
        for s, day in map(parse, test)))

    # Globally identical dates form one vertex. Shared study joins adjacent dates.
    allitems = [(seconds, *parse(x["FileName"]), x["Label"])
                for seconds, rows in [(240, parents), (30, short)] for x in rows]
    observations = {(s, d) for _, s, d, _ in allitems} | {parse(x["ParentFile"]) for x in children}
    par = {d: d for s, d in observations}

    def root(x):
        while x != par[x]:
            par[x] = par[par[x]]
            x = par[x]
        return x

    families = defaultdict(set)
    for s, day in observations:
        families["BAL" if s.startswith("BAL_") else s].add(day)
    for dates in families.values():
        for day in dates:
            nxt = day + dt.timedelta(days=1)
            if nxt in dates:
                x, y = root(day), root(nxt)
                par[max(x, y)] = min(x, y)
    D = {(int(x["seconds"]), x["source"], dt.date.fromisoformat(x["day"])): x for x in calendar}
    counts = Counter(allitems)
    assert len(calendar) == len(D) and set(D) == {r[:3] for r in allitems}
    for key, row in D.items():
        assert int(row["neg"]) == counts[key + ("0",)] and int(row["pos"]) == counts[key + ("1",)]
        assert row["block"] == root(key[2]).isoformat()
    print("source-day-length rows, current/all dates, current/all blocks", len(D),
          len({d for _, _, d in D}), len(par), len({root(d) for _, _, d in D}), len(set(map(root, par))))
    for col in ("fold", "alt"):
        groups = defaultdict(set)
        for (_, _, day), x in D.items():
            groups[root(day)].add(int(x[col]))
        assert all(len(z) == 1 and z <= set(range(7)) for z in groups.values())
        owner = {k: int(D[(240, *parse(k))][col]) for k in keys}
        child_fold = [owner[k] for k in linked]
        assert len(child_fold) == len(children) - len(orphan)
        print(col, "children inheriting current parent fold", len(child_fold))
        for i in range(7):
            train = {(sec, s) for (sec, s, _), x in D.items() if int(x[col]) not in (i, (i+1)%7)}
            missing = Counter((sec, s) for sec, s, d, _ in allitems
                              if int(D[sec, s, d][col]) == i and (sec, s) not in train)
            if missing:
                print(col, "test fold", i, "no train support", sorted(missing.items()))


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
