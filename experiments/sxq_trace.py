"""Independent accounting of why no prediction could be issued, using prefixes only."""
from collections import Counter
import csv
import json
from pathlib import Path
import sys


def account(audit, folder):
    counts = Counter()
    print("File issue old-index new-index shared old-size new-size old-rate current-rate previous-rate")
    with audit.open(newline="") as fp:
        for r in csv.DictReader(fp):
            f = r["recording"]
            for t in (240, 300, 360):
                if int(r["native_frames"]) < (t+120)*8000:
                    continue
                counts["issues"] += 1
                old, new = [json.loads((folder/f"{f}.{u}.json").read_bytes())["tracks"]
                            for u in (t-120, t)]
                counts["old"] += len(old)
                counts["current"] += len(new)
                counts["with_current"] += bool(new)
                counts["with_multiple_current"] += len(new) > 1
                candidates = []
                for i, x in enumerate(old):
                    a = set(x["ids"])
                    assert max(a) < (t-126)*16000
                    for j, y in enumerate(new):
                        b = {n for n in y["ids"] if n < (t-126)*16000}
                        k = len(a.intersection(b))
                        if k >= 30 and k/len(a) >= .6 and k/len(b) >= .6:
                            candidates.append((i, j, k, len(a), len(b)))
                for i, j, k, na, nb in candidates:
                    if sum(u == i or v == j for u, v, *_ in candidates) != 1:
                        continue
                    flags = ("v" in old[i], "v" in new[j], "previous" in new[j])
                    counts["linked"] += 1
                    counts["complete"] += all(flags)
                    print(f, t, i, j, k, na, nb, *map(int, flags))
    for key in ("issues", "old", "current", "with_current", "with_multiple_current", "linked", "complete"):
        print(key, counts[key])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    account(*map(Path, sys.argv[1:]))
