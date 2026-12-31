"""Check the hidden comparison, then reveal B's observed depth history."""
import importlib.util
from collections import Counter, defaultdict
from pathlib import Path
import math
import sys
import tempfile

import numpy as np


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


n = module("nested", Path(__file__).with_name("nested.py"))


def recount(root, t, tr, issues):
    path = root / n.FOLDER / "recount.py"
    path.write_bytes(n.git(n.FOLDER + "recount.py", "b4e26f6674bb9672da0aba3180062b4a506d346a"))
    r = module("recount", path)
    r.validate()
    catalog, all_rows = r.collect()
    matches = r.search(r.by_file(all_rows), catalog)
    matrices = []
    for early, ref in ((True, tr), (False, issues)):
        all_split, scored = r.split(all_rows, early)
        chosen = [a for a in (scored if early else all_split) if a.file in matches]
        assert {a.key: (a.y, a.x[-1], matches[a.file][1], a.block, a.peers) for a in chosen} == {
            t.identity(b): (b["y"], b["A"], b["L"], b["block"], tuple(map(int, b["peers"].split())))
            for b in ref}
        scored = [a for a in chosen if a.y is not None]
        x = np.array([(1., *a.x[:-1], matches[a.file][1], a.x[-1]) for a in scored])
        y = np.array([a.y for a in scored])
        counts = Counter(a.file for a in scored)
        w = np.array([1/math.sqrt(counts[a.file]) for a in scored])
        matrices.append((x, y, w, scored))
    (x, y, w, _), (z, target, _, rows) = matrices
    err = []
    for width in (11, 12):
        q, u = np.linalg.qr(x[:, :width]*w[:, None])
        beta = np.linalg.solve(u, q.T @ (y*w))
        err.append((z[:, :width] @ beta - target)**2)
    files = defaultdict(list)
    for row, e in zip(rows, zip(*err)):
        files[row.file].append(e)
    mse = np.mean([np.mean(v, axis=0) for v in files.values()], axis=0)
    g = (1-mse[1]/mse[0])*100
    assert [len(rows), len(files), len({a.block for a in rows})] == [2050, 326, 22]
    assert abs(g-13.5618) < .0001
    print("independent", len(rows), len(files), *(f"{v:.6f}" for v in (*np.sqrt(mse), g)))


def history(p, rows):
    seen = defaultdict(dict)
    for rec in sorted({r["rec"] for r in rows}):
        for a in p.table("minutes", rec):
            if a["depth"]:
                seen[rec, a["recording"], int(a["whale"])][int(a["minute"])] = int(a["depth"])
    for r in rows:
        track = seen[r["rec"], r["file"], r["B"]]
        m = r["m"]
        assert track.get(m) == r["current"]
        old = {j: d for j, d in track.items() if j < m}
        r["no_prev"] = int(m-1 not in old)
        r["no_fix"] = int(not old)
        if r["current"] is not None:
            r["route"] = "now"
            r["diff"] = 0 if r["no_prev"] else r["current"] - old[m-1]
        else:
            r["route"] = "absent"
            r["stale"] = old[max(old)] - r["L"] if old else 0
            r["age"] = m-max(old) if old else 0
            assert r["cold"] == (not old)


def main():
    with tempfile.TemporaryDirectory() as top:
        t, p, tr, issues = n.rebuild(Path(top))
        recount(Path(top), t, tr, issues)
        history(p, tr + issues)
    routes = {"now": ("current", "diff", "no_prev"), "absent": ("stale", "age", "no_fix")}
    for tag, use in (("hidden", False), ("revealed", True)):
        pairs = []
        print("sample rows files blocks rmse0 rmse1 gain_pct lo hi omit_min omit_max")
        for name, extra in routes.items():
            train = [r for r in tr if r["route"] == name]
            future = [r for r in issues if r["route"] == name]
            files = len(set(map(p.recording, train)))
            print(tag, name, "train files issued missing", len(train), files,
                  len(future), sum(r["y"] is None for r in future))
            if files < 30:
                print("unsupported route", name)
                return
            sample = n.pair(p, train, future, p.E + (extra if use else ()))
            n.stats(t, tag+"_"+name, sample)
            if name == "absent":
                for cold in (True, False):
                    part = [(r, e) for r, e in sample if r["cold"] == cold]
                    total = sum(r["cold"] == cold for r in future)
                    label = tag+("_never" if cold else "_stale")
                    print(label, "issued missing", total, total-len(part))
                    n.stats(t, label, part)
            pairs.extend(sample)
        assert len(pairs) == 2050 and len({t.identity(r) for r, e in pairs}) == 2050
        n.stats(t, tag+"_all", pairs)
        for rec in (t.LEFT, t.RIGHT):
            n.stats(t, tag+"_"+rec, [(r, e) for r, e in pairs if r["rec"] == rec])


if __name__ == "__main__":
    main()
