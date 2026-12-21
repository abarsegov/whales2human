"""Find the May starts at which a gap and a labelled end disagree."""
import hashlib
from pathlib import Path
import runpy
import sys


def targets(source, root):
    link = runpy.run_path(str(Path(__file__).with_name("may_origin.py")))
    m, api, iv, calls, own = link["may"](source, root)
    workbooks = m["load_s04"](root)
    prep, _ = m["prepare"](workbooks)
    info = {s["stem"]: s for s in prep}
    found = []
    for v in iv:
        if not v["event"]:
            continue
        stem, e, t = v["stem"], v["E"], v["E"] + v["L"]
        series, wearers = m["cov_rows"](info[stem])
        new = [r for r in series if e < r["first"] < t]
        seen = [(c, r["line"], k) for r in new
                for k, c in enumerate(r["times"]) if c < t]
        if not seen:
            continue
        last = max(p[0] for p in seen)
        if not 1 <= 4*(t-last) < 8 or any(1 <= 4*(t-r["last"]) < 8 for r in new):
            continue
        candidates = [p for p in seen if p[0] == last]
        if len(candidates) != 1:
            raise ValueError("Non-unique source. Report separately.")
        _, row, k = candidates[0]
        cue = next(r for r in new if r["line"] == row)
        wearer = next(r for r in info[stem]["rows"] if r["line"] == v["target"])
        assert wearer["first"] == t and wearer["focal"] == 1
        assert cue["times"][k+1] > t
        found.append((stem, cue, k, wearer))
    assert len(found) == 21
    return info, found


if __name__ == "__main__":
    info, rows = targets(*map(Path, sys.argv[1:3]))
    names = sorted({stem + ".flac" for stem, r, k, w in rows})
    Path("target-files.txt").write_text("\n".join(names)+"\n")
    for stem, r, k, w in rows:
        print(stem, r["line"], k+1, k+2, w["line"])
