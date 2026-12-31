"""FL152. Upper limits on time left after a direct signal reaches the second emitter."""
from collections import Counter
from itertools import product
from math import dist,hypot
from pathlib import Path
from random import Random
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from previous import dataset,earlier,EPS
from precise import bounds as high, self_test


def diff(x,y):
    return tuple(a-b for a,b in zip(x,y,strict=True))


def scaled(t,v):
    return tuple(t*x for x in v)


def upper(X,Y,I,K,a,b,h,D,slow,fast,same):
    assert same is False or I==K
    p,q,r = dist(X,I),dist(Y,K),dist(X,Y)
    assert min(p,q,r)>0 and fast>=slow>0
    k = fast/slow
    loose = k*(p+a+h)-max(0,q-b-h)-max(0,r-a-b)
    u = scaled(k/p,diff(X,I))
    v = scaled(1/q,diff(Y,K))
    w = scaled(1/r,diff(X,Y))
    remainder = k*(a+h)**2/(2*p)
    rec = h*dist(u,v) if same else h*(1+k)
    gain = a*dist(u,w)+b*dist(w,v)+rec+remainder
    return D+loose/fast,D+(k*p-q-r+gain)/fast


def fixtures():
    self_test()
    origin,end = (0.,0.,0.),(1.,0.,0.)
    for z in [(-1.,0.,0.),(2.,0.,0.),(1.,1.,1.)]:
        d = (dist(origin,end)+dist(z,end)-dist(z,origin))/1495
        args = origin,end,z,z,0,0,0,d,1495,1495,True
        assert max(map(abs,upper(*args)))<1e-14
        assert max(map(abs,high(*args)))<1e-14
        assert max(upper(*args[:7],d-2*EPS,*args[8:]))<-EPS
    rng = Random(152)
    def offset(center,radius):
        v = tuple(rng.uniform(-1,1) for _ in range(3))
        return diff(center,scaled(radius*rng.choice((1.,rng.random()))/hypot(*v),v))
    for same in (True,False):
        for _ in range(200):
            X,Y,I,K = [offset(origin,3000) for j in range(4)]
            if same:
                K = I
            a,b,h = [rng.uniform(1,450) for j in range(3)]
            for j in range(10):
                x,y,i,z = [offset(p,r) for p,r in zip((X,Y,I,K),(a,b,h,h))]
                if same:
                    z = i
                D = (dist(x,y)+dist(y,z))/1600-dist(x,i)/1400
                args = X,Y,I,K,a,b,h,D,1400,1600,same
                assert min(upper(*args))>=-1e-12
                if j==0:
                    assert max(abs(r-s) for r,s in zip(upper(*args),high(*args)))<1e-10
    print('boundary, sign, common and separate receiver fixtures, 4000 perturbations pass')


def limits(mod,phones,tracks,c,mode):
    env = mod.ENVELOPES[mode]
    def geometry(mark,track):
        low,high_t = mod.outer(mark,phones,track,False,env)
        center = mod.location(track,(low+high_t)/2)
        radius = env.source_radius+mod.maximum_speed(track)*(high_t-low)/2
        return center,radius,{m:t for t,m,_ in mark.peaks}
    X,a,tx = geometry(c.cue,tracks[c.a])
    Y,b,ty = geometry(c.target,tracks[c.b])
    slow,fast = env.speed_range or (1495,1495)
    margins = {}
    for i,j in product(c.triple,repeat=2):
        D = (ty[j]-tx[i])/10000+(env.difference if i==j else 2*env.absolute)
        args = X,Y,phones[i],phones[j],a,b,env.receiver_radius,D,slow,fast,i==j
        low,full = upper(*args)
        independent = high(*args)
        assert max(abs(u-v) for u,v in zip((low,full),independent))<1e-10
        assert all((u<-EPS)==(v<-EPS) for u,v in zip((low,full),independent))
        margins[i,j] = (low,full)
    assert len(margins)==9
    return (min(v[0] for v in margins.values()),min(v[1] for v in margins.values()),
            min(v[0] for (i,j),v in margins.items() if i==j),
            min(v[1] for (i,j),v in margins.items() if i==j))


def summary(name,group,mode,values,phones):
    live = [c for c,w,m in group if not earlier(m[mode])]
    def margin(c,j):
        return values[c.key][j]
    def added(c):
        return margin(c,0)>=-EPS and margin(c,1)<-EPS
    separate = [c for c in live if margin(c,0)<-EPS]
    more = [c for c in live if added(c)]
    joint = [c for c in live if min(margin(c,0),margin(c,1))<-EPS]
    assert len(joint)==len(separate)+len(more)
    three = sum(min(margin(c,2),margin(c,3))<-EPS for c in live)
    alone = sum(margin(c,2)<-EPS for c in live)
    print(name,mode,'all old_pass separate joint_extra final_pass',
          len(group),len(live),len(separate),len(more),len(live)-len(joint))
    print('common receiver separate and joint total',alone,three,'nine total',len(joint))
    if name!='representatives':
        return
    for label,items,slot in [('separate',separate,0),('extra',more,1)]:
        blocks = Counter(c.block for c in items)
        print(label,'blocks',[blocks[d] for d in range(4)],
              'ordered tracks',len({(c.a,c.b) for c in items}))
        print('block omissions',[len(items)-blocks[d] for d in range(4)])
        print('recorder omissions',[(mic,sum(mic not in c.triple for c in items)) for mic in sorted(phones)])
        if items:
            gaps = [-1000*margin(c,slot) for c in items]
            print('negative upper margin magnitude ms %.6f %.6f'%(min(gaps),max(gaps)))
    print('primary stress passes',mode=='stress' and len({c.block for c in more})>=2
          if mode=='stress' else 'not primary')


def main(path):
    mod,phones,tracks,raw,keep,fits = dataset(path)
    fixtures()
    groups = [('representatives',[r for r in raw if r[0].key in keep]),
              ('raw',raw),('raw hits',[r for r in raw if r[0].hit])]
    for mode in ('nominal','stress'):
        values = {}
        for c,w,m in raw:
            v = limits(mod,phones,tracks,c,mode)
            values[c.key] = v
            # At the actual witness configuration all three arrival constraints
            # are met. A lower margin there is another check on every upper bound.
            assert min(v)>=fits[c.key]-1e-9
        for name,group in groups:
            summary(name,group,mode,values,phones)
    print('all pair bounds agree with 80-digit check, all nominal witnesses respected')


if __name__=='__main__':
    main(Path(sys.argv[1]))
