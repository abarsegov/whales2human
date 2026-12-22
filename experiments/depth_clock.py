"""Reassess #792 when only #429's measured tag links are kept."""
from collections import Counter,defaultdict
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
from statistics import mean
import sys

S = 10**9
CUT = 18813090000000
TRANSITION = 18800
BASE = dict(a=0,b=122422,c=246684,d=305339)


def select(d,bins,tags="abcd",strict=False,quiet=False):
    if quiet:
        with redirect_stdout(StringIO()):
            return list(d.select(bins,tags,strict,False))
    return list(d.select(bins,tags,strict,False))


def average(rows):
    buckets = defaultdict(list)
    for x in rows:
        buckets[x.t].append(x.errors)
    if not buckets:
        return 0,(float("nan"),)*5
    loss = tuple(mean(mean(v[k] for v in group) for group in buckets.values()) for k in range(5))
    return len(buckets),loss


def marks(rows):
    n,L = average(rows)
    base,near,far,group,cent = L
    opp,O = average([r for r in rows if r.opposite])
    recipients = Counter(x.b for x in rows)
    support = n>=50 and opp>=20 and sum(v>=15 for v in recipients.values())>=3
    differences = [(1-near/y)*100 for y in (base,far,group)]
    directional = min(differences)>=1 and O[1]<O[2] and cent<base
    four,F = average([r for r in rows if r.count==4])
    return dict(events=len(rows),blocks=n,opposite=opp,per=dict(recipients),
                B=base,near=near,far=far,group=group,center=cent,
                saveB=differences[0],saveFar=differences[1],saveGroup=differences[2],
                oppDiff=O[1]-O[2],centerDiff=cent-base,support=support,
                direction=directional,passes=support and directional,
                four=four,fourDiff=F[1]-F[2])


def rebin(bins,gap,verify=False):
    # Positive jump: add to c after the discontinuity and to d throughout.
    delta = gap*10**7
    out = defaultdict(list)
    for (i,k),rows in bins.items():
        for old,idx,z in rows:
            new = old+delta if k=="d" or (k=="c" and old>CUT) else old
            if not TRANSITION*S<=new<(TRANSITION+40)*S:
                out[new//(10*S),k].append((new,idx,z))
    for group in out.values():
        group.sort()
    if verify:
        check = {}
        for (i,k),rows in bins.items():
            for old,idx,z in rows:
                local = old-BASE[k]*10**7
                offset = BASE[k]
                if k=="d" or (k=="c" and local>16346250000000):
                    offset += gap
                shifted = local+offset*10**7
                if shifted//(40*S)!=470:
                    check[idx] = (shifted//(10*S),k,shifted)
        observed = {idx:(i,k,t) for (i,k),v in out.items() for t,idx,z in v}
        assert check==observed and len(check)==sum(map(len,out.values()))
    return out


def measured(d,bins,original):
    pre = [c for c in select(d,bins,"abc") if (c.t+40)*S<=CUT]
    trimmed = {k:v for k,v in bins.items() if k[1]!="d" and (k[0]//4+1)*40*S<=CUT}
    for strict in (False,True):
        rows = select(d,trimmed,"abc",strict)
        if not strict:
            assert rows==pre
        print("measured",strict,marks(rows))
    # Each originally measured history has three tags a/b/c. A four-tag
    # history always uses d in the group mean, even when d ranks in between.
    old = [c for c in original if (c.t+40)*S<=CUT and c.count==3 and "d" not in (c.b,c.near,c.far)]
    assert set(old)<=set(pre)
    key = lambda c:(c.t,c.b)
    before = {key(c):c for c in original}
    unchanged = len(old)
    added = sum(key(c) not in before for c in pre)
    reranked = len(pre)-unchanged-added
    print("survivors",unchanged,"reranked",reranked,"added",added)
    print("timing",Counter("before" if (c.t+40)*S<=CUT else
                           "crossing" if c.t*S<CUT else "after" for c in original))
    for h in sorted({c.t//3600 for c in pre}):
        q = marks([c for c in pre if c.t//3600!=h])
        print("omit",h,q["blocks"],q["saveB"],q["saveFar"])


def run(source,path):
    assert sha256((source/"depth_peer.py").read_bytes()).hexdigest()=="ca78408fa002af7ea231502a963a97a22d860597d7a1931bf812f855da0cd5a2"
    sys.path.insert(0,str(source.resolve()))
    import depth_peer as d
    assert d.S==S and d.CS==BASE and CUT==16346250000000+BASE["c"]*10**7
    assert all((CUT+v*10**7)//(40*S)==470 for v in (0,900,1700))
    bins = d.read(path)
    original = select(d,bins)
    n,L = average(original)
    assert (len(original),n)==(381,132)
    assert [round(x,6) for x in L]==[.011274,.011400,.011168,.011240,.011427]
    assert tuple(d.score("original",original))==L
    four = [x for x in original if x.count==4]
    assert len(four)==83 and average(four)[0]==22
    nod = select(d,bins,"abc")
    assert len(nod)==77 and average(nod)[0]==28
    print("baseline",marks(original),flush=True)
    measured(d,bins,original)
    sweep = []
    for gap in sorted([*range(900,1701,10),1123]):
        table = rebin(bins,gap,gap in (900,1123,1700))
        cases = select(d,table,quiet=True)
        result = marks(cases)
        sweep.append(result)
        print("assumed",gap,result,flush=True)
    assert len(sweep)==82
    for name in sweep[0]:
        if name=="per":
            continue
        values = [q[name] for q in sweep]
        print("range",name,min(values),max(values),
              sum(values) if type(values[0]) is bool else sum(v>0 for v in values),
              "zero",values.count(0))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
