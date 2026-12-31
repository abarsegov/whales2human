"""Pin the upstream reduction and reproduce its scored views before extending."""
import ast
from collections import Counter,defaultdict
import hashlib
from pathlib import Path
from statistics import mean
import subprocess
from types import SimpleNamespace

import numpy as np

SOURCE = "5985fef332fabe0bc2a63147053cbec22c58e10a:experiments/recheck-pacific-bearing-bend/score.py"
DIGEST = "1c3f8a2cb3af4590a0239ec65b3c7195dd0e2278"


def upstream():
    data = subprocess.check_output(["git","show",SOURCE],cwd=Path(__file__).resolve().parent)
    if hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()!=DIGEST:
        raise ValueError("scorer revision")
    # Only the audited definitions. No command line, output writer or module startup.
    keep = {"git_show","table","inputs","group_dates","wrap","minutes","history",
            "directional_repeat","reconstruct","cholesky_solve","variables","fit",
            "cross_validate","panels"}
    tree = ast.parse(data)
    tree.body = [node for node in tree.body if isinstance(node,(ast.Import,ast.ImportFrom,ast.Assign))
                 or (isinstance(node,ast.FunctionDef) and node.name in keep)]
    ns = {}
    exec(compile(tree,SOURCE,"exec"),ns)
    assert keep <= ns.keys()
    return SimpleNamespace(**ns)


def own_fit(train,test,j):
    # Independently fit by weighted augmented least squares instead of normal equations.
    groups=Counter(r["run"] for r in train)
    w=np.array([1/groups[r["run"]] for r in train])
    def design(rr):
        return np.array([r["features"] + ([r["added"][j-1]] if j else []) for r in rr],float)
    x,z=design(train),design(test)
    y=np.array([r["y"] for r in train])
    center=np.average(x,axis=0,weights=w)
    const=np.ptp(x,axis=0)==0
    sd=np.sqrt(np.average((x-center)**2,axis=0,weights=w))
    sd[const]=1
    X=(x-center)/sd
    Z=(z-center)/sd
    X[:,const]=0
    Z[:,const]=0
    mu=np.average(y,weights=w)
    def coefficients(m):
        a=np.vstack((m*np.sqrt(w[:,None]),np.eye(m.shape[1])))
        b=np.r_[np.sqrt(w)*(y-mu),np.zeros(m.shape[1])]
        return np.linalg.lstsq(a,b,rcond=None)[0]
    beta=coefficients(X)
    if j and beta[-1]<0:
        beta=np.r_[coefficients(X[:,:-1]),0.]
    return mu+Z@beta


def describe(rows):
    a=Counter(r["run"] for r in rows)
    issues={r["key"][:5] for r in rows}
    return len(rows),len(issues),len(a)


def forecast(verbose=False):
    assert __debug__
    src=upstream()
    pairs,clicks=src.inputs()
    assert len(pairs)==430
    known,attr,audit=src.reconstruct(pairs,clicks)
    assert attr==dict(history=1514,separation=26,scored=137,target=43)
    assert len(audit)==1720
    orig=src.cross_validate(known)
    summary=src.panels(orig,bootstrap=False)
    assert describe(orig)==(137,88,18)
    assert [round(v,6) for v in summary["all"]["losses"]]==[.245313,.246715,.246429,.246523]
    assert summary["opposite"]["groups"]==5 and summary["near"]["groups"]==17
    assert round(summary["opposite"]["gains"]["rotation"]["gain"],6)==.001740
    truth={r["key"]:r for r in orig}
    assert len(truth)==137
    dates=src.group_dates(pairs)
    minutes={k:src.minutes(v) for k,v in clicks.items()}
    issued=[]
    seen={}
    for key,status in audit:
        site,stamp,a,b,cut,sender,target=key
        idx=cut//60
        A,B=(minutes.get((site,stamp,t),[None]*10) for t in (sender,target))
        reason,feat=src.history(site,A[:idx],B[:idx],idx)
        if feat is None:
            assert reason==status
            continue
        assert (reason,feat)==src.history(site,A,B,idx)
        outcome=(site,stamp,cut,target)
        y=None if B[idx] is None else src.wrap(B[idx][0]-feat["bearing_b"])
        state=(feat["bearing_b"],y)
        assert seen.setdefault(outcome,state)==state
        assert (status=="target")== (y is None)
        assert (key in truth)==(y is not None)
        if y is not None:
            assert y==truth[key]["y"]
        issued.append(dict(key=key,run=dates[stamp[:8]],outcome=outcome,y=y,**feat))
    assert len(issued)==180
    deviation=0.
    for group in sorted({r["run"] for r in issued}):
        train=[r for r in known if r["run"]!=group]
        test=[r for r in issued if r["run"]==group]
        assert train
        for j in range(4):
            predict=src.fit(train,j)
            check=own_fit(train,test,j)
            for r,answer in zip(test,check,strict=True):
                value=predict(r)
                deviation=max(deviation,abs(src.wrap(value-answer)))
                if r["y"] is not None:
                    assert abs(src.wrap(value-truth[r["key"]]["predictions"][j]))<1e-10
                r.setdefault("pred",[]).append(value)
    assert deviation<1e-7
    if verbose:
        print("verified input tables 31, pairs",len(pairs),"attempts",len(audit))
        print("attrition",sorted(attr.items()))
        print("directed, pair-cut, group counts scored",*describe(orig),"issued",*describe(issued))
        print("observed MAE own projected rotation older",*(f"{x:.9f}" for x in summary["all"]["losses"]))
        print("opposite gain over rotation",f"{summary['opposite']['gains']['rotation']['gain']:.9f}")
        print("independent ridge maximum wrapped difference below 1e-7",deviation<1e-7)
        missing=Counter(r["outcome"] for r in issued if r["y"] is None)
        print("unsupported views and distinct targets",sum(missing.values()),len(missing))
    return issued


if __name__=="__main__":
    forecast(True)
