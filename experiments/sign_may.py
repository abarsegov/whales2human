"""Plan 559de813. python -I sign_may.py files.sha256 DATA_ROOT"""
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
import xlrd


PIN = "eafbf73d631ded17b92aed2ff31c1438aa707f1bd9c700850bd39706a88de23c"
MS = 60
CLIPS = {"sw140a": [2, 3, 15, 16], "sw140b": [11, 12, 13, 14, 25, 27],
         "sw143a": list(range(1, 10))}


@dataclass(frozen=True)
class Call:
    clip: str
    row: int
    role: object
    times: tuple

    @property
    def gaps(self):
        return np.diff(self.times)

    @property
    def valid(self):
        return len(self.times) >= 3 and all(10*MS <= v <= 600*MS for v in self.gaps[:2])

    @property
    def change(self):
        return self.times[0]+self.times[2]-2*self.times[1]


def load(pin, root):
    assert sha256(pin.read_bytes()).hexdigest() == PIN
    digest = {name: h for h, name in (line.split() for line in pin.read_text().splitlines() if line)}

    def checked(name):
        path = root/name
        if sha256(path.read_bytes()).hexdigest() != digest[name]:
            raise ValueError(name)
        return path

    audio = {}
    for tag, clips in CLIPS.items():
        for j in clips:
            path = checked(f"S04/{tag}_Coda_{j}.flac")
            info = sf.info(path)
            assert (info.format, info.channels, info.subtype, info.samplerate) == ("FLAC", 1, "PCM_16", 60000)
            audio[path.stem] = path
    sheets = {}
    for name in digest:
        if not name.endswith(".xls"):
            continue
        path = checked(name)
        tab = xlrd.open_workbook(str(path)).sheet_by_index(0)
        rows = []
        for i in range(1, tab.nrows):
            v = tab.row_values(i)
            t = tuple(round(x*60000) for x in v[4:] if x != "")
            assert len(t) == v[0] >= 2 and t == tuple(sorted(set(t)))
            rows.append(Call(path.stem, i+1, v[1], t))
        sheets[path.stem] = sorted(rows, key=lambda x: x.times[0])
    assert len(sheets) == 30 and len(audio) == 19
    # Same whole-clip credit/competition screen as #908 using every annotation view.
    disputed = set()
    for a, b in combinations([v for rows in sheets.values() for v in rows], 2):
        if a.clip[:5] != b.clip[:5]:
            continue
        if a.clip == b.clip and {a.role, b.role} == {0, 1}:
            if any(abs(u-v) <= 2*MS for u in a.times for v in b.times):
                disputed.add(a.clip)
        if a.clip[:6] != b.clip[:6] and a.role == b.role == 1 and len(a.times) == len(b.times):
            if np.max(abs(a.gaps-b.gaps)) <= 2*MS:
                disputed.update([a.clip, b.clip])
    counts, use = Counter(), {}
    for name, rows in sheets.items():
        if name not in audio:
            reason = "other"
        elif {r.role for r in rows} != {0, 1}:
            reason = "roles"
        elif name in {"sw140b_Coda_27", "sw143a_Coda_8"}:
            reason = "prior"
        elif name in disputed:
            reason = "disputed"
        else:
            reason = "keep"
            use[name] = (audio[name], rows)
        counts[reason] += 1
        counts[reason+" rows"] += len(rows)
    print("clips", dict(counts))
    return use


def predict(rows, i):
    a = rows[i]
    if not i or rows[i-1].role != 1:
        return "prior"
    b = rows[i-1]
    if not (b.valid and a.valid and b.change and a.change):
        return "gaps"
    if a.times[0]-b.times[0] > 8000*MS or a.times[0]-b.times[2] < 100*MS:
        return "lead"
    if (i >= 2 and rows[i-2].times[0] == b.times[0]) or (i+1 < len(rows) and rows[i+1].times[0] <= a.times[2]):
        return "competing"
    history = [v.change for v in rows[:i] if v.role == 1 and v.valid and v.change and v.times[2] < a.times[0]][-10:]
    q = (1+sum(v*b.change < 0 for v in history))/(2+len(history))
    return q, int(a.change*b.change < 0)


def outcome(rows, i, stop):
    c = next((v for v in rows[i+1:] if v.role == 1), None)
    if c is None or c.times[0]-rows[i].times[2] > 8000*MS:
        return "missing"
    if c.times[0]-rows[i].times[2] < 100*MS:
        return "early"
    if sum(v.times[0] == c.times[0] for v in rows) != 1:
        return "tied"
    if not c.valid or c.times[2] >= stop:
        return "gaps/coverage"
    return c


def peak(x, t):
    if t-75*MS < 1 or t+2*MS >= len(x):
        return 0, False, False
    base = np.abs(np.diff(x[t-75*MS-1:t-25*MS].astype(int)))
    chunk = x[t-2*MS-1:t+2*MS+1]
    mag = np.abs(np.diff(chunk.astype(int)))
    clipped = bool(((chunk == -32768) | (chunk == 32767)).any())
    return int(mag.argmax()-2*MS), mag.max() >= 12*max(1, np.median(base)), clipped


def evidence(x, triple, hist, shifts):
    support, measured = [], []
    for call in triple:
        v = [peak(x, t) for t in call.times[:3]]
        hist["marks"] += 3
        hist["passing"] += sum(int(z[1]) for z in v)
        hist["clipped"] += sum(z[2] for z in v)
        shifts.extend(abs(z[0]) for z in v if z[1])
        peak_change = call.change+v[0][0]-2*v[1][0]+v[2][0]
        supported = all(z[1] for z in v)
        support.append(supported)
        measured.append(peak_change)
        hist["triplets"] += int(supported)
        hist["order-agrees"] += int(supported and np.sign(peak_change) == np.sign(call.change))
    a = triple[1]
    hist["A present"] += int(support[1])
    hist["A changed"] += int(support[1] and measured[1]*a.change < 0)
    hist["A tied"] += int(support[1] and measured[1] == 0)
    hist["all present"] += int(all(support))
    hist["all agree"] += int(all(support) and all(v.change*m > 0 for v, m in zip(triple, measured)))
    return measured[1] if support[1] else 0


def cases(use):
    by_day = defaultdict(list)
    for day in ("sw140", "sw143"):
        funnel, hist, shifts = Counter(), Counter(), []
        for name, (path, rows) in sorted(use.items()):
            if not name.startswith(day):
                continue
            x, hz = sf.read(path, dtype="int16")
            assert hz == 60000 and max(r.times[-1] for r in rows) < len(x)
            funnel["clips"] += 1
            funnel["rows"] += len(rows)
            taken = set()
            for i, a in enumerate(rows):
                if a.role != 0:
                    continue
                item = predict(rows, i)
                if isinstance(item, str):
                    funnel[item] += 1
                    continue
                q, d = item
                prefix = [replace(v, times=tuple(t for t in v.times[:3] if t <= a.times[2]))
                          for v in rows[:i+1]]
                assert predict(prefix, i) == item
                c = outcome(rows, i, len(x))
                code = c if isinstance(c, str) else "scored"
                funnel[f"D{d} {code}"] += 1
                if isinstance(c, str):
                    continue
                b = rows[i-1]
                y = int(c.change*b.change < 0)
                funnel["return zero change"] += int(c.change == 0)
                triple = (b, a, c)
                ids = {v.row for v in triple}
                disjoint = taken.isdisjoint(ids)
                if disjoint:
                    taken.update(ids)
                strong = all(abs(r.change) > 2*MS for r in triple)
                delta = evidence(x, triple, hist, shifts)
                repick = int(delta*b.change < 0) if delta else q
                by_day[day].append((name, q, d, y, b.change, a.change, repick, strong, disjoint))
        print(day, "flow", dict(funnel))
        print(day, "audio incl repeated uses", dict(hist), "absolute sample shift median/max",
              np.median(shifts) if shifts else None, max(shifts, default=None))
    return by_day


def metrics(rows):
    scores = []
    for name, q, d, y, b, a, repick, strong, disjoint in rows:
        others = [v[5] for v in rows if v[0] == name]
        shifted = [(q*.9+.1*(v*b < 0)-y)**2 for v in others]
        current = (.9*q+.1*d-y)**2
        rotation = (sum(shifted)-current)/(len(others)-1) if len(others)>1 else current
        scores.append([(q-y)**2, current, (.9*q-y)**2, rotation, (.9*q+.1*repick-y)**2])
    return np.mean(scores, axis=0)


def show(label, values):
    print(label, " ".join("%.8f" % s for s in values), "gain %+.8f repicked %+.8f" %
          (values[0]-values[1], values[0]-values[4]))


def main(pin, root):
    print("versions", sys.version.split()[0], np.__version__, xlrd.__version__, sf.__version__)
    data = cases(load(pin, root))
    print("losses own current repeat displaced repicked-A")
    all_rows = []
    support = len(data) == 2
    for day, rows in data.items():
        counts = Counter((r[2], r[3]) for r in rows)
        print(day, len(rows), "D,Y", sorted(counts.items()))
        support &= all(len({r[k] for r in rows}) == 2 for k in (2, 3))
        show(day, metrics(rows))
        all_rows.extend(rows)
    support &= len(all_rows) >= 40 and all(min(Counter(r[k] for r in all_rows).values()) >= 10 for k in (2, 3))
    if len(data) < 2:
        print("insufficient dates")
        return
    summary = np.mean([metrics(rows) for rows in data.values()], axis=0)
    show("equal dates", summary)
    show("equal turns", metrics(all_rows))
    for key, idx in [("over 2ms", 7), ("disjoint", 8)]:
        subset = [[r for r in rows if r[idx]] for rows in data.values()]
        print(key, "support", list(map(len, subset)))
        if all(subset):
            show(key, np.mean([metrics(z) for z in subset], axis=0))
    drop = []
    for name in sorted({r[0] for r in all_rows}):
        kept = [[r for r in rows if r[0] != name] for rows in data.values()]
        if all(kept):
            v = np.mean([metrics(z) for z in kept], axis=0)
            drop.append(v[0]-v[1])
    print("clip deletions", len(drop), "range", min(drop, default=None), max(drop, default=None))
    passes = (summary[0]-summary[1] >= .005 and min(summary[2:4]) > summary[1]
              and all(metrics(rows)[0] > metrics(rows)[1] for rows in data.values()))
    print("adequate support", bool(support), "score criteria", bool(passes))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
