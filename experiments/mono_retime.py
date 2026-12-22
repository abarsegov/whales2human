"""MF-03. Run as for mono_follow.py with the pinned id_joint.py path appended."""
from collections import Counter
import contextlib
import csv
from hashlib import sha256
import importlib.util
import io
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mono_follow as mf
import mono_anchors


def subset(data, mo_dir, joint):
    assert sha256(joint.read_bytes()).hexdigest() == (
        "a23b3309444964b7323e8345db4ec701d4b56c0444f370716cf9442d9c74326e")
    spec = importlib.util.spec_from_file_location("t1519", joint)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    sys.path.insert(0, str(mo_dir/"s07-join-audit"))
    import common as ac
    from score import anchored

    path = data/"S01"/"DominicaCodas.csv"
    assert ac.sha256(path) == ac.DC_SHA
    with path.open(encoding="utf-8-sig", newline="") as f:
        ids = {i: r["IDN"] for i, r in enumerate(csv.DictReader(f), 2)}
    audio = mod.recordings(data)
    links = list(mod.exact_links(audio))
    info = mono_anchors.rebuild(data/"S07", ac, anchored, ac.load_dc(path),
                                ac.load_map(), ids, audio, links)
    assert len(info) == 231
    offsets = {(a, b): d for a, b, d in links}
    selected, wide, counts = set(), set(), Counter()
    for pair, date, strict, wave, marks in mod.select(audio, info):
        selected.add(pair)
        if strict:
            wide.add(pair)
        for k in range(len(marks)-3):
            times, owners = zip(*marks[k:k+4])
            if times[3]-times[0] > .6*44100 or min(np.diff(times)) <= .006*44100:
                continue
            code = "".join("A" if v == owners[0] else "B" for v in owners)
            counts[code if code in ("ABAB", "ABBA") else "other"] += 1
    print("labels", len(info), "links", len(links), "pairs", len(selected), "windows", dict(counts))
    assert len(selected) == 23 and counts == {"ABAB": 62, "ABBA": 15, "other": 65}
    return info, offsets, selected, wide


def reproduce(data, book, retag, overlap, mo_dir):
    sections, bank = mf.setup(data, retag)
    raw = {}
    issue = mf.issue

    def observe(bank0, day, key, a, b, third, count, verify=False):
        if verify:
            assert key not in raw
            raw[key] = (day, a, b, third)
        yield from issue(bank0, day, key, a, b, third, count, verify)

    mf.issue = observe
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            mf.benchmark(sections, bank)
            mf.transfer(data, book, overlap, mo_dir, bank)
    finally:
        mf.issue = issue
    assert len(raw) == 58
    return raw, bank


def score(bank, plans):
    result = {}
    for key, (day, a, b, third) in plans.items():
        for e in mf.issue(bank, day, key, a, b, third, Counter(), verify=True):
            if e["active"]:
                j = e["j"]
                e["target"] = (b[j+1]-b[j])/mf.MS
                e["base"] = mf.predict(bank, day, a[:e["k"]], b[:j+1])[0]/(5*mf.MS)
                result[key, j] = e
    return result


def describe(label, values, detail=False):
    n, days, avg = mf.scores(label, list(values.values()), detail=detail)
    return n, days, avg


def compare(old, new):
    same = sorted(old.keys() & new.keys())
    changed = [k for k in same if old[k]["k"] != new[k]["k"]]
    print("common", len(same), "lost", len(old)-len(same), "added", len(new)-len(same),
          "different A interval", len(changed))
    if not same:
        return
    for field in ("target", "base"):
        diff = np.array([new[k][field]-old[k][field] for k in same])
        print(field, "mean signed / median absolute / max absolute shift, ms", mf.fmt(
            [np.mean(diff), np.median(abs(diff)), np.max(abs(diff))]))
    for name, source in [("catalogue", old), ("peaks", new)]:
        describe(name+" common", {k: source[k] for k in same}, True)
        describe(name+" same index", {k: source[k] for k in same if k not in changed})

def main(data, book, retag, overlap, mo_dir, joint):
    info, offsets, pairs, wide = subset(data, mo_dir, joint)
    original, bank = reproduce(data, book, retag, overlap, mo_dir)
    scores = score(bank, original)
    print("gaps pairs dates, ms errors B/older/latest/last-B then gains vs B/older")
    n, d, loss = describe("MF-01", scores)
    assert (len(scores), n, d) == (43, 31, 5) and mf.fmt(loss[:3]) == "13.153 16.839 13.937"
    restricted, peaks = {}, {}
    for key, (day, a, b, third) in original.items():
        pair = tuple(sorted(key))
        if pair not in pairs:
            continue
        x, y = key
        restricted[key] = original[key]
        shift = offsets[pair] * (1 if x < y else -1)
        assert round(mf.S*shift/44100) == b[0]
        def locate(c, lag):
            return [round((v+lag-22050)*mf.S/44100) for v in info[c][3]]
        ta, tb = locate(x, 0), locate(y, shift)
        assert (len(ta), len(tb)) == (len(a), len(b))
        if ta[0] < tb[0]:
            peaks[key] = day, ta, tb, third
    print("58 original accepted, retained on T-1519", len(restricted),
          "reversed/tied", len(restricted)-len(peaks))
    old, new = score(bank, restricted), score(bank, peaks)
    describe("catalogue restricted", old)
    describe("peak times", new)
    print("MF-01 scores outside restriction", len(scores)-len(old))
    compare(old, new)
    for name, source in [("catalogue", old), ("peaks", new)]:
        describe(name+" >10ms", {k: v for k, v in source.items() if tuple(sorted(k[0])) in wide})


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
