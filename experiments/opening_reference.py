"""OP-02. python -I opening_reference.py S01.csv S19A.csv original1549.py S04/"""
from bisect import bisect_right
from collections import defaultdict
import contextlib
import io
from pathlib import Path
from statistics import mean
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
import opening_roles as op

# S04 rows of experiments/inputs.sha256 at 5b71ee4d5.
MAY = """15784ddca7b91745fc18204481eb48410d364f66e43b768788277e747941fc4d  S04/sw140a_Coda_15.xls
2706d776de13d96da97ee740bcd3835fe5beb38d862cb53ce70e3f7814e99c09  S04/sw140a_Coda_16.xls
6f1d46f0f1c9fdb0e351cfe2397b695cb4eef59f841145fb0ec354fbd24a9ae0  S04/sw140a_Coda_2.xls
33da37776372256681f604c07197713effae2187f12f1e7aa7e27669531f08c0  S04/sw140a_Coda_3.xls
ac9e9fbd375c9e52836d6a4c971794310a75b3101588da27c0eb004866442512  S04/sw140b_Coda_11.xls
ceaf06b8b3a91579ed3f82c0a7aa2478158b92882cfdb77e980e678fba4753f6  S04/sw140b_Coda_12.xls
e6c378b5e38d76c603a0938629b594040564942d2ed6ab181e2c847d69cfc05f  S04/sw140b_Coda_13.xls
202685478b3028b7de649b37c40ea595c69bc9f3ffc5ce5ccafa961fcdfcfb59  S04/sw140b_Coda_14.xls
2a489f2ffd3d7c7cb9cd58c4973347c8ffc4e1fcac8d5d63cb8699febf0cd7cb  S04/sw140b_Coda_25.xls
d815977baef3ef9188bb48fe00b18faf7f55e48969c7df3a00e435a2b74b890e  S04/sw140b_Coda_27.xls
ea0dc60ee4b7b4c99c66fd92fc9e166a80f58326d418fb3f6a83e67fad9b3334  S04/sw140b_Coda_28.xls
480c75a6a37796fc1f4ede3a37cc95b003dde97c8de1c3ed39c2dd5e3b09f270  S04/sw140b_Coda_30.xls
dc1d9d3b57d408efe42f9a1a0166d003d8ddbf2009fa1dbd5669bf4b84743099  S04/sw140b_Coda_31.xls
1b238fe91bf3a1a8283dc4af18018e002692bc546a51d1278ae57f08decf554e  S04/sw140b_Coda_33.xls
40412697bf46928b7ecb5cc3ab13b7c0ec585fb646d35cce6a141e576279b1aa  S04/sw140b_Coda_36.xls
312d0363be08e24528375dfeb9c7c620e017eec8f29267c594822c17a3fca60b  S04/sw140b_Coda_38.xls
035ddd32df5504bf6a442b4b94acb31897685464c0fb4781d4ceeae3a75c5c0f  S04/sw140b_Coda_7.xls
7263c83497bd7abcc43e18b2168ff41ffb65956d2aaed56769ca7c6b4642f0d2  S04/sw140b_Coda_8.xls
b33de8a882c1676fdfd52422abcb0bf4dee08293e42806aa3c205ee3e6043ae3  S04/sw143a_Coda_1.xls
40c31b7ea8861c0380782aff18b457d0c8d36804085c73bc64be97ddd9f31ec6  S04/sw143a_Coda_2.xls
77c141dbb3587a5c688997f8d80420a5bec83d62d8b91107b55234b635c8badb  S04/sw143a_Coda_3.xls
718bc0f670728dedad385c03e156b3ee665deb4596c8f8dcb494ce5d26bd328e  S04/sw143a_Coda_4.xls
c0f11e38cabe3a80a0cc4d79b4f3b251201a2190f2d0f14026781e87b70087d6  S04/sw143a_Coda_5.xls
b53b65ebefc59aa2aef8a3d751fe143090e1ce641b611dc8266601303eda35b8  S04/sw143a_Coda_6.xls
5adf065b6c90102085e2688296f3b35149ba02d08aed77c92e11885da012e4f2  S04/sw143a_Coda_7.xls
db693ab7ae36c3b1f634ae1a51ef20765f83a66f473e227c8de7f9bd56a7b7ff  S04/sw143a_Coda_8.xls
8cc3a8962a9965972e1c660634d9cee756c696486c0295804a030c5923f5e85e  S04/sw143a_Coda_9.xls
"""


def may_inputs(mod, path):
    with TemporaryDirectory() as temp, contextlib.chdir(temp):
        Path("experiments").mkdir()
        Path("experiments/inputs.sha256").write_text(MAY)
        rows = mod["load"]("S04", path)
    bad = mod["breaks"](rows)
    assert len(rows) == 758 and len(bad) == 6
    result = []
    for trim in (0, 1):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            expected = mod["select"](rows, bad.copy(), trim)
            mod["report"]("S04", trim, expected)
        cases = []
        known = {(r.record, r.number): r.gaps()[0] for r in rows}
        for day, loc, cell, a, y, tie, rot in expected:
            rec, _, _, previous, _, reply = loc
            cases.append(dict(day=day, cell=cell, a=a, rot=rot, y=y, tie=tie,
                              b=known[rec, previous], target=known[rec, reply]))
        # Recover full precision of the published probability in each case.
        for x in cases:
            cell = [t for t in cases if t["day"] != x["day"] and t["cell"] == x["cell"]]
            x["p"] = (1+sum(t["y"] for t in cell))/(2+len(cell))
            for field, key in (("a","q"), ("rot","r")):
                sub = [t for t in cell if t[field] == x[field]]
                x[key] = (4*x["p"]+sum(t["y"] for t in sub))/(4+len(sub))
        disputed = [x for x in cases if x["a"] != x["cell"][0]]
        correct = sum(not x["tie"] and x["a"] == x["y"] for x in disputed)
        by_day = defaultdict(list)
        for x in cases:
            by_day[x["day"]].append([(x[k]-x["y"])**2 for k in "pqr"])
        avg = [tuple(map(mean, zip(*g))) for g in by_day.values()]
        losses = tuple(map(mean, zip(*avg)))
        assert len(by_day) == 2 and len(cases) == [57,45][trim]
        if not trim:
            assert (correct, len(disputed)) == (15,30)
            assert [round(v, 5) for v in losses] == [.24056,.26139,.24181]
        else:
            assert (correct,len(disputed)) == (10,23)
            assert [round(v, 5) for v in losses] == [.25130,.29192,.25365]
        print("May verified", len(cases), correct, len(disputed), *(f"{v:.6f}" for v in losses))
        result.append(cases)
    return result


def forecast(target, source):
    for x in target:
        reference = [t for t in source if t["day"] != x["day"]]
        assert reference and x["y"] == (x["target"] > x["b"])
        probs = []
        for feature in (None, "a", "rot"):
            values = [t["target"] for t in reference if feature is None or t[feature] == x[feature]]
            count = sum(v > x["b"] for v in values)
            assert count == len(values) - bisect_right(sorted(values), x["b"])
            prior = 4*probs[0] if feature else 1
            probs.append((count+prior)/(len(values)+(4 if feature else 2)))
        x["probs"] = probs


def report(label, target, published=True):
    by_day = defaultdict(list)
    for x in target:
        values = [.5, x["q"], *x["probs"]]
        by_day[x["day"]].append([(v-x["y"])**2 for v in values])
    means = [tuple(map(mean, zip(*by_day[d]))) for d in sorted(by_day)]
    print(label, "n", len(target), "dates", len(by_day))
    if published:
        print("  published+A, reference, sign, rotation",
              *(f"{mean(a):.6f}" for a in list(zip(*means))[1:]))
    else:
        print("  reference, sign, rotation", *(f"{mean(a):.6f}" for a in list(zip(*means))[2:]))
    for old, new, title in [(0,2,"ref v .5"), (1,2,"ref v published"),
                            (2,3,"sign v ref"), (4,3,"sign v rotation")]:
        if not published and old == 1:
            continue
        gains = [day[old]-day[new] for day in means]
        reduced = [(sum(gains)-g)/(len(gains)-1) for g in gains]
        print(" ", title, "gain %.6f omit %.6f %.6f positive dates %d" %
              (mean(gains), min(reduced), max(reduced), sum(g > 0 for g in gains)))


def main(s01, s19, original, s04):
    base, other = op.checked(s01, op.S01), op.checked(s19, op.S19)
    groups = [op.oc.cases(s01, trim) for trim in (False, True)]
    mod = op.verify(original, s01, groups)
    may = may_inputs(mod, s04)
    for trim, (dialogue, sheets) in enumerate(zip(groups, may, strict=True)):
        for c in dialogue:
            c["b"] = op.gaps(base[c["ids"][2]])[0]
            c["target"] = op.gaps(base[c["ids"][4]])[0]
        print("trim", trim)
        for key, rows in [("S01",dialogue), ("S04",sheets)]:
            forecast(rows, rows)
            report(key, rows)
        assert not {x["day"] for x in dialogue} & {x["day"] for x in sheets}
        forecast(sheets, dialogue)
        for x in sheets:
            cell = [t for t in dialogue if t["cell"] == x["cell"]]
            p = (1+sum(t["y"] for t in cell))/(2+len(cell))
            sub = [t for t in cell if t["a"] == x["a"]]
            x["q"] = (4*p+sum(t["y"] for t in sub))/(4+len(sub))
        report("S01 to S04", sheets)
        if not trim:
            subsets = op.split(dialogue, op.link(base, other, 100_000))
            for key in ("B-wearer", "all-other"):
                report(key, subsets[key])
            # Refit both reference rules and the original comparisons without sw061.
            reduced = [x.copy() for x in dialogue if x["day"] != "sw061"]
            forecast(reduced, reduced)
            for x in reduced:
                cell = [t for t in reduced if t["day"] != x["day"] and t["cell"] == x["cell"]]
                p = (1+sum(t["y"] for t in cell))/(2+len(cell))
                sub = [t for t in cell if t["a"] == x["a"]]
                x["q"] = (4*p+sum(t["y"] for t in sub))/(4+len(sub))
            report("S01 remove sw061", reduced)


if __name__ == "__main__":
    main(*(Path(v).resolve() for v in sys.argv[1:]))
