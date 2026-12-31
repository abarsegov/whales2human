"""FL100. Decompose fixed May errors by alignment within clip."""
from collections import Counter,defaultdict
from math import fsum,prod
from pathlib import Path
from statistics import mean
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parent))
from joining import acquire
from repairs import tables
from wearers import register
from bouts import transform, transfer, summarize
from may import DAYS, load_may, scores


def shifts(v):
    return [v[i:]+v[:i] for i in range(len(v))]


def clip_stats(part,left,right):
    y = [r[2]['nominal'][0] for r in part]
    u = [r[1][left] for r in part]
    v = [r[1][right] for r in part]
    gains = [fsum((p-a)**2-(q-a)**2 for p,q,a in zip(u,v,rotation)) for rotation in shifts(y)]
    rate = mean(y)
    center = fsum((p-q)*(p+q-2*rate) for p,q in zip(u,v))
    cov = 2*fsum((q-p)*(a-rate) for p,q,a in zip(u,v,y))
    assert abs(mean(gains)-center)<1e-12 and abs(gains[0]-center-cov)<1e-12
    return gains,center,cov


def frequencies(parts):
    # Each shift contributes the count of next non-wearer labels after wearer joins.
    odds = {r[5]:r[1]['order'] for part in parts for r in part}
    levels = {r[1]['rate'] for part in parts for r in part}
    assert len(levels)==1 and all(r[1]['order']==odds[r[5]] for part in parts for r in part)
    scale = 2*(odds.get(-.5,0)-odds.get(.5,0)) if len(odds)==2 else 0
    phases = []
    base = 0.
    for part in parts:
        y = [r[2]['nominal'][0] for r in part]
        x = [int(r[5]<0) for r in part]
        matches = [sum(a*b for a,b in zip(x,z)) for z in shifts(y)]
        gain,_,_ = clip_stats(part,'rate','order')
        constant = gain[0]-scale*matches[0]
        assert all(abs(g-constant-scale*m)<1e-12 for g,m in zip(gain,matches))
        base += constant
        phases.append(matches)
    actual = sum(p[0] for p in phases)
    ways = prod(map(len,phases))
    dp = Counter({0:1})
    coeff = [1]
    for p in phases:
        nxt = Counter()
        for ix,w in dp.items():
            for v in p:
                nxt[ix+v] += w
        dp = nxt
        # Direct multiplication of polynomials of local phase frequencies.
        local = [p.count(i) for i in range(max(p)+1)]
        out = [0]*(len(coeff)+len(local)-1)
        for j,x in enumerate(local):
            for i,y in enumerate(coeff):
                out[i+j] += x*y
        coeff = out
    assert {i:c for i,c in enumerate(coeff) if c}==dict(dp) and sum(dp.values())==ways
    count = sum(w for t,w in dp.items() if scale*(t-actual)>=0)
    size = sum(map(len,parts))
    limits = [(base+scale*t)/size for t in dp]
    observed = (base+scale*actual)/size
    assert abs(observed-scores([r for p in parts for r in p],'nominal','rate','order')[0])<1e-12
    print('phase range %+.8f to %+.8f reaching actual %d of %d'%
          (min(limits),max(limits),count,ways))
    return sum(len(set(p))>1 and scale!=0 for p in phases)


def diagnostic(rows,left,right):
    print('difference',left,right)
    estimates,deletion = [],[]
    for d in DAYS:
        day = [r for r in rows if r[0]==d]
        if not day:
            print('date unavailable',d)
            continue
        parts = [[r for r in day if r[3]==c] for c in sorted({r[3] for r in day})]
        checks = [clip_stats(p,left,right) for p in parts]
        gain = fsum(z[0][0] for z in checks)/len(day)
        middle = fsum(z[1] for z in checks)/len(day)
        excess = fsum(z[2] for z in checks)/len(day)
        estimates.append((gain,middle,excess))
        assert abs(gain-scores(day,'nominal',left,right)[0])<1e-12
        varied = [max(z[0])-min(z[0])>1e-12 for z in checks]
        print(d,len(day),'clips',len(parts),'informative',sum(varied),
              'observed %+.8f mixture %+.8f within %+.8f'%(gain,middle,excess))
        if left=='rate':
            assert frequencies(parts)==sum(varied)
            if sum(varied)<2:
                deletion.append(False)
                print('one deletion can leave no informative clips')
            else:
                values = [fsum(z[2] for j,z in enumerate(checks) if j!=i)/(len(day)-len(p))
                          for i,p in enumerate(parts)]
                print('omit one clip within %+.8f to %+.8f'%(min(values),max(values)))
                deletion.append(min(values)>1e-12)
    if len(estimates)==2:
        print('equal dates observed %+.8f mixture %+.8f within %+.8f'%
              tuple(map(mean,zip(*estimates))))
        if left=='rate':
            print('within-clip consistency',all(deletion) and all(e[2]>1e-12 for e in estimates))
    else:
        print('missing date, abstain')


def main(source,retag,may,library=None):
    if library:
        sys.path.append(str(Path(library).resolve()))
    up = acquire(Path(source))
    path = Path(retag).resolve()
    graph = register(up)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        root = Path(tmp)
        fixed = transform(tables(path,root)['both'])['both']
        rows,g = transfer(up,root,fixed,graph,Path(may))
        _,clips = load_may(up,root,Path(may))
    assert summarize(rows)==(-.00140491,.03220123) and len(rows)==76
    assert round(g,8)==-.61730328
    times = {(clip,r.line):r.t for clip,marks in clips.items() for r in marks}
    rows.sort(key=lambda r:(r[3],times[r[3],r[4]],r[4]))
    scored = [r for r in rows if r[2]['nominal'][0] is not None]
    assert len(scored)==74
    for models in [('rate','order'),('A','B'),('order','B')]:
        diagnostic(scored,*models)
    deadlines,kept = {},[]
    for r in rows:
        clip,line = r[3],r[4]
        opened = times[clip,line]
        if clip in deadlines and opened<=deadlines[clip]:
            continue
        deadlines[clip] = opened+16
        kept.append(r)
    clean = [r for r in kept if r[2]['nominal'][0] is not None]
    print('disjoint windows',len(kept),'scored',len(clean))
    diagnostic(clean,'rate','order')


if __name__=='__main__':
    main(*sys.argv[1:])
