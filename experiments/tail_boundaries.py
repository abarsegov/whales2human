"""TB-01. See tail-boundaries.md for pinned dependencies and inputs."""
from functools import cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

SRC = {
    "own_cycle.py": "cf544a83bdbc4250438085eea93b7e59aeeaf42d450d513e4b17078f828b60f2",
    "paired-opening.sha256": "db6ff83fa584b64b95402599f35b02c0ce2da0d4b20e7f33dbc8251d7760fc7a",
    "remote_shortage_check.py": "b879e2d0b52abea16cc07899b1c46d3081e9e456a748532b43cb461fdd3e6c96",
    "remote_shortage_posthoc.py": "bd2912d4b33e3e64ed4d69fe2da59dd6436245568817b715602e8839dd1aad7f",
    "remote_shortage.py": "6ebd0ee5aa34e883220f21708a5fb6c9b1c3f464f3d26236dfc87cc9a7e323a3",
    "remote-reply-gap/replay.py": "96b1e073f01de1d699f69a0652f058f1603103889adfc66cbd8a8316b03aa65b",
}
NAME = "CETI23-223"
LINK = {8: 198, 21: 197}
BIT = {i: 1 << (i-1) for i in range(1, 26)}
BACKGROUNDS = [696191, 704351, 704383]
CONTROL = {696191: (203, .002943, -.005230),
           696319: (204, .004386, -.004384),
           1744767: (204, -.000563, -.009125),
           1744895: (205, .000928, -.008278)}


def modules(src):
    for name, digest in SRC.items():
        body = (src/name).read_bytes().replace(b"\r\n", b"\n")
        if sha256(body).hexdigest() != digest:
            raise ValueError(name)
    sys.path[:0] = [str(src), str(src/"remote-reply-gap")]
    import own_cycle as oc
    import remote_shortage_posthoc as ph
    import replay
    return oc, ph, replay


def inputs(data, ph, replay):
    rs = ph.rs
    records = rs.load(data)
    names = sorted(n for n, rows in records.items() if rs.listeners(rows))
    assert [n[7:] for n in names] == " ".join(replay.BLOCKS).split()
    candidates = sorted((c for _, c, _, _ in ph.listener_like(data, records, names)),
                        key=lambda c: (round(c["times"][0]*96000) not in replay.ONSETS,
                                       c["name"], c["times"][0]))
    keys = [[c["name"], [round(t*96000) for t in c["times"]]] for c in candidates]
    assert len(keys) == 25 and sha256(json.dumps(keys).encode()).hexdigest() == replay.KEYS
    print("verified 66 inputs and 25 ordered sample keys")
    extras = dict(enumerate(candidates, 1))
    for i, row in LINK.items():
        child = extras[i]
        parent, = [c for c in records[NAME] if c["row"] == row]
        assert child["name"] == NAME and ph.tail(child, [parent])
        wait = child["times"][0] - parent["times"][-1]
        assert wait > 0 and parent["n"] + child["n"] <= 40
        shared = [m for m, _ in rs.listeners(records[NAME])
                  if all(rs.role(c, m, rs.PRIMARY[2]) == "own" for c in (parent, child))]
        assert len(shared) == 1 and round(shared[0], 3) == 2.867
        print("ID", i, "sheet", row, "picks", child["n"], "gap ms %.3f end shift ms %.3f" %
              (1000*wait, 1000*(child["times"][-1]-parent["times"][-1])))
    return {n:records[n] for n in names}, extras


def table(oc, ph, replay, recs, extras, expose=False):
    rs = ph.rs
    grouped = {rs.encounter(n): j for j, group in enumerate(replay.BLOCKS)
               for n in recs if n[7:] in group.split()}
    bits = {n: sum(BIT[i] for i, c in extras.items() if c["name"] == n) for n in recs}

    @cache
    def local(name, separate, continued):
        assert not separate & continued
        calls = list(recs[name])
        for i, r in LINK.items():
            if continued & BIT[i]:
                assert name == NAME
                k, = [k for k,c in enumerate(calls) if c["row"] == r]
                times = list(calls[k]["times"]) + list(extras[i]["times"])
                assert all(b > a for a, b in zip(times, times[1:]))
                calls[k] = dict(calls[k], times=times, n=len(times))
        assert rs.listeners(calls) == rs.listeners(recs[name])
        added = [c for i,c in extras.items() if separate & BIT[i]]
        rows, dates, unknown, _ = ph.timelines(oc, {name:calls}, ph.never, {name:added})
        ivs, _, ctx, _ = rs.silences(oc, rows, dates, unknown)
        risk = oc.risk_sets(ivs)
        return oc.design(ivs, risk, *rs.clocks(oc, ctx))

    @cache
    def score(separate, continued):
        design = [row for name in recs
                  for row in local(name, separate & bits[name], continued & bits[name])]
        risks = [[x[k]] + x[:k] + x[k+1:] for _, x, k in design]
        assert risks
        origins = [key for key, _, _ in design]
        results = []
        for groups in (origins, [grouped[n] for n in origins]):
            values, _, folds = replay.models(risks, groups)
            direct = [(n, x, k) for n, (_, x, k) in zip(groups, design, strict=True)]
            g, per = oc.heldout(direct)
            assert folds.keys() == per.keys()
            assert abs(g-values.mean()) < 1e-8
            assert max(abs(per[d][1]-v) for d, v in folds.items()) < 1e-8
            results += [float(values.mean()), sum(folds.values())/len(folds)]
        return len(design), results

    def shared(x,y):
        return "border" if min(abs(x),abs(y)) <= 1e-8 else ("yes" if max(x,y) < 0 else "no")

    def run():
        for mask, (n, original, blocked) in CONTROL.items():
            count, (a, _, b, _) = score(mask, 0)
            assert count == n and abs(a-original) <= .5e-6 and abs(b-blocked) <= .5e-6
        assert abs(score(1753055,0)[1][0]+.00001003) <= .5e-8
        assert abs(score(1753087,0)[1][0]-.000814) <= .5e-6
        print("six published controls matched")
        print("background ID8 ID21 n original blocked equal-original equal-blocked both both-equal")
        for base in BACKGROUNDS:
            assert not base & (BIT[8] | BIT[19] | BIT[21])
            for states in product("OCS", repeat=2):
                sep = base | sum(BIT[i] for i,j in zip(LINK,states) if j == "S")
                con = sum(BIT[i] for i,j in zip(LINK,states) if j == "C")
                n, (a,u,b,v) = score(sep,con)
                print(base, *states, n, *(f"{t:+.9f}" for t in (a,b,u,v)), shared(a,b), shared(u,v))
        print("distinct fits", score.cache_info().currsize, "both scorers agree at 1e-8 per fold")
    if expose:
        return local, bits, grouped, score
    return run


def main(src, data):
    oc, ph, replay = modules(src)
    recs, extras = inputs(data, ph, replay)
    table(oc, ph, replay, recs, extras)()


if __name__ == "__main__":
    main(*(Path(v).resolve() for v in sys.argv[1:]))
