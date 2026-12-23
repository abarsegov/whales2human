"""TA-02. python -IB tempo_copy_control.py S01_CSV S19A_CSV"""
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import hadamard

sys.path.insert(0,str(Path(__file__).resolve().parent))
from tempo_pair_weights import select,members,REF


def origins(seq,source,pad):
    senders = sorted((r for r in seq if r.caller==source),key=lambda r:(r.start,r.line))
    owner = {r.line:r.line for r in seq}
    for r in seq:
        if r.caller==source:
            continue
        for a in reversed(senders):
            if 0<r.start-a.start<=5 and a.start+sum(a.gaps)+pad<r.start:
                owner[r.line] = a.line
                break
    return owner


@lru_cache(maxsize=None)
def matrix(order):
    # Drop the constant column so every choice is balanced.
    return hadamard(order,dtype=np.int8).T[1:]


def recompute(seq,focal,source,pad):
    # Use actual sign patterns and a forward pass over available donors.
    # This visits every original partner in the episode for each focal call.
    n = len(seq)
    patterns = matrix(1<<n.bit_length())
    marks = {}
    completed = []
    for i,r in enumerate(sorted(seq,key=lambda x:(x.start,x.line))):
        marks[r.line] = patterns[i]
        if r.caller==source:
            completed.append(r)
        else:
            for q in completed:
                if r.start-q.start<=5 and q.start+sum(q.gaps)+pad<r.start:
                    marks[r.line] = marks[q.line]
    out = []
    for r in focal:
        values = [[],[]]
        for a in seq:
            if a.caller==r.caller or not 0<abs(r.start-a.start)<=5:
                continue
            d = np.abs(marks[r.line]-marks[a.line]).mean()
            values[int(a.start>r.start)].append(d)
        out.append([np.mean(v) for v in values])
    return np.array(out)


def parts(owner,idx,others):
    # A copied row and its donor are direct. A second receiver of
    # that same mark can make a common-origin pair without a direct link.
    direct,shared = 0,0
    for j in others:
        if owner[j]==owner[idx]:
            if owner[j] in (idx,j):
                direct += 1
            else:
                shared += 1
    return np.array([direct,shared])/len(others)


def analyze(name,rows,delay):
    days,past,future = members(rows)
    assert sum(map(len,days.values()))==REF[name][2]
    episodes = defaultdict(list)
    for r in rows.values():
        episodes[r.episode].append(r)
    daily = defaultdict(list)
    eligible = {i for ids in days.values() for i in ids}
    tested,comparisons,copies,total = 0,0,0.,0
    for seq in episodes.values():
        focus = [r for r in seq if r.line in eligible]
        if not focus:
            continue
        day = focus[0].day
        assert all(r.day==day for r in seq)
        labels = sorted({r.caller for r in seq})
        total += len(seq)
        null = recompute(seq,focus,None,delay)
        assert np.all(null==1.)
        effects = []
        for label in labels:
            owner = origins(seq,label,delay)
            assert all(rows[r].caller==label for i,r in owner.items() if i!=r)
            copies += sum(i!=r for i,r in owner.items())/len(labels)
            v = np.array([[*parts(owner,r.line,past[r.line]),*parts(owner,r.line,future[r.line]),
                           int(owner[r.line]!=r.line)] for r in focus])
            independent = recompute(seq,focus,label,delay)
            np.testing.assert_allclose(1-independent,v[:,:4].reshape(-1,2,2).sum(2),
                                       atol=1e-14,rtol=0)
            effects.append(v)
            tested += 1
            comparisons += 2*len(focus)
        daily[day].extend(np.mean(effects,axis=0))
    print('check',name,delay,'source choices, focal sides, expected copies / rows in used episodes',
          tested,comparisons,f'{copies:.3f}',total)
    assert set(daily)==set(days)
    assert all(len(daily[d])==len(days[d]) for d in daily)
    return {k:np.mean(v,axis=0) for k,v in daily.items()}


def average(daily):
    a,b,c,d,copy = np.mean(list(daily.values()),axis=0)
    p,f = a+b,c+d
    return np.array([p,f,f/p if p else np.nan,p-f,a,c,b,d,copy])


def show(name,delay,daily):
    values = average(daily)
    print('control',name,delay,*(f'{v:+.8f}' for v in values))
    omit = []
    for day,parts in sorted(daily.items()):
        print('day',name,delay,day,*(f'{v:.8f}' for v in parts))
        results = average({k:v for k,v in daily.items() if k!=day})
        omit.append((results[2],day))
    print('omit',name,delay,'F/P',*min(omit),*max(omit))
    return values[0]>=.10,.75<=values[2]<=1.25


def main(a,b):
    data = {k:select(Path(f),k) for k,f in zip(REF,[a,b],strict=True)}
    print('control columns source delay past_drop future_drop F/P future_minus_past_distance',
          'past_direct future_direct past_shared future_shared focal_copied')
    print('day columns source delay day past_direct past_shared future_direct future_shared focal_copied')
    for d in (0.,.2):
        choices = [show(k,d,analyze(k,v,d)) for k,v in data.items()]
        supported = all(x for x,y in choices)
        criterion = all(y for x,y in choices)
        print('decision',d,'support',supported,'criterion',criterion,
              'insufficient' if not supported else ('retained' if criterion else 'failed'))


if __name__=='__main__':
    main(*sys.argv[1:])
