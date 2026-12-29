"""Rebuild the published conditional sample before making all-issue forecasts."""
from collections import Counter, defaultdict
from hashlib import sha256
import math
from pathlib import Path
import sys

import numpy as np
import fl69_logit

SRC = Path(__file__).resolve().parents[1] / "bout_opening_repeat.py"
assert sha256(SRC.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == (
    "609ed93ef87585e2f5b5b3731d66195aeda0ca96d050c4bd63f1131054d993c7")
sys.path.insert(0, str(SRC.parent))
import bout_opening_repeat as ref


def predict(x, y, dates, train, test, verify=True):
    if len(set(y[train])) < 2:
        raise ValueError("one class in training")
    args = (x[train], y[train], dates[train], x[test])
    pred, _ = ref.predict(*args)
    if verify:
        check = fl69_logit.predict(*args)
        assert np.max(abs(pred - check)) <= 2e-8
    return pred


def mean_by_date(dates, err):
    return np.mean([err[dates == d].mean(axis=0) for d in sorted(set(dates))], axis=0)


def groups(paths):
    # Components connect dates via known wearers, including unscored tags.
    calls, day = ref.calls(paths)
    who = defaultdict(set)
    for r in ref.read(paths[0], ref.DIGESTS[0]):
        name = r["Name"].strip()
        if name not in ("", "UNID"):
            who[name].add(day[r["Tag"]])
    blocks = {d: d for d in day.values()}
    for v in who.values():
        ids = {blocks[d] for d in v}
        blocks = {d: min(ids) if g in ids else g for d, g in blocks.items()}
    last = defaultdict(lambda: -math.inf)
    starts = {}
    for c in calls:
        last[c.tag, c.rec] = max(last[c.tag, c.rec], c.start)
        starts[c.row] = c.start
    return blocks, last, starts


def sample(paths, show=False):
    issues, _, _, total, disputed = ref.extract(paths)
    assert (total, disputed, len(issues)) == (3933, 109, 486)
    assert sum(i["target"] is not None for i in issues) == 349
    blocks, last, starts = groups(paths)
    prior = {}
    rows = []
    for r in issues:
        key = r["key"]
        a = prior.get(key)
        prior[key] = r
        if a is None:
            continue
        assert a["at"] < r["at"]
        inputs = r["x"] + a["x"][:4] + [math.log1p(r["at"] - a["at"])]
        assert len(inputs) == 22
        rows.append(dict(day=r["day"], group=blocks[r["day"]], episode=key[:3],
                         target=r["target"], reason=r["unknown"],
                         x=inputs + [r["repeat"], a["repeat"]],
                         coverage=last[key[:2]] >= r["at"] + 4 - ref.EPS,
                         pre=key[0] != "sw106a" or max(starts[r["cue"]], starts[a["cue"]]) < 30625))
    d = np.array([r["day"] for r in rows])
    x = np.array([r["x"] for r in rows], float)
    c = np.array([r["target"] is not None for r in rows])
    z = np.array([r["target"] == 1 for r in rows], int)
    assert (len(rows), sum(c), sum(z), len(set(d[c]))) == (370, 263, 122, 12)
    predictions = []
    for design in (x[:, :22], x[:, :23], x[:, list(range(22))+[23]], x):
        out = np.full(len(d), np.nan)
        for day in sorted(set(d[c])):
            test = (d == day) & c
            out[test] = predict(design, z, d, c & ~test, test)
        predictions.append(out)
    scores = mean_by_date(d[c], (np.stack(predictions, axis=1)[c] - z[c, None])**2)
    if show:
        print("issued", len(issues), "known", 349, "with prior", len(rows),
              "known with prior", sum(c), "B", sum(z))
        print("reference history current earlier both", *(f"{s:.9f}" for s in scores))
        print("duplicated solves", len(predictions)*sum(c), "agreement within 2e-8")
        print("unresolved with prior", sorted(Counter(r["reason"] for r in rows if r["target"] is None).items()))
    assert np.allclose(scores, [.14016028, .13639231, .13788227, .13101767], rtol=0, atol=1e-7)
    return rows, d, x, c, z


if __name__ == "__main__":
    sample(sys.argv[1:], True)
