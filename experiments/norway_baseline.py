"""Separate the Norwegian observations made during the CEE01 baseline."""
from datetime import datetime,timezone
from pathlib import Path
import importlib.util
import sys
import warnings
import numpy as np
import rdata

spec = importlib.util.spec_from_file_location("follow",Path(__file__).with_name("norway_descent.py"))
q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)
n = q.n
START,STOP = [datetime(2019,8,29,*h,tzinfo=timezone.utc).timestamp()-n.ORIGIN
              for h in [(10,56,2),(16,43,0)]]


def mask(folder,records):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore",UserWarning)
        d = rdata.read_rda(folder/"Supplementary_data.Rdata")
    tab = d["mtab"]
    base = np.asarray(d["fitBool_baseline"],bool)
    out = {}
    for who in records:
        k = (tab["ind"]==who).to_numpy() & np.isfinite(tab["depth_first"].to_numpy(float))
        assert np.array_equal(tab["datetime"].to_numpy(float)[k]-n.ORIGIN,records[who][0])
        out[who] = base[k]
    return out


def status(e,records,base):
    a,b = n.interval(e)
    axis = records[e.second][0]
    i,j = axis.searchsorted(a-5,"right")-1,axis.searchsorted(b+600)
    if i<0 or j>=len(axis) or (np.diff(axis[i:j+1])!=60).any():
        return False,False,False
    window = START<=a-5 and b+605<=STOP
    anchors = window and axis[i]-5>=START and axis[j]+5<=STOP
    return window,anchors,base[e.second][i:j+1].all()


def row(e,records,dt,dz):
    state,_ = n.classify(e,records,61,3,10,5)
    early = state=="underwater"
    shallow = q.shallow(e,records,dt,dz)
    outcome,soon,_ = q.post(e,records,dt,dz)
    if shallow:
        assert outcome!="incomplete"
    return [1,int(e.gone()),int(early),int(shallow),int(shallow and soon),
            int(shallow and outcome=="transition")]


def counts(data):
    return [sum(col) for col in zip(*data)] if data else [0]*6


def run(folder):
    records = n.table(folder)
    base = mask(folder,records)
    cases = [e for e in n.f.opportunities(n.f.read(folder/"clall.txt")) if e.day=="241"]
    before = [n.interval(e)[0]<STOP for e in cases]
    assert len(cases)==6 and sum(before)==2 and sum(e.gone() for e in cases)==1
    assert not any(pre and e.gone() for pre,e in zip(before,cases))
    st = [status(e,records,base) for e in cases]
    for dt,dz in [(3,5),(5,7)]:
        tallies = [row(e,records,dt,dz) for e in cases]
        assert counts(tallies)==[6,1,1,4,4,3]
        print("Allowances s,m",dt,dz,"n, speed flag, strong pressure bound, shallow, then 20m pair, then 200m criterion")
        for label,mask0 in [
                ("before first run",before),("from first run",[not b for b in before]),
                ("baseline window",[x[0] for x in st]),("baseline incl brackets",[x[1] for x in st])]:
            vals = [v for v,good in zip(tallies,mask0) if good]
            print(label,counts(vals))
            if label=="baseline incl brackets":
                for flag in (False,True):
                    print("  shared",flag,counts([v for v,good,e in zip(tallies,mask0,cases)
                                                   if good and e.shared==flag]))
        print("Strict baseline exclusions from six",sum(not a for w,a,p in st),
              "pre-run exclusions",sum(pr and not a for pr,(w,a,p) in zip(before,st)),
              "retained with nonbaseline S160W anchor",sum(int(a and not p) for w,a,p in st))


if __name__=="__main__":
    run(Path(sys.argv[1]))
