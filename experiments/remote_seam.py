"""Last-click rotation sensitivity to #1056's start-based wrap."""
from collections import Counter
from hashlib import sha256
from math import exp
from pathlib import Path
import random
from statistics import median
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from remote_overlap import PINS
from repeat_replay import raw_check


def endpoints(a,b,start,end,u):
    assert a<=start<=end<=b
    if a==b:
        return end,end
    L = b-a
    assert 0<=u<L
    old = end+u-L*int(start+u>=b)
    new = a+(end+u-a)%L
    assert a<=new<b and new==old-L*int(old>=b)
    return old,new


def rotated(oc,ctx,c):
    rng = random.Random(oc.SEED)
    for rot in oc.rotation_shifts(ctx,oc.ROTATIONS):
        out = {}
        touched = False
        for tag in sorted(ctx):
            before,after = {},{}
            for a,b,members in ctx[tag]["clusters"]:
                L = b-a
                u,rem = divmod(rng.randrange(1000000)*L,1000000) if L else (0,0)
                assert rem==0
                for r in members:
                    if r["focal"]!=0 or not r["complete"]:
                        continue
                    k = r["line"]
                    assert k not in before
                    x,y = endpoints(a,b,r["start"],r["end"],u)
                    before[k],after[k] = x,y
                    c["rows"] += 1
                    c["equal"] += int(x==b and L>0)
                    c["spills"] += int(x!=y)
                    touched |= x!=y
            assert before==rot[tag]
            out[tag] = sorted(after.values())
        c["draws"] += 1
        c["changed"] += int(touched)
        yield out,{k:sorted(v.values()) for k,v in rot.items()}


def check(api,oc,recs,label,old_E,old_HR):
    rows,dates,unknown,found = api.timelines(oc,recs)
    iv,why,ctx,censor = api.silences(oc,rows,dates,unknown)
    oth,own = api.clocks(oc,ctx)
    rs = oc.risk_sets(iv)
    D = oc.design(iv,rs,oth,own)
    beta = oc.fit(D,oc.FULL)[0]
    assert abs(exp(beta)-old_HR)<1e-6
    def build(v):
        return oc.design(v,oc.risk_sets(v),oth,own)
    c = Counter()
    draws = []
    for new,old in rotated(oc,ctx,c):
        H = oc.design(iv,rs,new,own)
        for (i,R,t),(_,X,k) in zip(rs,H,strict=True):
            tag = iv[i]["tag"]
            now = iv[i]["E"]+t
            def exposed(ends):
                return int(any(now-2*oc.U<end<=now for end in ends))
            x,y = exposed(old[tag]),exposed(new[tag])
            assert X[k][0]==y and R[k]==i
            c["old"] += x
            c["new"] += y
            c["gained"] += y>x
            c["lost"] += x>y
        draws.append(oc.fit(H,oc.FULL)[0])
    assert len(draws)==c["draws"]==499 and abs(c["old"]/499-old_E)<1e-6
    E = c["new"]/499
    verdict,_ = api.decide(oc,iv,D,build,E,draws)
    p = (1+sum(x<=beta for x in draws))/500
    print("counts",label,dict(c))
    print("seam",label,len(D),exp(beta),c["old"]/499,E,median(draws),min(draws),p,verdict,flush=True)


def run(source,p465,data):
    assert endpoints(2,12,3,7,8)==(15,5)
    assert endpoints(2,12,3,7,5)==(12,2)
    assert endpoints(2,12,3,7,9)==(6,6)
    assert endpoints(2,12,3,7,4)==(11,11)
    assert endpoints(2,2,2,2,0)==(2,2)
    for name,d in PINS.items():
        if sha256((source/name).read_bytes()).hexdigest()!=d:
            raise ValueError(name)
    sys.path.insert(0,str(source.resolve()))
    import remote_shortage as api
    oc = api.load_t465(p465.resolve())
    recs = api.load(data)
    first,affected = raw_check(data,recs)
    check(api,oc,recs,"raw",53.777555,.437366)
    check(api,oc,first,"distinct",52.406814,.447693)
    check(api,oc,{k:v for k,v in recs.items() if k not in affected},"omit_both",48.430862,.486272)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
