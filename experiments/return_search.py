"""T-1647 forward/reversed search in five files. Only aggregate results."""
from concurrent.futures import ProcessPoolExecutor
import csv
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

import xlrd

PROGRAM = {
    "answers.csv": "e8a305ea2711f75e00d4e905413a42081b130e52eba35b850f6b37afd65214b5",
    "find.py": "bb28cdfa4c1d837933296c3391d10a7ad5581627ad202bfaaccbf31fced1db02",
    "inputs.sha256": "323fe70afb97f92267cb8312918d3779e537487ec0a23560d508e3a9549c6a80",
    "recordings.csv": "f5c70e4c8772f8d99e92df779a655014d3a30df14218a07312c44d132d8cf816",
    "weights.json": "b89b54bf18d76006dc0ff1d84b4356d90a10149a9044a56cc8b64b638eb958b5",
}
CUES = {
    "sw140b_Coda_11": [(27, 30)],
    "sw140b_Coda_12": [(10, 11), (11, 13)],
    "sw140b_Coda_25": [(8, 9)],
    "sw143a_Coda_5": [(8, None)],
    "sw143a_Coda_7": [(38, 41)],
}


def check(path, digest, text=False):
    data = path.read_bytes()
    if text:
        data = data.replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"wrong version: {path.name}")


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return {r["recording"]: r for r in csv.DictReader(f)}


def setup(parent, data, bank):
    for name, digest in PROGRAM.items():
        check(parent/name, digest, True)
    hashes = {p: h for h, p in (s.split() for s in
              (parent/"inputs.sha256").read_text().splitlines())}
    for name in CUES:
        for ext in (".xls", ".flac"):
            rel = "S04/"+name+ext
            check(data/rel, hashes[rel])
    for name in ("s19a.csv", "DominicaCodas.csv"):
        check(bank/name, hashes[name])
    api = runpy.run_path(str(parent/"find.py"))
    book = api["rhythms"](str(bank))
    assert len(book) == 270
    weights = json.loads((parent/"weights.json").read_text())
    return api["search"], book, weights


def find_one(task):
    parent, data, name, reverse, book, weights = task
    search = runpy.run_path(str(parent/"find.py"))["search"]
    return search((str(data/"S04"/(name+".flac")), reverse, book, weights))


def batch(pool, parent, data, engine, reverse):
    _, book, weights = engine
    jobs = [(parent, data, name, reverse, book, weights[name[2:5]]) for name in CUES]
    return pool.map(find_one, jobs)


def recount(parent, runs):
    counts = table(parent/"recordings.csv")
    answers = table(parent/"answers.csv")
    bins = ["u25", "25_40", "40_55", "o55"]
    print("RS-01 5 pinned project files, 12 inputs, 270 reference rhythms")
    print("clip listed score-pass judged accepted")
    results = {}
    for name, trial in zip(CUES, runs, strict=True):
        n, back, dur, listed, out = trial
        assert name == n and not back
        passed = sorted((x for x in out if x["score"] >= 0),
                        key=lambda x: (x["t0"], x["t1"]))
        judged = [x for x in passed if not x["screened"]]
        row = counts[name]
        decisions = answers[name]["second_judge"]
        saved = answers[name]["second_judge_as_saved"]
        assert len(listed) == sum(int(row["listed_"+s]) for s in bins)
        assert len(judged) == int(row["finds_judged"]) == len(decisions) == len(saved)
        assert len({(x["t0"], x["t1"]) for x in judged}) == len(judged)
        accepted = [x for x, k in zip(judged, decisions) if k in "yp"]
        assert len(accepted) == sum(int(row["accepted_"+s]) for s in bins)
        assert decisions.count("y") == int(row["accepted_yes_only"])
        print(name, len(listed), len(passed), len(judged), len(accepted), flush=True)
        results[name] = passed, judged, accepted, decisions, saved, dur
    return results


def intervals(path, requests):
    sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
    onsets = {}
    for j in range(1, sh.nrows):
        row = sh.row_values(j)
        onsets[j+1] = (min(F(x) for x in row[4:] if x != ""), int(row[1]))
    for row, target in requests:
        start, role = onsets[row]
        later = sorted((s, r) for r, (s, who) in onsets.items()
                       if who != role and start < s <= start+10)
        assert (later[0][1] if later else None) == target
        end = later[0][0] if target else start+10
        yield row, start, end, target is None


def inside(values, start, end, closed, expand=0):
    # First evaluate against seconds, then check against integer sample ticks
    # and exact worksheet fractions, including the inclusive right limit.
    a = float(start) - expand/1000
    b = float(end) + expand/1000
    hit = 0
    for x in values:
        direct = a < x and (x <= b if closed else x < b)
        k = round(x*60000)
        assert abs(x*60000-k) < 1e-6
        first = int((start-F(expand, 1000))*60000) + 1
        last = (end+F(expand, 1000))*60000
        final = last.numerator//last.denominator if closed else (last.numerator-1)//last.denominator
        assert direct == (first <= k <= final)
        hit += int(direct)
    return hit


def windows(data, results):
    print("RS-02 clip row through-target-exclusive-or-timeout-inclusive: "
          "accepted judged score-pass accepted-full-10s")
    for name, requests in CUES.items():
        passed, judged, accepted, _, _, _ = results[name]
        for row, a, b, closed in intervals(data/"S04"/(name+".xls"), requests):
            numbers = [inside([q["t0"] for q in pool], a, b, closed)
                       for pool in (accepted, judged, passed)]
            full = inside([q["t0"] for q in accepted], a, a+10, True)
            print(name, row, *numbers, full, flush=True)


def stress(data, results, runs):
    v = [1., 1.5, 2.]
    assert inside(v, F(1), F(2), False) == 1 and inside(v, F(1), F(2), True) == 2
    assert inside(v, F(1), F(2), False, 5) == 3 and inside(v, F(1), F(2), True, -5) == 1
    print("RS-03 synthetic pass. clip row accepted-expanded contracted yes-only saved "
          "reverse-in-window reverse-screen-pass-in-file")
    for name, trial in zip(CUES, runs, strict=True):
        requests = CUES[name]
        _, judged, accepted, decisions, saved, length = results[name]
        n, rev, duration, _, rev_out = trial
        assert name == n and rev and duration == length
        reverse = [duration-x["t1"] for x in rev_out if x["score"] >= 0 and not x["screened"]]
        primary = [x["t0"] for x in accepted]
        strict = [x["t0"] for x, k in zip(judged, decisions) if k == "y"]
        earlier = [x["t0"] for x, k in zip(judged, saved) if k in "yp"]
        for row, a, b, closed in intervals(data/"S04"/(name+".xls"), requests):
            wider = inside(primary, a, b, closed, 5)
            tighter = inside(primary, a, b, closed, -5)
            assert tighter <= inside(primary, a, b, closed) <= wider
            print(name, row, wider, tighter,
                  *(inside(q, a, b, closed) for q in (strict, earlier, reverse)),
                  len(reverse), flush=True)


if __name__ == "__main__":
    parent, data, bank = map(Path, sys.argv[1:4])
    engine = setup(parent, data, bank)
    stage = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    with ProcessPoolExecutor(max_workers=3) as pool:
        results = recount(parent, batch(pool, parent, data, engine, False))
        if stage >= 2:
            windows(data, results)
        if stage >= 3:
            stress(data, results, batch(pool, parent, data, engine, True))
