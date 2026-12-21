"""Exhaustive assignment search checked against #1056 and #465 in Python."""
from fractions import Fraction
from itertools import combinations
from math import lcm,prod
from pathlib import Path
from random import Random
import sys
import subprocess

sys.path.insert(0,str(Path(__file__).resolve().parent))
from hidden_listeners import Study,deficit,load,overlaps
from interleaved import Space,arrange,evaluate

MODES = ("outside","cue","censor")
LEVELS = (4,8)


def synthetic(s):
    # Include duration ties, a next start exactly at an own end, spanning
    # rows, censoring exactly at a start, a 30 s bridge and a longer break.
    oc = s.oc
    examples = [
        ([(0,1),(3,4),(4,5),(7,8),(8,11),(9,10),(11,12),(15,16)],
         [(0,1),(2,3),(4,5),(7,9),(12,13),(14,15)],[1,3,6,7,11,12,15]),
        ([(0,1),(2,5),(2,3),(35,36),(37,38),(98,99),(130,131),(225,226)],
         [(0,4),(39,68),(91,92),(101,110),(136,137),(180,181)],[]),
        ([(0,1),(3,4),(6,7),(9,10),(12,13),(15,16)],[],[1,4,8,9,16]),
    ]
    for own,cue,unknown in examples:
        rows = [oc.make_row(i,"s",2,[str(b-a)],a*oc.U,int(i<len(own)),"d")
                for i,(a,b) in enumerate(own+cue)]
        yield Study(s.api,oc,rows,{"s":"d"},{"s":[x*oc.U for x in unknown]},
                    {i:i for i in range(len(own))})


def samples(space,rng):
    if not space.left:
        return set()
    if space.size<=200:
        ans = {tuple(sorted(fixed+isolates)) for fixed,q in space.options
               for isolates in combinations(space.free,q)}
        assert len(ans)==space.size
        return ans
    result = set()
    while len(result)<100:
        result.add(space.sample(rng))
    return result


def encode(s,k,idx,rng,artificial=False):
    order = lambda r:(r["start"],r["line"])
    g = sorted(s.own[k],key=order)
    h = sorted([r for r in s.rows[k] if not r["focal"]],key=order)
    assert all(r["complete"] and r["end"]==r["last"] for r in g+h)
    n = len(g)
    assert 2<=n<=28
    scale = lcm(*range(1,n+1))
    lines = [r["line"] for r in g]
    groups = {4:-1,8:-1}
    families,choices = {},{()}
    if artificial:
        choices.update(a for m in range(1,n) for a in combinations(lines,m) if lines[0] in a)
    else:
        for floor in LEVELS:
            opt = Space({i:s.ipi[i] for i in lines},
                        [(x["line"],y["line"]) for x,y in combinations(g,2) if overlaps([x,y])],floor)
            if opt.left:
                groups[floor] = opt.best
                families[floor] = opt.size
                choices.update(samples(opt,rng))
                choices.add(opt.left)
    oc = s.oc
    assert (oc.JOIN,oc.HORIZON,oc.CUE)==(30*oc.U,60*oc.U,2*oc.U)
    def ps(x):
        val,rem = divmod(x*10**12,oc.U)
        assert rem==0 and abs(val)<2**60
        return val
    rows = [[idx,n,groups[4],groups[8],scale]]
    rows += [[ps(r[field]) for r in group] for group in (g,h) for field in ("start","end")]
    rows += [[ps(x) for x in sorted(s.unknown[k])],[len(choices)]]
    for a in sorted(choices):
        tmp,cuts = arrange(s,{k:a})
        vals = [deficit(tmp.design(cuts,m))*scale for m in MODES]
        assert all(d.denominator==1 for d in vals)
        bits = sum(1<<i for i,x in enumerate(lines) if x in a)
        rows.append([bits,*map(int,vals)])
    return rows,(k,lines,scale,families)


def enumerate_all(s,dll):
    rng = Random(105603)
    payload,groups = [],{}
    for example in synthetic(s):
        rows,_ = encode(example,"s",-1,rng,True)
        payload.append(rows)
    for idx,k in enumerate(s.tags):
        if not overlaps(s.own[k]):
            continue
        rows,groups[idx] = encode(s,k,idx,rng)
        payload.append(rows)
    assert len(groups)==15
    data = str(len(payload))+"\n"+"".join(" ".join(map(str,row))+"\n" for g in payload for row in g)
    # No raw timing arrays saved. The executable receives integer values on stdin.
    p = subprocess.run(["dotnet",str(dll)],input=data,text=True,capture_output=True)
    if p.returncode:
        raise RuntimeError(p.stderr[-1000:])
    result = {}
    for line in p.stdout.splitlines():
        label,*nums = line.split()
        if label=="checked":
            print(line,flush=True)
            assert int(nums[0])==len(payload)
            continue
        assert label=="bounds"
        i,floor,count,*out = map(int,nums)
        k,lines,scale,families = groups[i]
        assert families[floor]==count and len(out)==12 and (k,floor) not in result
        points = {}
        for j,mode in enumerate(MODES):
            for end in (0,1):
                a = 4*j+2*end
                d,mask = out[a:a+2]
                selected = tuple(x for h,x in enumerate(lines) if mask&(1<<h))
                assert floor<=len(selected)<=len(lines)-floor
                tmp,cuts = arrange(s,{k:selected})
                assert tmp.pair_count(k,len(selected))<s.pair_count(k,0)
                value = Fraction(d,scale)
                assert deficit(tmp.design(cuts,mode))==value
                points[mode,end] = (selected,value)
        result[k,floor] = count,points
        print("options",k,floor,count,*(round(float(v),6) for a,v in points.values()))
    assert set(result)=={(k,floor) for k,lines,scale,families in groups.values() for floor in families}
    return result


def run(source,p465,data,dll):
    study = load(source,p465,data)
    n,O,E,h = study.report(study.parent,"outside","base")
    assert (n,O,round(E,5),round(h,6))==(188,20,32.36333,.447693)
    results = enumerate_all(study,dll)
    for floor in LEVELS:
        counts = [n for (k,f),(n,p) in results.items() if f==floor]
        print("summary",floor,len(counts),sum(counts),prod(counts),flush=True)
        assert prod(counts)=={4:76359717910763024442747471601080337458077368320000,
                               8:5357517325344050380800}[floor]
        for mode in MODES:
            for end in (0,1):
                selected,points = {},{}
                for k in study.tags:
                    if (k,floor) in results:
                        a,d = results[k,floor][1][mode,end]
                    else:
                        a,d = (),deficit(study.design({k:0},mode))
                    selected[k] = a
                    points[k] = {a:d}
                tmp,cuts = arrange(study,selected)
                assert sum(tmp.pair_count(k,v) for k,v in cuts.items())=={4:1,8:23}[floor]
                evaluate(study,selected,mode,("min" if end==0 else "max")+str(floor),points)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
