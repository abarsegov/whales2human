"""Sign-blind delay and translated ages. See phase-delay-plan.md."""
from hashlib import sha256
from math import log
from pathlib import Path
from types import SimpleNamespace
import runpy
import sys

import numpy as np

F = Path(__file__).with_name("paired_phase.py")
if sha256(F.read_bytes()).hexdigest()!="6036ad25726544e162448e33aa437860c660820672edd578484de1b3436bb84a":
    raise ValueError(F.name)
api = SimpleNamespace(**runpy.run_path(str(F)))


def translate(w,g):
    return dict(w,l=w["l"]+g,r=w["r"]+g)


def compare(w,rates,V,g):
    v = translate(w,g)
    def logscore(h):
        value = api.score(v,V,h,rates)[0]
        check = api.independent(w,V,h-g,rates)
        assert abs(check-value)<1e-10
        return value
    base = logscore(0)
    def contrasts(shift):
        a,b = logscore(shift),logscore(-shift)
        p,m = (a,b) if shift>=0 else (b,a)
        return np.array([a,p,np.logaddexp(a,b)-log(2),m,b])-base
    return np.stack([contrasts(w["dt"]),contrasts(2*w["dt"])])


def run(*paths):
    data,V,jack = api.sample(*paths)
    train = [w for w in data if w["day"]<=api.DATE]
    test = [w for w in data if w["day"]>api.DATE and w["m"]==1]
    assert len(train)==808 and len(test)==137 and sum(w["hit"] for w in test)==119
    days = np.array([w["day"] for w in test])
    sources = np.array([w["src"] for w in test])
    paired = np.array([w["prev"] for w in test])
    lag = np.array([np.sign(w["dt"]) for w in test])
    allrows = np.ones_like(paired)
    dates = np.unique(days)
    def avg(x,mask=allrows):
        return np.mean([x[mask&(days==d)].mean(0) for d in np.unique(days[mask])],axis=0)
    print("per date averages. Columns toward, delay, mixture, advance, reflected")
    for drop in [False,True]:
        grids = []
        for j in range(4):
            g = j*(V//16)
            fit = api.fit([translate(w,g) for w in train
                           if not drop or w["day"]!="2015-03-02"],V)
            scores = np.stack([compare(w,fit(w),V,g) for w in test])
            grids.append(scores)
            centre = avg(scores)
            print("drop",drop,"offset",j,"half",centre[0].round(7),"full",centre[1].round(7))
            if j==0 and not drop:
                np.testing.assert_allclose([centre[0,0],centre[0,4],centre[1,0]],
                                           [-.0016794,-.0467229,.0127838],rtol=0,atol=1e-7)
            if j==0 and drop:
                assert abs(centre[0,0]-.0189451)<1e-7
        x = np.mean(grids,axis=0)
        assert np.allclose(x[lag>=0,:,0],x[lag>=0,:,1])
        assert np.allclose(x[lag<=0,:,0],x[lag<=0,:,3])
        print("averages half/full",avg(x).round(7))
        for key,mask in [("S19A",sources=="S19A"),("S04",sources=="S04"),
                         ("previous paired",paired),("no previous pairing",~paired),
                         ("other first",lag<0),("wearer first",lag>0)]:
            print(key,avg(x,mask)[0].round(7))
        if drop:
            continue
        for d in dates:
            print(d,avg(x,days==d)[0].round(7))
        def margin(r):
            return r[0]-max(0,r[1],r[2])
        checks = [margin(avg(v)[0]) for v in grids]
        checks.extend(margin(avg(x,sources==src)[0]) for src in ["S19A","S04"])
        for src in ["S19A","S04"]:
            cells = [margin(avg(v,sources==src)[0]) for v in grids]
            print(src,"margins at all origins",np.round(cells,7))
            checks.extend(cells)
        diff = x[:,0,0]-x[:,0,1]
        omit = [avg(diff,days!=d) for d in dates]
        print("half toward minus delay",round(avg(diff),8),"omission min max",
              np.round([min(omit),max(omit)],7),"interval",np.round(jack(omit,avg(diff)),7))
        print("retains direction",min(checks)>0,"margins",np.round(checks,7))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
