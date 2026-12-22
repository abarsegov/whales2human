"""522d3671. python -I switch_sound.py coda_context.py S19A.csv pr1170 data caller_audio.py files.sha256"""
from collections import Counter
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import switch_role as sr
import switch_may as sm

PIN = "9fedfa82b7f2bb8e36e37375261344c26c73d8cc12bd49815f04d35e269b94bf"
LIST = "eafbf73d631ded17b92aed2ff31c1438aa707f1bd9c700850bd39706a88de23c"


def prepare(rows, folder, code, manifest):
    assert sha256(code.read_bytes()).hexdigest() == PIN
    assert sha256(manifest.read_bytes()).hexdigest() == LIST
    sys.path.insert(0, str(code.resolve().parent))
    import caller_audio as ca
    assert Path(ca.__file__).resolve() == code.resolve()
    pins = {name: h for h, name in map(str.split, manifest.read_text().splitlines())}
    views = []
    for rec in sorted({r["rec"] for r in rows if r["day"] == "may"}):
        for suffix in (".xls", ".flac"):
            path = folder / (rec+suffix)
            assert sha256(path.read_bytes()).hexdigest() == pins["S04/"+path.name]
        times = sr.stamps(folder / (rec+".xls"))
        for r in rows:
            if r["rec"] == rec:
                views.append(dict(rec=rec, date=r["tag"], device=rec.split("_")[0],
                                  row=r["row"], label=r["who"], file=path,
                                  clicks=times[r["row"]]/1e9))
    assert len(views) == 483 and len({(v["rec"], v["row"]) for v in views}) == 483
    ca.measure_views(views)
    for v in views:
        ca.summarize(v)
    return ca, views


def rank(y, scores):
    diff = scores[y == 1, None]-scores[y == 0]
    return float((np.mean(diff > 0)+.5*np.mean(diff == 0))) if diff.size else np.nan


def classify(ca, views):
    results = {}
    for rec in sm.DISPUTED:
        cases = [v for v in views if v["rec"] == rec]
        for source in ("device", "opposite"):
            tr = [v for v in views if v["rec"] not in sm.DISPUTED and
                  (v["device"] == cases[0]["device"] if source == "device"
                   else v["date"] != cases[0]["date"])]
            assert {v["label"] for v in tr} == {0, 1}
            for kind, cols in [("level", ("level",)), ("shape", ("centroid", "ipi"))]:
                def xy(vs):
                    ok = [v for v in vs if all(v[c] is not None for c in cols)]
                    return (np.array([[v[c] for c in cols] for v in ok]), np.array([v["label"] for v in ok]),
                            np.array([v["row"] for v in ok]))
                xtr, ytr, _ = xy(tr)
                assert set(ytr) == {0, 1}
                x, y, ids = xy(cases)
                p = ca.predict(ca.fit_logistic(xtr, ytr), x)
                pred = np.where(p >= .8, 1, np.where(p <= .2, 0, -1))
                print(rec, source, kind, "train", len(xtr), "/", len(tr), "test", len(x), "/", len(cases),
                      "rank", f"{rank(y, p):.5f}", "correct wrong unsure missing",
                      sum(pred == y), sum((pred >= 0) & (pred != y)), sum(pred < 0), len(cases)-len(x))
                result = {}
                for i, k in enumerate(ids):
                    keep = ids != k
                    result[k] = (p[i], pred[i], rank(y[keep], p[keep]))
                results.setdefault(rec, []).append(result)
    return results


def compare(results, views, arr):
    single = arr[((arr[:, :2] != 0).sum(1) == 1) & (arr[:, -1] == 1)]
    assert len(single) == 10
    print("order device-level device-shape opposite-level opposite-shape")
    markers = set()
    totals = Counter()
    for row in single:
        rec = sr.A if row[0] else sr.B
        k = int(row[0]+row[1])
        markers.add((rec, k))
        label, = [v["label"] for v in views if v["rec"] == rec and v["row"] == k]
        scores = [r.get(k, (np.nan, -1, np.nan)) for r in results[rec]]
        verdict = ["missing" if not np.isfinite(p) else "abstain" if pred < 0 else
                   "same" if pred == label else "opposite" for p, pred, _ in scores]
        robust = all(a == "opposite" and score[2] >= .70 for a, score in zip(verdict, scores))
        print(rec, k, "label", label, "p1", *(f"{p:.4f}" for p, _, _ in scores),
              "other rank", *(f"{r:.4f}" for _, _, r in scores), *verdict, "flag", robust)
        totals["robust"] += int(robust)
        totals["any opposed"] += int("opposite" in verdict)
        totals["any missing"] += int("missing" in verdict)
        totals["all agree"] += int(all(q == "same" for q in verdict))
    print(dict(totals))
    return markers


def flanks(folder, views, markers):
    target = sr.stamps(folder/(sr.A+".xls"))
    other = {k: sr.stamps(folder/(k+".xls")) for k in {v["rec"] for v in views if v["device"] == "sw140a"}}
    assert len(other) == 4

    def same(x, y):
        return len(x) == len(y) and len(y) > 1 and max(abs(np.diff(x)-np.diff(y))) < 2000000

    match = [(i, key, j) for i, x in target.items() for key, marks in other.items()
             for j, y in marks.items() if same(x, y)]
    assert len(match) == 1
    i, key, j = match[0]
    a, b = target[i][0], other[key][j][0]
    hits = Counter()
    for u, x in target.items():
        for v, y in other[key].items():
            if i == u or j == v or not same(x, y):
                continue
            if abs((x[0]-a)-(y[0]-b)) <= 50000000:
                if x[0] < a and y[0] < b:
                    hits["before"] += 1
                if x[0] > a and y[0] > b:
                    hits["after"] += 1
    print("single gap match", sr.A, i, key, j, "one of ten", (sr.A, i) in markers,
          "neighbor support before after", hits["before"], hits["after"])


def main(code, table, parent, data, reader, manifest):
    with redirect_stdout(StringIO()):
        src, rows, tok = sm.load(code, table, parent, data)
    ca, views = prepare(rows, data/"S04", reader, manifest)
    results = classify(ca, views)
    prior = StringIO()
    with redirect_stdout(prior):
        best, arr = sr.compare(src, rows, tok)
        sr.match(data/"S04", parent)
        for rec, k in zip(sm.DISPUTED, best):
            sr.audio(rows, data/"S04", rec, k)
    saved = Path(__file__).with_name("switch-role-output.txt").read_text(encoding="utf-8")
    assert prior.getvalue().splitlines() == saved.splitlines()
    print("role sensitivity replay identical")
    markers = compare(results, views, arr)
    flanks(data/"S04", views, markers)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
