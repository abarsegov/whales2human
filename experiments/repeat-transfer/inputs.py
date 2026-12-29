"""Use the pinned T-368 reader and screening rules, with the T-3375 index."""
from collections import Counter
from contextlib import redirect_stdout
import csv
from dataclasses import replace
import hashlib
from io import StringIO
from pathlib import Path
import runpy
import sys
import warnings

import numpy as np
import rdata

ROOT = Path(__file__).resolve().parents[1]
source = ROOT / "buzz-direction" / "score.py"
raw = source.read_bytes().replace(b"\r\n",b"\n")
assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest() == "6d9bc04164830c9bd730f7390018f0e1b0910a86"
P = runpy.run_path(str(source))
PAIRS = P["LATE"]
PRIMARY = "cab85a0f1ffbef5c60f4f590ec3af4a5283105777df430b2f1badd8386cba58f"


def screen(tags,groups):
    with redirect_stdout(StringIO()):
        return {name:P["trials"](tags,name,pair) for name,pair in groups.items()}


def load_data(folder):
    original = P["read"](folder,False)
    early = screen(original,P["EARLY"])
    train = [r for batch in early.values() for r in batch]
    assert len(train) == 494
    print("early training", {key:len(v) for key,v in early.items()}, "total",len(train))
    index = ROOT / "buzz-key" / "reference.csv"
    from_disk = index.read_bytes().replace(b"\r\n",b"\n")
    assert hashlib.sha256(from_disk).hexdigest()=="e15928740edb2c4bf55448881eb01d27ce74e74dec62c82b9da954c380af6f61"
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        late = rdata.read_rda(folder / P["FILES"][1][0])["mtab"]
    repaired = {key:replace(v,mark=v.mark.copy()) for key,v in original.items()}
    changed = Counter()
    for line in csv.DictReader(from_disk.decode("utf-8-sig").splitlines()):
        if int(line["add_starts_per_row"]) <= 0:
            continue
        tag = line["deployment"][-4:]
        rows = late.iloc[int(line["first_row"])-1:int(line["last_row"])]
        assert (rows.ind == line["deployment"]).all() and (rows.BUZZ_pres == 0).all()
        dest = repaired[tag]
        where = np.isin(dest.row,rows.index.to_numpy(int))
        assert where.sum()==len(rows) and not dest.mark[where].any()
        dest.mark[where] = 1.
        changed[tag] += len(rows)
    assert changed == {"244a":140,"255b":117}
    print("filled minutes",sorted(changed.items()))
    return train,original,repaired


def roster(tags,primary=False):
    test = screen(tags,PAIRS)
    keys = sorted((r.ra,r.rb) for group in test.values() for r in group)
    assert len(keys) == len(set(keys))
    digest = hashlib.sha256("".join(f"{a},{b}\n" for a,b in keys).encode()).hexdigest()
    print("test minutes",len(keys),"starts",sum(r.y for g in test.values() for r in g),
          "keys",digest)
    if primary:
        assert digest == PRIMARY
        assert [(len(g),sum(r.y for r in g)) for g in test.values()] == [(169,29),(71,13),(128,12),(24,6)]
        assert sum(r.x for v in test.values() for r in v)==262
        assert sum(r.x*r.y for v in test.values() for r in v)==38
    return test


if __name__ == "__main__":
    train,raw,filled = load_data(Path(sys.argv[1]))
    roster(filled,True)
    roster(raw)
