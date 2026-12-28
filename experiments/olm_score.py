"""OLM. Compare measured older neighbour state with own and context substitutes."""
from collections import defaultdict
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from bpf_score import date, blocks, columns, nums
from bpf_audio import save
from pbr_links import read_seal
from pbr_score import bpf, read_links, measure
from olm_verify import check_pair
from olm_forecast import make

PRED = "74cb4665cf5504a4d09e7e6e275fa6bf3bd18e47959796204178979b60172504"


def summarize(name, pred, y, rival="S", pooled=False):
    keep = [q for q in sorted(y) if rival in pred[q]]
    if not keep:
        print(name, "no outcomes")
        return None
    days = defaultdict(list)
    for q in keep:
        days[date(q[0])].append(tuple((pred[q][k]-y[q])**2 for k in ("M", rival, "S", "H", "F")))
    daily = {d: columns(rows) for d, rows in sorted(days.items())}
    ids, grouped = blocks(), defaultdict(list)
    for d, row in daily.items():
        grouped[ids[d]].append(row)
    equal = columns(daily.values())
    for i, k in enumerate((rival, "S", "H", "F"), 1):
        pair = check_pair([(date(q[0]), y[q], pred[q][k], pred[q]["M"]) for q in keep])
        assert pair == (equal[i]-equal[0], equal[i], equal[0])
    m, r, s, h, f = columns([columns(x) for x in grouped.values()]) if pooled else equal
    assert h-m == (h-s)+(s-m)
    pct = f"{float(100*(r-m)/r):.6f}" if r else "undefined"
    print(name, rival, len(keep), len({q[0] for q in keep}), len(days), len(grouped),
          nums([m, r, r-m]), pct, nums([s-m, h-s, h-m]))
    return daily


def primary(cases, pred, target, *args):
    y = bpf(cases, *args)
    assert len(y) == 232
    daily = summarize("all", pred, y)
    m, _, _, _, f = columns(daily.values())
    assert nums([f, m]) == "0.148093031 0.149137522"
    print("Verified F M", nums([f, m]))
    print("Date S-M")
    for d, (m, s, *_) in daily.items():
        print(d, nums([s-m]))
    z = np.array(list(daily.values()), float)
    wins = np.sign(z[:, 1]-z[:, 0])
    print("Dates positive tied negative", *(int((wins == k).sum()) for k in (1, 0, -1)))
    leave = z.sum(axis=0)-z
    ix = np.random.default_rng(178973).integers(len(z), size=(20000, len(z)))
    boot = z[ix].mean(axis=1)
    assert np.all(leave[:, 1] > 0) and np.all(boot[:, 1] > 0)
    pct = 100*(1-leave[:, 0]/leave[:, 1])
    print("Date deletion percent range", nums([pct.min(), pct.max()]))
    print("Paired date S-M interval", nums(np.percentile(boot[:, 1]-boot[:, 0], [2.5, 97.5])))
    print("Paired date percent interval", nums(np.percentile(100*(1-boot[:, 0]/boot[:, 1]), [2.5, 97.5])))
    save(target, [[q, str(y[q])] for q in sorted(y)])
    print("Linked label SHA256", sha256(target.read_bytes()).hexdigest())


def challenge(cases, pred, target, assignments):
    pin, = [l.split()[-1] for l in (ROOT/"olm-primary.txt").read_text().splitlines()
            if l.startswith("Linked label SHA256 ")]
    raw = target.read_bytes()
    assert sha256(raw).hexdigest() == pin
    y = {tuple(q): Q(v) for q, v in json.loads(raw)}
    links, _ = read_links(assignments, cases)
    alt = measure("base", links["base", 0])
    common = y.keys() & alt.keys()
    assert (len(y), len(alt), len(common)) == (232, 117, 108)
    summarize("second", pred, alt)
    for label, data in (("BPF", y), ("second", alt)):
        summarize("common-"+label, pred, {q: data[q] for q in common})
    summarize("same-single", pred, {q: v for q, v in y.items() if cases[q]["single"]})
    summarize("omit-May-03", pred, {q: v for q, v in y.items() if date(q[0]) != "20200503"})
    summarize("equal-blocks", pred, y, pooled=True)
    for label, data in (("BPF", y), ("second", alt)):
        for k in ("C", "D"):
            summarize("context-"+label, pred, data, k)


def main(mode, seal, fixed, *other):
    cases = read_seal(seal)
    raw = fixed.read_bytes()
    assert sha256(raw).hexdigest() == PRED
    data = json.loads(raw)
    assert data == json.loads(json.dumps(make(cases)))
    pred = {tuple(q): {k: Q(v) for k, v in z.items()} for q, z in data}
    assert pred.keys() == cases.keys()
    print("Prediction SHA256", PRED)
    print("Sample rival rows files dates blocks M rival rival-M percent S-M H-S H-M")
    {"primary": primary, "challenge": challenge}[mode](cases, pred, *other)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main(sys.argv[1], *(Path(p) for p in sys.argv[2:]))
