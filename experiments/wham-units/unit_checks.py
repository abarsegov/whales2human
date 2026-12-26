"""Peleng S1. Offline replay: python -I -B unit_checks.py"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import hashlib
import json
from importlib.metadata import version
import numpy as np
from sklearn.metrics import adjusted_rand_score
from threadpoolctl import threadpool_limits

from unit_controls import boundaries, match, component, duplicate
from unit_probes import fit_codes, lloyd, InvalidMap
FAMILIES = ("discrete", "continuous", "noise")
VIEWS = ("earlier", "receiver", "added")
ENV = {"numpy":"2.2.6","scipy":"1.15.3","scikit-learn":"1.7.2",
       "joblib":"1.5.2","threadpoolctl":"3.6.0"}

def check(ok,why):
    if not ok:
        raise ValueError(why)

def metadata(name):
    check(all(version(k)==v for k,v in ENV.items()), "build")
    files = {"unit_controls.py","unit_probes.py","unit_checks.py",name}
    return dict(versions=ENV, sha256={n:hashlib.sha256((ROOT/n).read_text(
        encoding="utf8").encode()).hexdigest() for n in sorted(files)})

def save(name,report):
    (ROOT/name).write_text(json.dumps(report,allow_nan=False,indent=2)+"\n",encoding="utf8")

def states(rng,n):
    k = int(rng.integers(8))
    x = []
    while len(x)<n:
        x.extend([k]*int(rng.integers(4,8)))
        k = (k+int(rng.integers(1,8)))%8
    return np.array(x[:n])

def stability(rows):
    summary = {k:float(np.median([r[k] for r in rows]))
               for k in ("f1","shift","excess","agree")}
    summary["pass"] = bool(summary["f1"]>=.60 and summary["excess"]>=.15
                           and summary["agree"]>=.60)
    return summary

def control_suite():
    rng = np.random.default_rng(26122651)
    truth = np.repeat(np.arange(8),5)
    data = np.eye(8)[truth]
    _,lab = lloyd(data)
    check(np.array_equal(lab[:,None]==lab,truth[:,None]==truth),"one-hot")
    try:
        fit_codes(data[None])
    except InvalidMap as e:
        check("Rank below" in str(e),"unexpected PCA exception")
    else:
        raise ValueError("accepted rank seven")
    cuts = boundaries(lab)
    shifted = tuple(k+2 for k in cuts)
    check(match(cuts,cuts)==tuple(zip(cuts,cuts)) and not match(cuts,shifted),"shift")
    check(match((4,5),(5,))==((5,5),) and match((4,6),(5,))==((4,5),)
          and match((4,5),(5,6))==((4,5),(5,6)), "lexicographic matching")
    shifted_lab = np.searchsorted(shifted,np.arange(40),side="right")
    same = component(lab[None],lab[None])
    moved = component(lab[None],shifted_lab[None])
    check(same["f1"]==1 and moved["f1"]==0,"F1")
    angle = 2*np.pi*np.arange(40)/40
    _,circle = lloyd(np.c_[np.cos(angle),np.sin(angle)])
    check(len(boundaries(circle))>0,"circle counterexample")
    centers,noise = lloyd(rng.standard_normal((40,8)))
    other = ((rng.standard_normal((40,8))[:,None,:]-centers)**2).sum(-1).argmin(1)
    results = {}
    for name,a,b in (("onehot",lab,lab),("circle",circle,circle),("noise_copy",noise,noise),
                     ("noise_independent",noise,other)):
        results[name] = component(a[None],b[None])
        results[name]["changes"]=len(boundaries(a))
    for _ in range(100):
        x,y = rng.integers(0,8,size=(2,40))
        fast = component(x[None],y[None])
        check(len(match(boundaries(x),boundaries(y)))==fast["matches"],"match count")
    # Continuous between samples even on consecutive identical observations.
    # Smoothstep and bump both have zero derivative at the endpoints.
    def interpolant(u):
        p = u*u*(3-2*u)
        return (1-p)*data[:-1]+p*data[1:]+(u*(1-u))**2
    check(np.array_equal(interpolant(0),data[:-1]) and
          np.array_equal(interpolant(1),data[1:]) and
          np.any(interpolant(.5)[0]!=data[0]),"interpolation witness")
    src = .05*rng.standard_normal(64000)
    crop = src[3137:43137]
    copies = {"copy":src.copy(),"gain":.4*src,"crop":crop,"inverted_crop":-.4*crop,
              "independent":.05*rng.standard_normal(len(src))}
    flags = {k:duplicate(src,y) for k,y in copies.items()}
    check(all(r["linked"]==(k!="independent") for k,r in flags.items()),"duplicate screen")
    return dict(onehot_ari=adjusted_rand_score(truth,lab),rank_rejected=True,
                identical_f1=same["f1"], moved_f1=moved["f1"],fast_checks=100,
                continuous_interpolation_exact=True,examples=results,duplicates=flags)

if __name__=="__main__":
    with threadpool_limits(1):
        r = dict(metadata=metadata("unit_checks.py"),controls=control_suite())
        save("unit-checks.json",r)
        print("S1 passed", {k:d["changes"] for k,d in r["controls"]["examples"].items()})
