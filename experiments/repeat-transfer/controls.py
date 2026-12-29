"""Rescreen every possible target and integrate over legal run rotations."""
from collections import Counter
from itertools import groupby, product
from pathlib import Path
import sys
import numpy as np
from inputs import load_data, roster, PAIRS


def generate(tags,rows,stats):
    # Work one direction at a time. Derive the full set that could
    # conceivably qualify before looking at the two preceding A flags.
    a,b = tags[rows[0].a],tags[rows[0].b]
    gate = {}
    for i,t in enumerate(b.t):
        if i < 5 or not b.base[i-5:i+1].all() or b.z[i] < 20:
            continue
        if not np.isfinite(b.mark[i-5:i+1]).all() or b.mark[i-3:i].any():
            continue
        j = int((t-900-a.t[0])//600)
        if j<4 or j+1>=len(a.t) or not a.base[j-4:j+1].all():
            continue
        pieces = (b.z[i-5:i+1],b.stroke[i-5:i],a.z[j-4:j+2],
                  a.stroke[j-4:j+1],a.mark[j-4:j+1])
        if all(np.isfinite(arr).all() for arr in pieces):
            gate[j] = (a.row[j],b.row[i])
    js = np.array(sorted(gate),dtype=int)
    mask = lambda v: (v[js-1]+v[js-2])>0
    original = mask(a.mark)
    active = js[original]
    assert [gate[j] for j in active] == [(r.ra,r.rb) for r in rows]
    owner,choices,initial = {},{},{}
    for _,group in groupby(enumerate(active),lambda p:p[1]-p[0]):
        ix = [idx for _,idx in group]
        s = ix[0]
        bits = a.mark[ix]
        keep = []
        stats["runs"] += 1
        stats["mixed"] += int(len(set(bits))>1)
        for h in range(len(ix)):
            changed = a.mark.copy()
            changed[ix] = np.roll(bits,-h)
            stats["changed"] += int(not np.array_equal(changed[ix],bits))
            if np.array_equal(mask(changed),original):
                keep.append(tuple(map(int,changed[ix])))
            else:
                stats["rejected"] += 1
        choices[s] = keep
        for j in ix:
            owner[j], initial[j] = s,float(bits.mean())
    assert all(len({owner[v] for v in (j-2,j-1) if v in owner}) <= 1 for j in js)
    for row,j in zip(rows,active):
        indices = range(j-4,j+1)
        runs = sorted({owner[v] for v in indices if v in owner})
        options = []
        for group in product(*(choices[r] for r in runs)):
            picked = dict(zip(runs,group))
            bits = tuple(picked[owner[v]][v-owner[v]] if v in owner else int(a.mark[v])
                         for v in indices)
            assert bits[2] or bits[3]
            options.append(bits)
        assert options[0] == (*row.both[-6:-2],row.x)
        stats["movable starts"] += int(row.y and len({seq[-1] for seq in options})>1)
        yield row,initial[j],options


def prepare(tags,test,primary):
    stats,sets = Counter(),{}
    for g,batch in test.items():
        sets[g] = []
        for a in PAIRS[g]:
            rows = [r for r in batch if r.a==a]
            if rows:
                sets[g].extend(generate(tags,rows,stats))
        assert len(sets[g])==len(batch)
    print("controls",dict(stats))
    if primary:
        assert [stats[k] for k in ("runs","mixed","changed","rejected","movable starts")] == [113,52,204,46,24]
    return sets


if __name__ == "__main__":
    _,raw,tags = load_data(Path(sys.argv[1]))
    prepare(tags,roster(tags,True),True)
