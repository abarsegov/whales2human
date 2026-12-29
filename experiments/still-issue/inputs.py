"""Pinned files, times and screen shared by the reference and issuance audits."""
import csv
import hashlib
import math
import sys
from collections import defaultdict
from pathlib import Path
from typing import NamedTuple

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import s06

RET = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DAMAGE = "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494"
PINS = {
    "sw14_106aprh10.mat": "22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c",
    "sw14_106bprh10.mat": "88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae",
    "sw14_114aprh10.mat": "f01720a148eed19fbffafa9a29f5d683de84a584b377b4bb96771f73d7bb6d51",
    "sw14_114bprh10.mat": "f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6",
    "sw14_119aprh10.mat": "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48",
    "sw14_119bprh10.mat": "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e",
    "sw15_061bprh10.mat": "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861",
    "sw15_078aprh10.mat": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
    "sw15_078bprh10.mat": "d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef",
    "sw15_078cprh10.mat": "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
    "sw15_085aprh10.mat": "4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc",
    "sw15_090aprh10.mat": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "sw15_090bprh10.mat": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "sw15_091aprh10.mat": "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "sw15_091bprh10.mat": "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
    "sw15_097aprh10.mat": "10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5",
    "sw15_100aprh10.mat": "7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792",
    "sw15_100bprh10.mat": "4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b",
    "sw16_103aprh10.mat": "5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d",
    "sw16_115bprh10.mat": "e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274",
    "sw16_133aprh10.mat": "06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261",
    "sw16_134aprh13.mat": "c325460e2ad22bbdc32c7c736cf769d5f2fdedbf7959d04efdc71ea652349ed6",
}


def checked(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError("unexpected digest " + path.name)
    return path


class Cue(NamedTuple):
    uid: int
    start: float
    end: float
    other: bool


def data(args):
    ret, damage, *folders = map(Path, args)
    tags = {"sw" + name[5:9]: name for name in PINS}
    assert len(tags) == 22
    paths = {tag: checked(next(d / name for d in folders if (d / name).is_file()), PINS[name])
             for tag, name in tags.items()}
    with checked(damage, DAMAGE).open(encoding="utf-8-sig", newline="") as f:
        bad = {int(r["line"]) for r in csv.DictReader(f)}
        assert len(bad) == 76
    dates = {}
    with (ROOT / "tools" / "encounters.csv").open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            for v in r["views"].split():
                if v.startswith("S19A:") and "sw" + v[5:] in tags:
                    tag = "sw" + v[5:]
                    assert dates.setdefault(tag, r["date"]) == r["date"]
    assert dates.keys() == tags.keys() and len(set(dates.values())) == 14
    rows = defaultdict(list)
    with checked(ret, RET).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for i, r in enumerate(reader, 2):
            assert i == reader.line_num
            tag = r["Tag"]
            if tag not in tags:
                assert tag == "sw133b"
                continue
            a = float(r["TsTo"])
            b = a + float(r["Duration"])
            assert math.isfinite(a) and math.isfinite(b) and b >= a
            other = r["Focal"] in ("0", "0.0") and int(float(r["nClicks"])) >= 3
            rows[tag].append(Cue(i, a, b, other))
    assert rows.keys() == tags.keys()
    return paths, dates, rows, bad


def pressure(path):
    m = s06.loadmat(path, repair=("faults", "end", "compass"))
    p = np.asarray(m["p"], float).ravel()
    fs = float(np.asarray(m["fs"]).ravel()[0])
    return p, fs, float(s06.END.get(s06.tag_of(path), len(p) / fs))


def off(tag, t):
    return tag == "sw106a" and t > 30625


def screen(record, t, *, future=False):
    """Class and whether including the last sample also passes the range test."""
    p, fs, end = record
    stop = t + 30 if future else t
    if t - 30 < 0 or stop > end:
        return "uncovered", False

    def sample(u):
        k = math.floor(u * fs)
        return float(p[k]) if 0 <= k < len(p) else math.nan

    lo = math.ceil(t - 30 - 1e-12)
    hi = math.floor(stop + 1e-12) if future else math.floor(t)
    grid = [sample(u) for u in range(lo, hi + 1)]
    if not grid or not all(map(math.isfinite, grid)):
        return "uncovered", False
    d = sample(t)
    if not (10 <= d <= 400 and min(grid) >= 10 and max(grid) <= 400):
        return "band", False
    past = grid[:math.floor(t + 1e-12) - lo + 1] if future else grid
    a, b = min(past), max(past)
    if b - a > 2:
        return "moved", False
    return "pass", max(b, d) - min(a, d) <= 2
