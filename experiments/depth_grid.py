"""Clock sensitivity of #792 over one period of common grid origins."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from depth_clock import CUT,S,marks,rebin,select

STEP = 40*S


def translate(source,gap):
    shifted = defaultdict(list)
    for (block,tag),rows in source.items():
        for t,i,z in rows:
            seconds = gap if tag=="d" or (tag=="c" and t>CUT) else 0
            shifted[tag].append((t+seconds*S,i,z))
    return {tag:sorted(rows) for tag,rows in shifted.items()}


def grid(streams,phase,measured=False):
    out = defaultdict(list)
    zero = phase*S
    for tag,rows in streams.items():
        if measured and tag=="d":
            continue
        for t,i,z in rows:
            u = t-zero
            if u<0:
                continue
            start = zero+(u//STEP)*STEP
            if measured:
                if start+STEP>CUT:
                    continue
            elif start+STEP>CUT and start<=CUT+17*S:
                continue
            out[u//(10*S),tag].append((u,i,z))
    return out


def report(label,results,base):
    counts = [r["blocks"] for r in results]
    far = [r["saveFar"] for r in results]
    own = [r["saveB"] for r in results]
    print("grid",label,"blocks",min(counts),max(counts),"opp",
          min(r["opposite"] for r in results),max(r["opposite"] for r in results),
          "support",sum(r["support"] for r in results),"passes",sum(r["passes"] for r in results))
    print("far",label,min(far),median(far),max(far),"positive",sum(x>0 for x in far),
          "atleast1",sum(x>=1 for x in far),"own",sum(x>0 for x in own),
          "reversal_to_win",sum(v["saveFar"]<0<x for v,x in zip(base,far,strict=True)),
          "reversal_to_loss",sum(v["saveFar"]>0>x for v,x in zip(base,far,strict=True)))


def run(source,path):
    assert sha256((source/"depth_peer.py").read_bytes()).hexdigest()=="ca78408fa002af7ea231502a963a97a22d860597d7a1931bf812f855da0cd5a2"
    sys.path.insert(0,str(source.resolve()))
    import depth_peer as d
    bins = d.read(path)
    original = select(d,bins,quiet=True)
    print("full",marks(original),flush=True)
    base = None
    for gap in (0,9,13,17,None):
        label = "measured" if gap is None else str(gap)
        streams = translate(bins,gap or 0)
        results = []
        for phase in range(40):
            v = grid(streams,phase,gap is None)
            cases = select(d,v,"abc" if gap is None else "abcd",quiet=True)
            if phase==0:
                if gap is None:
                    ref = [r for r in select(d,bins,"abc",quiet=True) if (r.t+40)*S<=CUT]
                elif gap==0:
                    ref = [r for r in original if r.t!=18800]
                else:
                    ref = select(d,rebin(bins,100*gap,True),quiet=True)
                assert cases==ref
            assert all((r.t+phase+40)*S<=CUT or
                       (gap is not None and (r.t+phase)*S>CUT+17*S) for r in cases)
            results.append(marks(cases))
            print("phase",label,phase,results[-1],flush=True)
        if gap==0:
            base = results
        report(label,results,base)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
