"""SXR-04. Measure the later movement only behind a sealed decision digest."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from bpf_audio import FS, checks, indices, load, save, read_prefix
from bpf_forecast import match, overlaps
from bpf_verify import links
from sxr_audio import settings, depth, detect, screened, schedule
from sxr_input import verified, date
from sxr_forecast import read_audit

LOCK = "692699338f3e30a007fc594e97aa1c1e6e0615c33c7fbc5e03e6ae0e6d33ff89"


def decisions(seal):
    raw = seal.read_bytes()
    assert sha256(raw).hexdigest() == LOCK
    calls = defaultdict(list)
    for r in json.loads(raw):
        calls[r["key"][0]].append(r)
    return calls


def outcome(x, t, distance, bottom):
    def frozen(a):
        return np.full(np.shape(a), distance, dtype=float)
    u = checks.move(x, bottom, t+6, t+120, frozen)[0]
    return f"{u:.4f}" if np.isfinite(u) else None


def measure(f, records, n, folder, audio, cache, calls):
    path = verified(records, f, audio, cache)
    assert records[f][3] == n
    fit = settings(records[f][1])
    data = read_prefix(path, n)
    d, seconds = detect(data)
    del data
    full = screened(d, seconds, fit)
    b = [indices(x) for x in full]
    results = []
    for t in schedule(n):
        rows = [r for r in calls if r["key"][2] == t]
        if not rows:
            continue
        a = [x["ids"] for x in load(folder, f, t)["tracks"]]
        end = (t-6)*FS
        chosen, ambiguous = match(a, b, end)
        tight = links(a, b, end, 80)
        for r in rows:
            i = r["key"][1]
            j = chosen.get(i)
            status, y, close = "unlinked", None, False
            if j is not None:
                shared, size = overlaps(a[i], b[j], end)
                close = 5*shared >= 4*size
                assert close == (tight.get(i) == j)
                y = outcome(full[j], t, r["range_m"], depth(fit))
                status = "scored" if y is not None else "no-slope"
            elif i in ambiguous:
                status = "ambiguous"
            results.append(dict(key=r["key"], j=j, strong=close, status=status, y=y))
    assert len(results) == len(calls)
    return dict(digest=sha256(d.tobytes()).hexdigest(), tracks=len(full), result=results)


def extract(cal, audit, seal, folder, audio, cache, dest, part, count):
    data, frames = read_audit(cal, audit)
    cases = decisions(seal)
    i, step = int(str(part)), int(str(count))
    assert 0 <= i < step and cases.keys() <= frames.keys()
    dest.mkdir(exist_ok=True)
    names = sorted(cases)[i::step]
    for f in names:
        record = measure(f, data, frames[f], folder, audio, cache, cases[f])
        save(dest/(f+".json"), record)
    print("Measured files", len(names), "partition", i)


def collect(seal, folder, dest):
    cases = decisions(seal)
    digest, statuses, scored = sha256(), Counter(), []
    for f in sorted(cases):
        raw = (folder/(f+".json")).read_bytes()
        digest.update(raw)
        r = json.loads(raw)
        outcomes = {tuple(z["key"]): z for z in r["result"]}
        assert len(outcomes) == len(r["result"]) == len(cases[f])
        used = set()
        for c in cases[f]:
            k = tuple(c["key"])
            z = outcomes[k]
            statuses[z["status"]] += 1
            if z["j"] is not None:
                u = z["j"], k[2]
                assert u not in used
                used.add(u)
            if z["y"] is not None:
                assert z["status"] == "scored"
                scored.append(dict(key=k, y=z["y"], strong=z["strong"], single=c["single"],
                                   predicted=c["predicted"]))
    print("Forecast SHA256", LOCK)
    print("Independent full file detection and measurement SHA256", digest.hexdigest())
    print("Decisions", sum(statuses.values()))
    for k in ("unlinked", "ambiguous", "no-slope", "scored"):
        print(k, statuses[k])
    print("Files and dates scored", len({r["key"][0] for r in scored}),
          len({date(r["key"][0]) for r in scored}))
    print("Strong links, same singleton", sum(r["strong"] for r in scored),
          sum(r["single"] for r in scored))
    save(dest, scored)
    print("Scored SHA256", sha256(dest.read_bytes()).hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    {"extract": extract, "collect": collect}[sys.argv[1]](*(Path(x) for x in sys.argv[2:]))
