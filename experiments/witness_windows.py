"""WW. Search registered onsets, without treating absent marks as silence."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
import csv
from decimal import Decimal
from hashlib import sha1, sha256
from pathlib import Path
import re
import runpy
import sys

U = 1_000_000


def time(s):
    return round(Decimal(s)*U)


def table(path, digest=None):
    if digest:
        assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding='utf-8-sig', newline='') as h:
        return list(csv.DictReader(h))


def inputs(root, old):
    s01 = table(old, '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
    s19 = table(root/'S19A'/'dswp-2014-2016-retagged-maor-2025.csv',
                '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    limits = {'sw'+r['tag'].split('_')[1]:(time(r['on_whale_s']),time(r['off_whale_s']))
              for r in table(root/'deployments.csv')}
    on = {}
    labels = [defaultdict(list),defaultdict(list)]
    sources = [defaultdict(set),defaultdict(set)]
    for k, panel in enumerate((s01, s19)):
        for r in panel:
            tag = r['REC'][:6]
            t = time(r['TsTo'])
            if k:
                assert r['Tag']==tag
                if tag[2:5] in ('106','114','100'):
                    h,m,s = map(int,r['TagOnTime'].split(':'))
                    stamp = (3600*h+60*m+s)*U
                    assert on.setdefault(tag,stamp)==stamp
            sources[k][tag].add(t)
            label = (int(float(r['Focal'])) if r['Focal'] else None) if k else int(float(r['Whale'])==1)
            labels[k][r['REC'],t].append(label)
    return sources, labels, on, limits


def probe(rows, sources, limits, labels, idx):
    tags = {r[0] for r in rows}
    # Report exact common REC, onset and non-ambiguous labels on this panel.
    a, b = labels
    matched = [key for key in a.keys() & b.keys() if key[0][:6] in tags
               and len(a[key]) == len(b[key]) == 1 and b[key][0] is not None]
    print('unique REC and time, label1 vs Focal differences',len(matched),sum(a[k]!=b[k] for k in matched))
    old = sources[0]
    covered = {i for i,(tag,t,_) in enumerate(rows) if tag in old}
    print('S01 covered tags and negative issues',len(tags & set(old)),len(covered))
    one = {(rec[:6],t) for (rec,t),v in a.items() if 1 in v}
    anyold, extra, first, firstextra = set(),set(),set(),set()
    for i,(tag,t,_) in enumerate(rows):
        low,high = limits[tag]
        for x in old.get(tag,()):
            if low <= x <= high and t < x <= t+U:
                anyold.add(i)
                if (tag,x) in one:
                    first.add(i)
                if all(abs(y-x)>1000 for y in sources[1][tag]):
                    extra.add(i)
                    if (tag,x) in one:
                        firstextra.add(i)
    print('issues any S01, S01 only >1ms, label1, label1 only >1ms',
          *map(len,(anyold, extra, first, firstextra)))
    tag,t,_ = rows[idx]
    assert tag=='sw106b'
    print('critical issue',tag,'same tag hits any, extra, label1',idx in anyold,idx in extra,idx in first)
    print('critical nearest S01 onset outside or inside window, s',
          '%.6f' % (min(max(t+1-x,0,x-t-U) for x in old[tag])/U))
    return anyold, extra


def spans(on, clocks):
    # Validate the version of the published photo residuals used in the plan.
    raw = clocks.read_bytes().replace(b'\r\n',b'\n')
    assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest() == '6d5cf9545961cdf919d4ffa8c212c0b550ec31f1'
    base = {}
    for txt in raw.decode().splitlines():
        fields = txt.split()
        if len(fields)>1 and fields[1] in on:
            residual = [int(x)*U for x in re.findall(r'[+-]\d+',txt.split('against')[-1])]
            start = on[fields[1]]
            base[fields[1]] = (start-max(residual),start-min(residual))
    assert set(base) == set(on) and len(base)==6
    for k,t in zip('abc', ('0','1224.22','2466.84')):
        base['sw078'+k] = (time(t),time(t))
    return base


def search(rows, clock, limits, sources, idx, extra, strict, verbose):
    merged = {tag: sorted(sources[0].get(tag,set()) | sources[1].get(tag,set())) for tag in clock}
    exposure, listed = set(), set()
    band = (5+extra)*U
    details = defaultdict(lambda: [0,0,0])
    for i,(tag,t,_) in enumerate(rows):
        if tag not in clock or (strict and tag=='sw078b'):
            continue
        for other in sorted(clock):
            if other==tag or other[:5]!=tag[:5] or (strict and other=='sw078b'):
                continue
            lo = t+1+clock[tag][0]-clock[other][1]-band
            hi = t+U+clock[tag][1]-clock[other][0]+band
            x,y = limits[other]
            seq = merged[other]
            a,b = max(x,lo),min(y,hi)
            inside = a<=b
            match = inside and bisect_right(seq,b)>bisect_left(seq,a)
            stat = details[tag,other]
            stat[0] += 1
            stat[1] += int(inside)
            stat[2] += int(match)
            if inside:
                exposure.add(i)
            if match:
                listed.add(i)
            if i==idx and not strict:
                def nearest(s):
                    return min((max(lo-u,u-hi,0) for u in s), default=float('inf'))/U
                print('critical peer, additional padding, side of deployment', other, extra,
                      'before' if hi<x else 'after' if lo>y else 'inside')
                print('distance s to attachment, attached mark, any mark, off-tag mark',
                      *('%.6f' % z for z in (max(0,x-hi,lo-y)/U, nearest(u for u in seq if x<=u<=y),
                                             nearest(seq),nearest(u for u in seq if not x<=u<=y))))
    if verbose:
        print('target, other, possible issues, intersecting attachment, listed start')
        for k, v in sorted(details.items()):
            print(*k, *v)
    print('extra s, strict, exposed windows, with start, critical present',
          extra, strict, len(exposure),len(listed),idx in listed)
    return exposure,listed


def run(rows,gain,sources,on,limits,clocks,idx,same,extras,step):
    clock = spans(on,clocks)
    tests = {}
    for extra,strict in ((0,False),(60,False),(0,True)):
        _,tests[extra,strict] = search(rows,clock,limits,sources,idx,extra,strict,extra==0 and not strict)
    assert tests[0,True] <= tests[0,False] <= tests[60,False]
    if step=='all':
        bound(rows,gain,tests,same,extras)
    else:
        assert step=='clock'


def bound(rows,gain,tests,same,extras):
    print('additional padding, strict, S01 scope, both, either, low, high, sign change possible, +.005 possible')
    for (extra,strict),peer in tests.items():
        for name, matches in (('extra',extras),('any',same)):
            issues = matches | peer
            shifts = [rows[i][2] for i in sorted(issues)]
            low = gain + sum(x for x in shifts if x<0)
            high = gain + sum(x for x in shifts if x>0)
            print(extra,strict,name,len(matches & peer),len(issues),
                  '%.10f %.10f' % (low, high), low<=0, high>=.005)


def main():
    step = sys.argv[1]
    root, frfile, srfile, pins, old, clocks, *dirs = map(Path,sys.argv[2:])
    fr = runpy.run_path(str(frfile))
    sr = runpy.run_path(str(srfile))
    rows, gain, _ = sr['locked'](fr,root)
    depth = sr['sensor']({v[0] for v in rows},pins,dirs)
    pat = sr['candidates'](rows,depth,'two')
    (idx,), = [v for v in pat if gain+sum(rows[i][2] for i in v)<=0]
    assert len(rows)==575 and len(pat)==16
    print('one-mark gain %.10f' % (gain+rows[idx][2]))
    sources, labels, on, limits = inputs(root,old)
    same, extras = probe(rows, sources, limits, labels, idx)
    if step!='same':
        run(rows, gain, sources, on, limits, clocks, idx, same, extras, step)


if __name__ == '__main__':
    main()
