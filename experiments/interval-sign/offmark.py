"""FL124. Compare strictly withheld marks to neighboring unmarked audio."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import later
import trains
from coverage import earlier
from support import load_inputs


def centers(rows,ids):
    return {(ids[i],j):round(round(t*10**9)*60000/1e9)
            for i,r in enumerate(rows) for j,t in enumerate(r.clicks,1)}


def probe(raw,n):
    from scipy.signal import butter,sosfiltfilt,resample_poly
    y = raw[n-1200:n+1200]
    if len(y)!=2400:
        return 'edge',None
    if max(abs(raw[n-120:n+540]))>=.999:
        return 'clip',None
    h = butter(4,[2500,20500],fs=50000,output='sos',btype='bandpass')
    x = sosfiltfilt(h,resample_poly(y,50000,60000))
    sig = {w:trains.pulse(x,w) for w in trains.WIDTHS}
    if None in sig.values():
        return 'feature',None
    return 'ok',sig


def ballot(bank,t,clean,groups):
    candidates = set()
    defects = set()
    for w in trains.WIDTHS:
        for g in groups:
            if not trains.allowed(bank,t,w,g):
                defects.add('target')
            use = [r for r in clean if trains.allowed(bank,r,w,g)]
            own = [i for i in use if i[0]==t[0]]
            other = [i for i in use if i[0]!=t[0]]
            if min(len(own),len(other))<2:
                defects.add('few')
            if not defects:
                candidates.add((w,tuple(own),tuple(other)))
    if defects:
        return None,defects,set()
    values = []
    used = set()
    for w,a,b in sorted(candidates):
        used.update(a+b)
        for drop in (None,)+a+b:
            values.append(trains.score(bank,t,[j for j in a if j!=drop],
                                       [j for j in b if j!=drop],w)[2])
    return values,set(),used


def side(v):
    return 1 if min(v)>0 else -1 if max(v)<0 else 0


def build(s,clips,bad,rows,ids):
    out = []
    for name,clip in sorted(clips.items()):
        for c in s.opportunities([clip],set(),bad):
            if c.y is None:
                continue
            i,j = ids[c.b],ids[c.a]
            targets = [(i,c.k)]+[(j,k) for k in range(c.h-2,c.h+1)]
            if c.y<.6:
                targets.append((i,c.k+1))
            pre = [(i,k) for k in range(1,c.k+1)]+[(j,k) for k in range(1,c.h+1)]
            clean = [v for v in pre if v not in targets]
            out.append((name,targets,clean,pre))
    assert len(out)==12 and sum(len(t) for _,t,_,_ in out)==54
    return out


def native(items,bank,pos,refs,raw):
    keep = []
    failures = Counter()
    counts = Counter()
    agreed = Counter()
    for name,targets,clean,pre in items:
        cases = Counter()
        for t in targets:
            n = pos[t]
            v,bad,used = ballot(bank,t,clean,(9,12))
            votes,stable = trains.decide(bank,t,pre,set(targets),(9,12),True)
            assert (v is not None)==(votes not in ('few','target'))
            key = name,refs[t[0]].line,t[1]
            gap,clipped = bank[0].get(t,(0,0))
            guard = {}
            guard['absent'] = t not in bank[0]
            guard['neighbor'] = not guard['absent'] and gap<12
            guard['clip'] = bool(clipped)
            guard['few references'] = 'few' in bad
            for k,flag in guard.items():
                failures[k] += flag
            if key==('sw140b_Coda_25',14,4):
                y = raw[name][n-120:n+540]
                rail = sum(v in (-32768,32767) for v in np.rint(y*32768))
                print('B25 row 14 rank 4, guard causes',guard,'rail samples',rail,
                      'max scaled %.7f'%max(abs(y)))
            for g,u in ((12,v),(40,ballot(bank,t,clean,(40,))[0])):
                if u is None:
                    continue
                choice = side(u)
                counts[g,choice] += 1
                cases[g,'assessed'] += 1
                cases[g,'stable listed'] += choice==1
                if g==12:
                    assert choice==({'listed':1,'rival':-1}.get(votes,0) if stable else 0)
                    keep.append((key,t,clean,used,u))
                    if choice==-1:
                        print('stable rival at',key)
            if v is None:
                assert not stable
        for key,num in cases.items():
            agreed[key] += num==len(targets)
    assert counts[12,1]==7 and counts[12,-1]==1
    print('defects, may overlap',sorted(failures.items()))
    print('guard, stable side (-1 rival, 0 unstable, 1 listed), marks',sorted(counts.items()))
    print('complete cases',sorted(agreed.items()))
    return keep


def main(args):
    sys.path.extend(args[5:])
    import soundfile as sf
    s,_,_ = load_inputs(args[:3])
    root = Path(args[3])
    rows = later.sheets(root,Path(args[4]))
    clips,bad = later.convert(s,rows)
    ids,refs,_,_,_ = earlier(rows,root)
    items = build(s,clips,bad,rows,ids)
    names = {v[0] for v in items}
    bank = trains.features(rows,names,root,ids)
    raw = {n:sf.read(str(root/'S04'/(n+'.flac')))[0] for n in names}
    pos = centers(rows,ids)
    keep = native(items,bank,pos,refs,raw)
    print('guarded templates and usable marks',len(keep))
    skipped,paired = Counter(),Counter()
    wins = matched = tested = 0
    for key,t,clean,used,original in keep:
        own = side(original)
        name = key[0]
        clocks = [n for (i,j),n in pos.items() if refs[i].rec==name]
        controls = []
        for ms in (-50,-25,25,50):
            n = pos[t]+ms*60
            overlaps = abs(n-pos[t])<2400 or any(abs(n-pos[r])<2400 for r in used)
            if overlaps:
                skipped[ms,'overlap'] += 1
            if min(abs(n-x) for x in clocks)<=1200:
                skipped[ms,'marked'] += 1
                continue
            state,items2 = probe(raw[name],n)
            if state!='ok':
                skipped[ms,state] += 1
                continue
            alt = (bank[0],dict(bank[1]))
            for w,v in items2.items():
                alt[1][t,w] = v
            shuffled,fail,again = ballot(alt,t,clean,(9,12))
            assert not fail and used==again
            got = side(shuffled)
            if not overlaps:
                controls.append(shuffled)
            for group in ('relaxed',ms)+(() if overlaps else ('disjoint',)):
                paired[group,'pairs'] += 1
                paired[group,'native stable'] += own!=0
                paired[group,'off stable'] += got!=0
                paired[group,'off listed'] += got==1
                paired[group,'off same stable'] += got==own and own!=0
        if own:
            values = [min(own*v for v in z) for z in [original]+controls]
            tests = len(controls)
            matches = sum(v>0 for v in values[1:])
            better = tests>0 and values[0]>max(values[1:])
            tested += tests>0
            matched += matches>0
            wins += better
            print('stable',key,'side',own,'disjoint n, same stable, original stronger',
                  tests,matches,better,'min scores',*('%.6f'%x for x in values))
    for offset in (-50,-25,25,50,'relaxed','disjoint'):
        print('set',offset,'pairs native stable, off stable, off listed, same stable',
              *(paired[offset,k] for k in ('pairs','native stable','off stable','off listed','off same stable')))
    print('overlap flags then exclusions (independent of overlap)',sorted(skipped.items()))
    print('eight stable marks, any controls / matched by a control / greater than all',
          tested,matched,wins)
    assert paired['relaxed','pairs']==sum(paired[m,'pairs'] for m in (-50,-25,25,50))
    assert paired['disjoint','pairs']<=2*len(keep)
    print('unchanged votes and negative-window accounting verified')


if __name__=='__main__':
    main(sys.argv[1:])
