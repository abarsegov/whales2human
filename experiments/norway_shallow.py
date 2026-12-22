"""Check for a definite later shallow mark. Report aggregate counts only."""
from decimal import Decimal
import importlib.util
from pathlib import Path
import sys
import warnings

import numpy as np
import rdata

spec = importlib.util.spec_from_file_location("norway",Path(__file__).with_name("norway_pressure.py"))
n = importlib.util.module_from_spec(spec)
spec.loader.exec_module(n)


def scan(e,tab,margin,dz):
    g = tab[tab["ind"]==e.second]
    assert "depth_mean" not in g.columns  # S160W contains first readings only
    t,first = g[["datetime","depth_first"]].to_numpy(dtype=float,na_value=np.nan).T
    assert (np.diff(t)==60).all()
    a,b = n.interval(e)
    relative = t - n.ORIGIN
    outputs = []
    for depth,duration in [(first,0)]:
        mask = (relative>a+margin)&(relative+duration<b-margin)&np.isfinite(depth)
        low = mask & (depth+dz<10)
        outputs.append((bool(mask.any()),bool(low.any())))

        # Independent implementation on the second tag in decimal seconds.
        zero = Decimal("1567067565.2") + (4230 if e.second.endswith("b") else 0)
        left,right = Decimal(str(round(e.t0,7))),Decimal(str(round(e.t1,7)))
        inside = []
        for stamp,value in zip(t,depth):
            clock = Decimal(str(float(stamp)))-zero
            if np.isfinite(value) and clock-left>margin and right-clock-duration>margin:
                inside.append(Decimal(str(float(value))))
        assert outputs[-1]==(bool(inside),any(d<10-dz for d in inside))
    return outputs


def run(folder):
    events = [e for e in n.f.opportunities(n.f.read(folder/"clall.txt")) if e.day=="241"]
    assert len(events)==6 and sum(e.gone() for e in events)==1
    records = n.table(folder)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        tab = rdata.read_rda(folder/"Supplementary_data.Rdata")["mtab"]
    previous = [n.classify(e,records,61,3,10,5)[0]=="underwater" for e in events]
    assert previous==[e.gone() for e in events]
    print("Minute means unavailable in S160W. Point test only.")
    print("Margins (s,m); speed flag; n; point support; shallow points (cases);",
          "shallow with deep end; inconsistent with prior")
    for dt,dz in [(3,5),(5,5),(3,7),(5,7)]:
        checks = [scan(e,tab,dt,dz) for e in events]
        for flag in (False,True):
            indexes = [i for i,e in enumerate(events) if e.gone()==flag]
            def counts(k):
                p = {i for i in indexes if checks[i][0][k]}
                return len(p),p
            supported,_ = counts(0)
            low,hits = counts(1)
            print((dt,dz),flag,len(indexes),supported,low,
                  sum(events[i].z>=15 for i in hits),sum(previous[i] for i in hits))
            for shared in (False,True):
                group = {i for i in indexes if events[i].shared==shared}
                if group:
                    print("  near shared",shared,"n/shallow",len(group),len(group&hits))
    print("Decimal interval recount passed")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
