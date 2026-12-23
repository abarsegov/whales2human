"""TP-03. python -I paired_coverage.py DATA_ROOT"""
from bisect import bisect_left,bisect_right
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from math import ceil,floor,isfinite
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from paired_support import tp,np,rise


def reasons(tag,q,orig):
    no = []
    i = bisect_left(tag.times,q)
    if q-60<tag.on or q+1>tag.off:
        no.append('wear')
    if i!=bisect_right(tag.times,q+1):
        no.append('start')
    gap = min(300,q-tag.ends[i-1]) if i else 300
    if gap<10:
        no.append('gap')
    water = tag.p[tag.idx(q-11):tag.idx(q-1)]
    if not np.all((water>=2)&(water<=200)):
        no.append('water')
    z,earlier,old,pitch = tag.med(q-1),tag.med(q-5),tag.med(q-21),tag.med(q-1,True)
    if not all(map(isfinite,[z,earlier,old,pitch])):
        no.append('missing')
    if abs(z-orig.z)>40:
        no.append('depth')
    if abs((z-earlier)/4-orig.v)>.5:
        no.append('speed')
    if gap<=0 or not .25<=orig.gap/gap<=4:
        no.append('gap ratio')
    assert bool(no)==(not isfinite(tp.distance(orig,tag.history(q,True))))
    return no


def map_at(q,anchors):
    near = sorted([p for p in anchors if abs(p[0]-q)<=900],
                  key=lambda p:(abs(p[0]-q),p))[:10]
    with redirect_stdout(StringIO()):
        f = tp.clock(q,anchors)
    if f is None:
        return None,False
    return f(q),min(u for u,v in near)<=q<=max(u for u,v in near)


def present(tag,t):
    return bisect_left(tag.times,t)>bisect_left(tag.times,t-60)


def main(root):
    marks,tags = tp.read(root)
    aa,bb = tags
    anchors = tp.clocks(marks)
    examples = [(marks[i].time,marks[j].time,i) for i,j,_ in tp.PAIRS]
    any_match = 0
    for t,u,i in examples:
        a,b = aa.history(t),bb.history(u)
        fn = tp.clock(t,anchors)
        old = 0
        for q in range(ceil(t-900),floor(t-45)+1):
            v = fn(q)
            if abs(rise(aa,q)+20*a.w)<=1 and abs(rise(bb,v)+20*b.w)<=1:
                old += 1
                print(i,'original near match lag',round(t-q,3),'failed A',reasons(aa,q,a),
                      'failed B',reasons(bb,v,b))
        assert old==(i==2136)
        n = Counter()
        times = []
        for q in range(ceil(aa.on+60),floor(aa.off-1)+1):
            if any(abs(x-q)<45 for x,y,z in examples):
                continue
            r = rise(aa,q)
            if not isfinite(r) or abs(r+20*a.w)>1:
                continue
            if not isfinite(tp.distance(a,aa.history(q,True))):
                continue
            n['A']+=1
            v,bracket = map_at(q,anchors)
            if v is None:
                continue
            n['A clock']+=1
            if not isfinite(tp.distance(b,bb.history(v,True))):
                continue
            n['B history']+=1
            if abs(rise(bb,v)+20*b.w)>1:
                continue
            n['matched']+=1
            n['bracket']+=int(bracket)
            n['marks']+=int(present(aa,q) and present(bb,v))
            n['earlier']+=int(q<t)
            n['later']+=int(q>t)
            times.append(q)
        if times:
            any_match+=1
        print(i,'A / +clock / +B history / +B rise / bracketed / marks / earlier / later',
              *[n[key] for key in ['A','A clock','B history','matched','bracket','marks','earlier','later']])
        print('runs',int(bool(times))+sum(y-x>=45 for x,y in zip(times,times[1:])),
              'nearest earlier / later lag',
              min((round(t-q,3) for q in times if q<t),default=None),
              min((round(q-t,3) for q in times if q>t),default=None))
    print('openings with any control',any_match,'pass',any_match<2)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main(Path(sys.argv[1]))
