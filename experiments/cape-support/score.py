"""CAPE29. Run the original T-3007 comparisons on four independently filtered rosters."""

from collections import defaultdict
import contextlib
import csv
import gzip
import hashlib
import io
import os
from pathlib import Path
import runpy
import shutil
import sys
from tempfile import TemporaryDirectory
import numpy as np

HERE = Path(__file__).resolve().parent
PROGRAM = HERE.parent / "place-hour"
DATA = HERE.parent / "whale-minutes"
sys.path[:0] = [str(HERE), str(PROGRAM)]
import verify


def pin(path, expected):
    b = path.read_bytes()
    if path.suffix in (".py", ".csv"):
        b = b.replace(b"\r\n", b"\n")
    if hashlib.sha1(f"blob {len(b)}\0".encode() + b).hexdigest() != expected:
        raise ValueError("unexpected input " + path.name)


def quality(r):
    return int(r["steady"] or 0) >= 60 and .5 <= float(r["uneven"] or 99) < 10


def subsets():
    with gzip.open(DATA/"halved.csv.gz","rt") as f:
        half = {(r["recorder"],r["recording"],r["whale"],r["half"]):r for r in csv.DictReader(f)}
    out = {k:defaultdict(set) for k in verify.VERSIONS}
    for path in sorted((DATA/"whales").glob("*.csv.gz")):
        name = path.name[:-7]
        with gzip.open(path, "rt") as f:
            for r in csv.DictReader(f):
                key = (r["recording"],r["whale"])
                out["whole"][name].add(key)
                if float(r["loud"]) >= 20:
                    out["loud"][name].add(key)
                for j, version in enumerate(("first","second"), 1):
                    if r["interval"] and float(r["interval"]) <= .66:
                        h = half.get((name,*key,str(j)))
                        if not h or h["found"] != "yes" or (quality(r) and not quality(h)):
                            continue
                    out[version][name].add(key)
    counts = [sum(map(len, x.values())) for x in out.values()]
    print("source track counts", *counts)
    if counts != [15832,3804,7399,7361]:
        raise ValueError("roster counts")
    return out


@contextlib.contextmanager
def inputs(version, rosters, names):
    previous = Path.cwd()
    with TemporaryDirectory(prefix="cape-", dir=HERE.parents[2]) as root:
        where = Path(root)/"whale-minutes"
        (where/"minutes").mkdir(parents=True)
        (where/"recordings").mkdir()
        shutil.copyfile(DATA/"days.csv", where/"days.csv")
        for name in names:
            file = name+".csv.gz"
            if name[:3] != "BLE":
                shutil.copyfile(DATA/"recordings"/file, where/"recordings"/file)
            with gzip.open(DATA/"minutes"/file,"rt",newline="") as f, gzip.open(
                    where/"minutes"/file,"wt",newline="") as g:
                reader = csv.DictReader(f)
                writer = csv.DictWriter(g, fieldnames=reader.fieldnames)
                writer.writeheader()
                for row in reader:
                    key = row["recording"],row["whale"]
                    if key not in rosters["whole"][name]:
                        raise ValueError("unmatched minute")
                    if key in rosters[version][name]:
                        writer.writerow(row)
        work = Path(root)/"place-hour"
        work.mkdir()
        try:
            os.chdir(work)
            yield
        finally:
            os.chdir(previous)


EXPECTED = {
    "whole": ((.052,-.041,.150,194),(.005,-.049,.116,81)),
    "loud": ((.035,-.236,.291,125),(.035,-.131,.299,44)),
    "first": ((.052,-.086,.188,179),(.014,-.066,.146,69)),
    "second": ((.034,-.098,.177,181),(.016,-.066,.154,71)),
}
BLAKE = {"whole": (835,.186,54407,.006), "loud": (560,.239,22441,.013),
         "first": (230,.211,17505,.008), "second": (245,.197,16980,.006)}


def run():
    pin(PROGRAM/"elsewhere.py","d78d74e97879b2a5f2714a02b64b4c919eef5997")
    pin(PROGRAM/"years.py","742d8728ae5fbb50f3751a652d58f4a56cc03828")
    pin(PROGRAM/"recount-years.py","a931c12d75048c08e24eff2efbe662d6713f7f56")
    pin(DATA/"halved.csv.gz","ed516558fd9fb487f640d1f6646babd63d5e1de0")
    pin(DATA/"days.csv","698ce6ac0de18ebeb286bd3fb751ee0cd8926b90")
    import elsewhere as e
    if e.AS_SCORED:
        raise ValueError("use the corrected deployment labels")
    files = list(e.NORTH)+["BLE2017-501","BLE2018-508","BLE2018-384","BLE2019-705"]
    masks = subsets()
    results = {}
    print("screen test tracks pairs encounters effective score low high near cutoff verdict")
    for version in masks:
        with inputs(version,masks,files):
            d = e.Data()
            with contextlib.redirect_stdout(io.StringIO()) as capture:
                runpy.run_path(str(PROGRAM/"recount-years.py"))
            blake = capture.getvalue().splitlines()[1:3]
        for j, (_, places, how) in enumerate(e.VOTES):
            k = d.pairs(places, how)
            tracks = int(np.isin(d.place, list(places)).sum())
            pairs = int(k.sum())//2
            o = e.interval(*d.sums(d.s,k), np.random.default_rng(20261226))
            val, low, high, encounters, effective = o
            near = d.near(d.s,places)
            limit = min(.125,near/2)
            print(version, "AB"[j], tracks, pairs, encounters, f"{effective:.2f}",
                  *(f"{v:+.8f}" for v in (val,low,high,near,limit)), e.verdict(o,near))
            expected = EXPECTED[version][j]
            if tuple(round(float(x),3) for x in o[:3])+(encounters,) != expected:
                raise ValueError("planned table differs")
            if j == 1:
                ref = verify.check(version)
                if ref[:3] != (tracks,pairs,encounters) or max(abs(ref[3]-val),abs(ref[4]-near)) > 1e-8:
                    raise ValueError("independent Hatteras audit")
                results[version] = (val, high)
        nums = []
        for line in blake:
            left, right = line.split("pairs:")
            nums.extend([int(left.split()[-1]), float(right.split()[0])])
        if tuple(nums) != BLAKE[version]:
            raise ValueError("secondary Blake comparison")
        print("Blake supplementary", version, *nums)
    print("Hatteras change in score, change in upper tail, upper if only score changed, upper if only tail changed")
    base, upper = results["whole"]
    for name in list(results)[1:]:
        score, high = results[name]
        point = score-base
        spread = (high-score)-(upper-base)
        print(name, *(f"{x:+.8f}" for x in (point,spread,upper+point,upper+spread)))
    print("all reported rounded values and independent Hatteras points, pairs, counts and controls agree")


if __name__ == "__main__":
    run()
