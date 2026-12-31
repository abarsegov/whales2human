"""FL101. Sharp fixed-schedule bounds over monotone pressure-sample changes."""
from collections import defaultdict
import csv
from hashlib import sha1,sha256
import importlib.util
from math import floor,fsum,inf,isfinite,nextafter
from pathlib import Path
import re
from statistics import mean
import struct
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
MASK = 2**64-1
SIGN = 2**63
NAMES = ('guard-Rmin','parent','trend')
TAGS = ('sw061b','sw078a','sw085a','sw090a','sw119a','sw119b')


def checked(path,digest):
    raw = path.read_bytes().replace(b'\r\n',b'\n')
    assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==digest,path.name
    return raw.decode('utf-8')


def find(folders,name,digest):
    for folder in folders:
        p = Path(folder)/name
        if p.is_file() and sha256(p.read_bytes()).hexdigest()==digest:
            return p
    raise FileNotFoundError('missing verified '+name)


def read_parent():
    path = ROOT/'experiments/still-bouts/score.py'
    checked(path,'a3a5e3c48b201a66faebdedc64f5e958050d3dc1')
    checked(ROOT/'tools/s06.py','0a6fc0e2dd61b680d58764960fd4912506855804')
    spec = importlib.util.spec_from_file_location('still_parent',path)
    s = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(s)
    return s


def sources(report,retag,*folders):
    s = read_parent()
    plan = checked(ROOT/'experiments/still-listener-coda/plan.md',
                   '70ffbdbc64bbee0e57800266a254928fd87d0ce7')
    pins = dict(re.findall(r'`(?:S06/)?([^`/\s]+\.(?:csv|mat))` \| `([a-f0-9]{64})`',plan))
    assert len(pins)==23
    p = Path(retag)
    assert sha256(p.read_bytes()).hexdigest()==pins['dswp-2014-2016-retagged-maor-2025.csv']
    rows = {i:r for i,r in enumerate(s.table(p),2)}
    assert len(rows)==3933
    deployments = ROOT/'experiments/behaviour-labels/deployments.csv'
    checked(deployments,'ae798904cb481f66eba65af4ebf4f6c482e9cdde')
    meta = {r['tag']:r for r in s.table(deployments)}
    tracks = {}
    for n,h in pins.items():
        k = s.s06.tag_of(n)
        if k and 'sw'+k[5:] in TAGS:
            tracks['sw'+k[5:]] = s.Track(find(folders,n,h),meta[k])
    assert sorted(tracks)==list(TAGS)
    source = checked(Path(report),'a84eef7e54bbb97ad44ada8f91d8dc85714e47d8')
    manifest = checked(ROOT/'experiments/still-bouts/verify.txt',
                       'ba8566de7bedab5680262acf3f9231fe861689bf')
    schedules,base = {},{}
    for name in NAMES:
        maps = {}
        for ln in source.splitlines():
            parts = ln.split()
            if parts[:2]==['witness',name]:
                maps[parts[2]] = [tuple(map(int,t.split('/'))) for t in parts[10:]]
            if parts[:2]==['overall',name]:
                base[name,0] = tuple(map(float,parts[2:4]))
            if parts[:2]==['stress',name] and parts[2] in ('-60','-1','+1'):
                assert parts[3:6]==['15','6','5']
                base[name,int(parts[2])] = tuple(map(float,parts[-2:]))
        assert sorted(maps)==list(TAGS) and sum(map(len,maps.values()))==15
        if name=='parent':
            for tag,pairs in maps.items():
                assert (tracks[tag].tag+' pairs '+' '.join('%s-%s'%x for x in pairs)) in manifest.splitlines()
        schedule = {}
        for tag,keys in maps.items():
            track = tracks[tag]
            times = []
            for pair in keys:
                for role,i in enumerate(pair):
                    r = rows[i]
                    assert r['Tag']==tag and int(float(r['Focal']))==role and float(r['nClicks'])>=3
                    t = float(r['TsTo'])+float(r['Duration'])
                    assert track.covered(t-31,t+31) and track.covered(t-90,t-30)
                    assert track.history(t)=='still'
                    times.append(t)
                assert abs(track.at(times[-1])-track.at(times[-2]))<=20
            assert all(y-x>=60 for x,y in zip(sorted(times),sorted(times)[1:]))
            schedule[tag] = times
        schedules[name] = schedule
    print('S19A, six S06 records, deployments, source and manifest checks passed')
    return s,tracks,rows,schedules,base


def rank(x):
    u = struct.unpack('>Q',struct.pack('>d',x))[0]
    return MASK-u if u&SIGN else SIGN+u


def real(k):
    u = k-SIGN if k>=SIGN else MASK-k
    return struct.unpack('>d',struct.pack('>Q',u))[0]


def boundaries(index):
    # The key is ordered across both signs. Every step is closed on the right-hand state.
    first,last = index(-1.),index(1.)
    out = set()
    for target in range(first+1,last+1):
        a,b = rank(-1.),rank(1.)
        while b-a>1:
            mid = (a+b)//2
            if index(real(mid))>=target:
                b = mid
            else:
                a = mid
        x = real(b)
        assert index(nextafter(x,-inf))<target<=index(x)
        out.add(x)
    assert index(max(out) if out else -1.)==last
    return out


def grid(track,times):
    change = {-1.,0.,1.}
    for t in times:
        for u in (-30.,0.,30.):
            change.update(boundaries(lambda x:floor(((t+x)+u)*track.fs)))
    return change


def direct(track,times,s):
    values = [track.at((t+s)+30.)-2*track.at(t+s)+track.at((t+s)-30.) for t in times]
    return (mean(x-y for x,y in zip(values[::2],values[1::2])),
            mean(abs(y)-abs(x) for x,y in zip(values[::2],values[1::2])))


def curves(track,times,offsets):
    x = np.asarray(times)[None,:]+np.asarray(offsets)[:,None]
    vals = [track.z[np.floor((x+u)*track.fs).astype(np.int64)] for u in (-30.,0.,30.)]
    a,b,c = vals
    v = c-2*b+a
    R = (v[:,::2]-v[:,1::2]).mean(axis=1)
    H = (np.abs(v[:,1::2])-np.abs(v[:,::2])).mean(axis=1)
    assert np.isfinite(R).all() and np.isfinite(H).all()
    return np.column_stack((R,H))


def group(tags,mode):
    groups = defaultdict(list)
    for k in tags:
        groups[{'all':'all','date':k[2:5],'tag':k}[mode]].append(k)
    return groups


def weight(tags):
    days = group(tags,'date')
    return {k:1/(len(days)*len(days[k[2:5]])) for k in tags}


def value(tracks,chosen,shifts,metric):
    return fsum(w*direct(tracks[k],chosen[k],shifts[k])[metric]
                for k,w in weight(shifts).items())


def extremes(tracks,chosen,curves_by_tag,offsets,mode,metric,omit=False):
    tags = [t for t in TAGS if not (omit and t=='sw061b')]
    w = weight(tags)
    result = []
    for opt in (np.argmin,np.argmax):
        shifts = {}
        expected = 0.
        for part in group(tags,mode).values():
            total = sum(w[t]*curves_by_tag[t][:,metric] for t in part)
            j = int(opt(total))
            expected += float(total[j])
            shifts.update({t:offsets[j] for t in part})
        actual = value(tracks,chosen,shifts,metric)
        assert abs(actual-expected)<1.e-10
        result.append(actual)
    return result


def main(args):
    _,tracks,_,schedules,base = sources(*args)
    for name,chosen in schedules.items():
        for s in (-60,-1,0,1):
            measured = tuple(value(tracks,chosen,dict.fromkeys(TAGS,s),i) for i in (0,1))
            assert all(abs(x-y)<.000002 for x,y in zip(measured,base[name,s])),(name,s,measured)
        offsets = sorted(set.union(*(grid(tracks[k],chosen[k]) for k in TAGS)))
        values = {k:curves(tracks[k],chosen[k],offsets) for k in TAGS}
        print(name,'probes',len(offsets),'four published R and H comparisons verified')
        previous = None
        for mode in ('all','date','tag'):
            pairs = [extremes(tracks,chosen,values,offsets,mode,m,o)
                     for m,o in [(0,False),(1,False),(0,True)]]
            if previous:
                assert all(x[0]<=y[0]+1e-10 and x[1]>=y[1]-1e-10 for x,y in zip(pairs,previous))
            previous = pairs
            print(mode,*('%s [%+.8f,%+.8f]'%(label,x,y)
                         for label,(x,y) in zip(('R','H','R-without-061'),pairs)))
        print('tag-level R lower bound positive',pairs[0][0]>0)
    print('index step predecessors, extrema witnesses and nesting verified')


if __name__=='__main__':
    main(sys.argv[1:])
