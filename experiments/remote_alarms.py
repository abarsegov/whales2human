"""Transfer a fixed tag onset detector to #1033's remote pairs."""
from collections import Counter, defaultdict
from hashlib import file_digest
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import sys

import numpy as np
from scipy.signal import resample_poly
import soundfile as sf

PINS = {
    "remote_loudness_join.py": "56e2d32887cbbc53c4c7a2697860e3d0ea6880d3ea2b5ea0e2a6b2cca1fb0571",
    "paired-opening.sha256": "db6ff83fa584b64b95402599f35b02c0ce2da0d4b20e7f33dbc8251d7760fc7a",
    "blind_start.py": "3ee46fdb5ae67a219f56e5ba2fc2ed7a0b23aa85db24bc0e8d32285d1d9046dd",
    "early_sound.py": "1f38248a46a411f1beac93a352e3ab06290ea9cb9261b2868d02410258fb9b5f",
    "end_availability.py": "5b77bde7c0a272b60828b5e9187ee4ad613a4afb554f0a7720c703d6d8f1e691",
}


def modules(parent, tag):
    for name, want in PINS.items():
        with ((parent if name in ("paired-opening.sha256", "remote_loudness_join.py") else tag)/name).open("rb") as f:
            assert file_digest(f, "sha256").hexdigest() == want
    sys.path[:0] = [str(tag.resolve()), str(parent.resolve())]
    import remote_loudness_join as r
    import blind_start as b
    return r, b


def linked(r):
    stems = sorted({r.stem_cluster(k) for k in r.STEMS})
    group = {k: k for k in stems}
    for a, b in combinations(stems, 2):
        if r.date_cluster(a) == r.date_cluster(b) or (
                a[:6] == b[:6] and abs(int(a[-3:])-int(b[-3:])) <= 5):
            old, new = sorted([group[a], group[b]], reverse=True)
            group = {k: new if g == old else g for k, g in group.items()}
    return {s: group[r.stem_cluster(s)] for s in r.STEMS}


def audit(root, r):
    links = linked(r)
    with Path("remote-views.private.csv").open("w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow("source release clip group date_group coarse audio_sha sheet_sha rate channels start stop cut use".split())
        for stem in r.STEMS:
            files = ["Remote/"+stem+ext for ext in (".WAV", ".xls")]
            wav, _ = [r.checked(root, k) for k in files]
            meta = sf.info(str(wav))
            assert (meta.samplerate, meta.subtype, meta.channels) == (96000, "PCM_16", 1+(stem=="CETI22-027"))
            w.writerow(["S62R", "Haifa CETI22-23", stem, r.stem_cluster(stem), r.date_cluster(stem),
                        links[stem], *(r.MANIFEST[p] for p in files), meta.samplerate, meta.channels,
                        0, meta.frames, "channel 1, dedup, #1033 levels", "spent remote evaluation"])
    assert len(r.STEMS) == 33 and len(r.MANIFEST) == 66
    print("remote files, date groups, coarse", len(links), len(set(map(r.date_cluster, r.STEMS))), len(set(links.values())))
    return links


def verify_pairs(codas, pairs):
    observed = Counter((p.window, p.a.row_id, p.b.row_id, int(p.dl_db > 0)) for p in pairs
                       if p.window != "near" and abs(p.dl_db) >= 6)
    wanted = Counter()
    for a, b in combinations(codas, 2):
        if a.level_db is None or b.level_db is None or abs(a.level_db-b.level_db) < 6:
            continue
        gap = b.ts[0]-a.ts[0]
        if 200000000 <= gap <= 1000000000:
            name = "join"
        elif 2000000000 <= gap <= 4000000000 and b.ts[0]-a.ts[-1] > 200000000:
            name = "ctrl"
        else:
            continue
        if len(a.ts) == len(b.ts) and max(abs(np.diff(a.ts)-np.diff(b.ts))) <= 2000000:
            continue
        wanted[name, a.row_id, b.row_id, int(a.level_db < b.level_db)] += 1
    assert wanted == observed


def roster(root, r):
    calls, pairs, flow = {}, [], Counter()
    for key in r.STEMS:
        rows, counts = r.parse_xls_codas(root/"Remote"/(key+".xls"), key)
        flow.update(counts)
        x, hz = sf.read(str(root/"Remote"/(key+".WAV")), always_2d=True)
        y = r.bandpass_2_20k(x[:, 0], hz)
        del x
        r.measure_coda_levels(rows, y, hz)
        del y
        pp, _ = r.extract_pairs(rows, key)
        verify_pairs(rows, pp)
        calls[key] = rows
        pairs.extend(pp)
    valid = sum(c.level_db is not None for rows in calls.values() for c in rows)
    print("sheet", flow, "valid", valid)
    assert (flow["raw_rows"], flow["exact_dups"], flow["dedup_codas"], valid) == (1184, 78, 1106, 1060)
    for window, ref in [("join", (28, 71)), ("ctrl", (104, 223))]:
        pp = [p for p in pairs if p.window == window and abs(p.dl_db) >= 6]
        count = sum(p.dl_db > 0 for p in pp), len(pp)
        print("marked", window, count, "above 18", sum(abs(p.dl_db) > 18 for p in pp), flush=True)
        assert count == ref
    return calls, pairs


def convert(native):
    a = np.rint(resample_poly(native.astype(float), 5, 8, window=("kaiser", 5.), padtype="constant"))
    sat = int(np.count_nonzero((a < -32768) | (a > 32767)))
    return a.clip(-32768, 32767).astype(np.int16), sat


def wave(path):
    x, hz = sf.read(str(path), dtype="int16", always_2d=True)
    assert hz == 96000
    x = x[:, 0]
    y, saturated = convert(x)
    print("PCM", path.stem, len(x), int(np.sum((x == -32768) | (x == 32767))), saturated)
    return x, y


def check_prefix(native, x, stop):
    # Block origin must have the same resampling phase as the beginning.
    start = max(0, stop//5-2000)
    end = (stop*8+4)//5+96
    prefix = native[8*start:end]
    segment = convert(prefix)[0]
    assert np.array_equal(segment[32:stop+1-5*start], x[start*5+32:stop+1])
    changed = np.r_[prefix, np.full(128, 32767, dtype=np.int16)]
    assert np.array_equal(convert(changed)[0][:stop+1-5*start], segment[:stop+1-5*start])


def scan(native, series, scratch, phase, b, rule):
    e = b.e
    sf.write(str(scratch), series, b.HZ, subtype="PCM_16")
    length, peaks, times = e.grid(scratch, phase, rule)
    assert length == len(series)
    x = series.astype(np.int32)
    dx = np.abs(np.diff(x, prepend=np.int32(0)))
    prev, features = [], []
    for i, k in enumerate(peaks):
        stop = times[k]
        assert 0 < stop-k <= 30*b.MS
        if i % 401 == 0:
            check_prefix(native, series, stop)
            assert rule(x[:stop+1], stop-25*b.MS)
        features.append(b.features(dx, k, stop, prev))
        prev.append(k)
    assert all(y-x > 2*b.TOL for x, y in zip(peaks, peaks[1:]))
    return np.asarray(features).reshape(-1, 10), peaks


def training(info, local, phase, b):
    triggers = b.scan(info[3], info[4], phase, info[0]["detected"])
    _, begin, inside = b.targets(info, local)
    data = [b.panel(triggers, begin, begin, inside, day) for day in sorted(set(info[4].values()))]
    x = np.vstack([v[0] for v in data])
    y = np.concatenate([v[1][0] for v in data])
    n = sum(v[2][0] for v in data)
    assert n == 515
    # Recover the fitted linear scores from their values at zero and unit vectors.
    models = {}
    for label, width in (("context", 10), ("level", 4)):
        basis = np.vstack((np.zeros(width), np.eye(width)))
        fit, val = b.fit(x[:, :width], y, basis)
        intercept, coef = val[0], val[1:]-val[0]
        assert np.max(np.abs(fit-(intercept+x[:, :width]@coef))) < 1e-8
        cut = b.rank(fit, y, n)[0]
        print("train", phase//b.MS, label, len(x), sum(y), cut, int((fit>=cut).sum()), flush=True)
        models[label] = (intercept, coef, cut)
    return models

def matches(calls, peaks, b, shift):
    marks = [(round(c.t_start*b.HZ/10**9)+shift, c.row_id) for c in calls]
    matched = []
    for k in peaks:
        found = min((p for p in marks if abs(p[0]-k) <= b.TOL),
                    key=lambda p: (abs(p[0]-k), p), default=None)
        matched.append(-1 if found is None else found[1])
        if found is not None:
            marks.remove(found)
    assert len(marks)+sum(i >= 0 for i in matched) == len(calls)
    return np.asarray(matched, dtype=int)


def transfer(src, calls, models, phase, b, rule, scratch):
    rows, total = defaultdict(list), Counter()
    for name, sheet in sorted(calls.items()):
        native, series = wave(src/"Remote"/(name+".WAV"))
        x, peaks = scan(native, series, scratch, phase, b, rule)
        del native, series
        flags = np.vstack([matches(sheet, peaks, b, shift) for shift in (0, -b.HZ, b.HZ)])
        ids = [(name, int(k)) for k in flags[0]]
        total[name[:6]] += len(sheet)
        for label, (intercept, coef, cut) in models.items():
            scores = x[:, :len(coef)] @ coef + intercept
            keep = scores >= cut
            rows[label].append((name[:6], scores, keep, flags, ids))
    recognized = {}
    for model, data in rows.items():
        for group in [*sorted(total), "all"]:
            subset = [t for t in data if group in ("all", t[0])]
            n = sum(total.values()) if group == "all" else total[group]
            score = np.concatenate([t[1] for t in subset])
            keep = np.concatenate([t[2] for t in subset])
            flags = np.hstack([t[3] for t in subset])
            y = flags >= 0
            ap = b.rank(score, y[0], n)[1]
            hits, earlier, later = y[:, keep].sum(axis=1)
            print("transfer", phase//b.MS, model, group, "marks peaks support alarms hits shifts", n,
                  len(score), sum(y[0]), sum(keep), hits, earlier, later, "P R AP",
                  *(round(float(v), 6) for v in (hits/max(1, sum(keep)), hits/n, ap)))
            if group == "all":
                idx = [k for t in subset for k in t[-1]]
                recognized[model] = {k for k, ok in zip(idx, keep) if ok and k[1] >= 0}
                recognized["support"] = {k for k in idx if k[1] >= 0}
                assert len(recognized[model]) == hits and len(recognized["support"]) == sum(y[0])
    return recognized


def describe(pp, detected, first, links, verbose):
    counts, endpoints = Counter(), Counter()
    by_group = [defaultdict(Counter) for _ in range(2)]
    for p in pp:
        q = int((p.dl_c1 if first else p.dl_db) > 0)
        a, b = (p.stem, p.a.row_id), (p.stem, p.b.row_id)
        endpoints.update([a, b])
        i, j = a in detected, b in detected
        counts[q, "n"] += 1
        counts[q, "a"] += i
        counts[q, "b"] += j
        counts[q, "ab"] += i and j
        for table, label in zip(by_group, (p.date_cl, links[p.stem])):
            table[label][q, "n"] += 1
            table[label][q, "ab"] += i and j
    def ratio(v, col):
        n = v[1, col]+v[0, col]
        return v[1, col]/n if n else np.nan
    def difference(v):
        return ratio(v, "ab")-ratio(v, "n")
    def raw(col):
        return f"{counts[1, col]}/{counts[0, col]}"
    print("QL/LQ all first second both", *(raw(c) for c in ("n", "a", "b", "ab")),
          "shift", round(difference(counts), 5), "reused endpoints", sum(v > 1 for v in endpoints.values()))
    if verbose:
        for label, groups in zip(("date", "coarse"), by_group):
            active = sum((v[1,"ab"]+v[0,"ab"]) > 0 for v in groups.values())
            diffs = [difference(counts - v) for v in groups.values()]
            print(label, "retained groups", active, "deletion range", np.min(diffs), np.max(diffs))


def order(pairs, results, r, links, phase):
    for win in ("join", "ctrl"):
        selected = [p for p in pairs if p.window == win and abs(p.dl_db) >= 6]
        first = [p for p in pairs if p.window == win and p.dl_c1 is not None and abs(p.dl_c1) >= 6]
        for variant in ("support", "level", "context", "disjoint", "first-click"):
            rows = (first if variant == "first-click" else
                    r.disjoint_nearest(selected) if variant == "disjoint" else selected)
            print("pairs", phase, win, variant, end=" ")
            describe(rows, results.get(variant, results["context"]), variant=="first-click", links,
                     variant=="context")


if __name__ == "__main__":
    parent, remote, tag, score, manifest, script, *rest = map(Path, sys.argv[1:])
    r, b = modules(parent, tag)
    links = audit(remote, r)
    local = rest[0] if len(rest) == 1 else b.e.ea.Source(*rest)
    info = b.e.inventory(script, local, score, manifest)
    calls, pairs = roster(remote, r)
    impulse = np.zeros(9600)
    impulse[4800] = 16000
    assert np.argmax(convert(impulse)[0]) == 3000
    for phase in (0, 5*b.MS):
        models = training(info, local, phase, b)
        with TemporaryDirectory(dir=".") as tmp:
            results = transfer(remote, calls, models, phase, b, info[0]["detected"], Path(tmp)/"scan.wav")
        order(pairs, results, r, links, phase//b.MS)
