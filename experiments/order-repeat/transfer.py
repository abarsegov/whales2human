"""FL260. Apply a frozen S19A model to two May dates, one encounter."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from hashlib import sha1, sha256
from itertools import pairwise
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import typical
import independent_fit

o = typical.o
MAY = ("2018-05-20", "2018-05-23")
PINS = "e8146429ed07282571278ea850661239bed9a3e7"


def catalogue(p, path, folder, lib):
    sys.path.insert(0, str(lib))
    import xlrd
    assert xlrd.__version__ == "2.0.2"
    buf = path.read_bytes()
    assert sha1(b"blob %d\0" % len(buf)+buf).hexdigest() == PINS
    raw = {}
    counter = 0
    for line in buf.decode().splitlines():
        digest, name = line.split()
        if not name.endswith(".xls"):
            continue
        sheet = folder/name
        assert sha256(sheet.read_bytes()).hexdigest() == digest
        tag = sheet.stem
        p.TAGS[tag] = MAY[0] if tag.startswith("sw140b") else MAY[1]
        assert tag.startswith(("sw140b", "sw143a"))
        table = xlrd.open_workbook(str(sheet)).sheet_by_index(0)
        records = []
        for j in range(1, table.nrows):
            row = table.row_values(j)
            if row[0] == "":
                continue
            marks = tuple(Q(str(x)) for x in row[4:] if x != "")
            gaps = tuple(b-a for a, b in pairwise(marks))
            assert len(marks) == row[0] and min(gaps) > 0 and row[1] in (0, 1)
            counter += 1
            records.append(p.Call(counter, tag, (tag, tag), marks[0], 2-int(row[1]),
                                  0, gaps, marks, True, False))
        raw[tag] = records
    assert len(raw) == 13
    return raw


def independent(raw):
    # Only for single-sheet, complete, binary role labels. No parent selection calls.
    out = {}
    for tag, group in raw.items():
        counts = Counter(c.onset for c in group)
        by_time = sorted(group, key=lambda c: (c.onset, c.line))
        for i, current in enumerate(by_time[:-1]):
            onset = current.onset
            if current.role != 2 or counts[onset] != 1 or len(current.clicks) < 3:
                continue
            issue = current.clicks[2]+Q(1, 10)
            if min(current.gaps[:2]) < Q(15, 1000):
                continue
            history = [c for c in by_time[:i] if c.onset >= onset-30]
            if any(c.clicks[-1] >= onset or counts[c.onset] != 1 or len(c.clicks) < 3
                   or min(c.gaps) < Q(15, 1000) for c in history):
                continue
            a = [c for c in history if c.role == 2]
            if not a or len(history)-len(a) < 2:
                continue
            nxt = by_time[i+1]
            if counts[nxt.onset] != 1 or not issue < nxt.onset <= onset+Q(19, 4):
                continue
            if any(abs(u-t) <= Q(1, 500) for c in (current, a[-1]) for t in c.clicks[:3]
                   for other in group if other.line != c.line for u in other.clicks if u <= issue):
                continue
            hit = all(Q(4, 5) <= v/w <= Q(5, 4)
                      for v, w in zip(current.gaps[:2], a[-1].gaps[:2]))
            out[current.line] = (nxt.line, int(nxt.role == 1), int(hit),
                                 bool(onset-by_time[0].onset >= 30))
    return out


def pair(raw, rows):
    lookup = {r.line:r for records in raw.values() for r in records}
    out = []
    for row in rows:
        a = lookup[row["anchor"]]
        prev = max((lookup[i] for i in row["prior"] if lookup[i].role == a.role),
                   key=lambda c:c.onset)
        out.append((a.gaps[:2], prev.gaps[:2]))
    return out


def flag(a, b):
    return all(Q(4, 5) <= x/y <= Q(5, 4) for x, y in zip(a, b))


def donors(queries, training, query_dates, train_dates):
    answer = []
    for (a, b), q in zip(queries, query_dates):
        groups = defaultdict(list)
        for (x, y), d in zip(training, train_dates):
            if q != d:
                groups[d].append((flag(a, y), flag(x, b)))
        answer.append(np.mean([np.mean(v, axis=0) for v in groups.values()], axis=0))
    return np.array(answer)


def design(rows, marginals):
    native = np.array([r["V"]["x"][:21] for r in rows], float)
    repeat = np.array([r["V"]["x"][21] for r in rows])
    return dict(G=native, GR=np.column_stack((native, repeat)),
                T=np.column_stack((native, marginals)),
                TR=np.column_stack((native, marginals, repeat)))


def predict(p, table, train, raw, test):
    d = np.array([r["date"] for r in train])
    day = np.array([r["date"] for r in test])
    assert not set(d) & set(day) and len(set(d)) == 13
    w = o.weights(d)
    y = np.array([r["V"]["y"] for r in train])
    m = typical.match_matrix(table, train)
    baseline = typical.fit(p, train, m, "V")
    assert round(baseline, 9) == .007739863
    a, b = pair(table, train), pair(raw, test)
    ma = typical.typicality(m, np.ones(len(d), bool), d, d)
    def mx(left, right):
        return np.array([[all(4*x <= 5*y and 4*y <= 5*x for x, y in zip(u, v))
                          for _, v in right] for u, _ in left], float)
    assert np.array_equal(m, mx(a, a))
    mb = np.column_stack((mx(b, a) @ w, mx(a, b).T @ w))
    assert np.max(abs(ma-donors(a, a, d, d))) < 1e-12
    assert np.max(abs(mb-donors(b, a, day, d))) < 1e-12
    f, z = design(train, ma), design(test, mb)
    probs = dict(half=np.full(len(test), .5), prior=np.full(len(test), w@y))
    diffs = []
    for k, x in f.items():
        q = np.vstack((x, z[k]))
        fit = o.parameters(x, y, w)(q)
        check = independent_fit.predict(x, y, w, q)
        diffs.append(np.max(abs(check-fit)))
        probs[k] = fit[len(train):]
    assert max(diffs) < 1e-7
    print("FL195 T-TR %.9f training prevalence %.9f" % (baseline, w@y))
    print("max train/test probability discrepancy below 1e-7, direct donors within 1e-12")
    return probs


def evaluate(test, pred, keep, label):
    d = np.array([r["date"] for r in test])
    file = np.array([r["tag"] for r in test])
    y = np.array([r["V"]["y"] for r in test])
    flag = np.array([r["V"]["x"][21] for r in test])
    loss = {k:(v-y)**2 for k, v in pred.items()}
    delta = loss["T"]-loss["TR"]
    def score(mask):
        if not mask.any():
            return None
        return float(o.weights(d[mask]) @ delta[mask])
    def fmt(v):
        return "NA" if v is None else "%.9f" % v
    print(label, "n sheets y1 match mismatch", *pred, "T-TR")
    enough, positive = True, True
    for key in [*MAY, "represented"]:
        ix = keep & (d == key) if key in MAY else keep
        count = int(ix.sum())
        if not count:
            print(key, 0, "NA")
            enough = positive = False
            continue
        a, b = int(sum(y[ix])), int(sum(flag[ix]))
        scores = [o.weights(d[ix]) @ v[ix] for v in loss.values()]
        gain = score(ix)
        print(key, count, len(set(file[ix])), a, b, count-b, *map(fmt, scores), fmt(gain))
        if key in MAY:
            enough &= count >= 5 and 0 < a < count and 2 <= b <= count-2
            positive &= gain > 0
        else:
            positive &= gain >= .002 and scores[-1] < min(scores[:2])
    omitted = []
    for tag in sorted(set(file[keep])):
        mask = keep & (file != tag)
        if set(d[mask]) == set(MAY):
            omitted.append(score(mask))
    print("sheet omissions retaining two dates, min max", len(omitted),
          fmt(min(omitted, default=None)), fmt(max(omitted, default=None)))
    print("support", enough, "all gates", bool(enough and positive and omitted
          and len(omitted) == len(set(file[keep])) and min(omitted) > 0))


def main(reader, csv, pins, folder, lib):
    assert __debug__
    p, panels = o.load(reader, csv)
    table, _ = p.catalogue(csv)
    raw = catalogue(p, pins, folder, lib)
    rows, flow = p.enumerate_cases(raw)
    test = [r for r in rows if p.scored(r, "V")]
    start = {tag:min(c.onset for c in group) for tag, group in raw.items()}
    kept = {r["anchor"]:(r["target"][0], r["V"]["y"], r["V"]["x"][21],
                          Q(r["onset"])-start[r["tag"]] >= 30) for r in test}
    direct = independent(raw)
    assert kept == direct and len(test) == len(direct), (len(kept), len(direct),
           len(set(kept.items()) ^ set(direct.items())))
    for date in MAY:
        seq = [c for tag, stream in raw.items() if p.TAGS[tag] == date for c in stream]
        print(date, "series marks role2", len(seq), sum(len(c.clicks) for c in seq),
              sum(c.role == 2 for c in seq))
        print("flow", sorted((k, v) for k, v in flow[date].items()
              if not k.startswith(("F ", "target after"))))
    print("two selectors agree", len(test))
    if test:
        preds = predict(p, table, panels["V"], raw, test)
        evaluate(test, preds, np.array([kept[r["anchor"]][-1] for r in test]), "primary")
        evaluate(test, preds, np.ones(len(test), bool), "relaxed")
    else:
        print("no eligible histories, support fails")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
