"""Separate weighting in training, target grouping, and outcomes in T-380."""
from collections import defaultdict
import math
from pathlib import Path
from statistics import mean
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import actual as a
import onset as b


def independent(train,test,match):
    def design(keys):
        return np.array([o["features"]+([o["match"]] if match else []) for o in keys],float)
    x,z = design(train),design(test)
    mu,sd = x.mean(0),x.std(0)
    sd[sd==0] = 1
    def augment(v):
        return np.column_stack((np.ones(len(v)),(v-mu)/sd))
    reg = np.eye(x.shape[1]+1)[1:]
    y = np.r_[[o["y"] for o in train],np.zeros(len(reg))]
    w = np.linalg.lstsq(np.vstack((augment(x),reg)),y,rcond=None)[0]
    return augment(z)@w


def predict(m,rows,held):
    pred = []
    for cue in (None,"match"):
        ref = m.predict(m.fit(rows,cue),held,cue)
        check = independent(rows,held,cue)
        np.testing.assert_allclose(ref,check,atol=1e-7,rtol=0)
        pred.append(ref)
    return dict(zip((b.uid(o) for o in held),zip(*pred),strict=True))


def first(obs):
    seen = {}
    for x in sorted(obs,key=lambda o:(o["t"],o["aid"])):
        seen.setdefault((x["rec"],x["target"]),b.uid(x))
    return set(seen.values())


def grade(panel,ids,guess):
    folds = defaultdict(list)
    for x in panel:
        if b.uid(x) in ids:
            p,q = guess[b.uid(x)]
            folds[x["date"]].append(((p-x["y"])**2,(q-x["y"])**2))
    assert len(folds)==7
    avg = {k:[mean(v) for v in zip(*rows)] for k,rows in folds.items()}
    left,right = (mean(z) for z in zip(*avg.values()))
    gain = [v[0]-v[1] for v in avg.values()]
    other = mean(v[0]-v[1] for k,v in avg.items() if k!="20140429")
    return left,right,mean(gain),sum(g>0 for g in gain),other


def main(s01,s19):
    assert __debug__
    scores,_,source,_ = a.forward(Path(s01),Path(s19))
    m = sys.modules["match_latency"]
    changes = b.restore(scores,source,b.LINES)
    assert len(changes)==1
    uid,(time,turn) = next(iter(changes.items()))
    before = [dict(o,target=o["x"].row) for o in scores]
    after = [dict(o,target=turn,y=math.log(time-o["u"])) if b.uid(o)==uid else o for o in before]
    panel = {"old":before,"new":after}
    ids = {"all":set(map(b.uid,before)),"first0":first(before),"first1":first(after)}
    assert len(ids["first0"])==397
    print("first sizes, lost, added",*(len(ids[k]) for k in ("first0","first1")),
          sorted(ids["first0"]-ids["first1"]),sorted(ids["first1"]-ids["first0"]))
    print("training and grading: old or new outcome, all or first by 0 original or 1 updated keys")
    print("columns: baseline MSE, with match, difference, days positive, difference without Apr 29 in grading")
    grid = {}
    for name,rows in panel.items():
        for tr,keys in ids.items():
            pred = {}
            for day in sorted(set(r["date"] for r in rows)):
                train = [o for o in rows if o["date"]!=day and b.uid(o) in keys]
                held = [o for o in rows if o["date"]==day]
                pred.update(predict(m,train,held))
            assert set(pred)==ids["all"]
            for test,ev in panel.items():
                for method,subset in ids.items():
                    values = grade(ev,subset,pred)
                    grid[name,tr,test,method]=values
                    lp,lq,g,n,omit = values
                    print("grid",name,tr,test,method,f"{lp:.10f}",f"{lq:.10f}",f"{g:.10f}",n,f"{omit:.10f}")
    for tr,values in (("all",(.53126503,.53285994)),("first0",(.59055503,.59153935))):
        np.testing.assert_allclose(grid["old",tr,"old",tr][:2],values,atol=1e-8,rtol=0)
    target = next(r for r in before if b.uid(r)==uid)
    assert target["date"]=="20140429" and uid in ids["first0"]
    base,full = target["base"],target["full"]
    contribution = 2*(full-base)*(math.log(time-target["u"])-target["y"])
    for k,expected in (("all",(-.0015949086,-.0037572963)),("first0",(.0034739501,-.0030132129))):
        g = [grid["old","all",v,k][2] for v in ("old","new")]
        np.testing.assert_allclose(g,expected,atol=1e-8,rtol=0)
        size = sum(r["date"]==target["date"] and b.uid(r) in ids[k] for r in before)
        assert abs(g[1]-g[0]-contribution/(7*size))<1e-10
        print("leverage",k,"date n",size,"one change",f"{contribution:.10f}","weighted",f"{g[1]-g[0]:.10f}")
    for k in ("old","new"):
        for t in ("all","first0" if k=="old" else "first1"):
            stat = grid[k,t,k,t]
            print("consistent",k,t,f"{stat[2]:.10f}",stat[3],"without date",f"{stat[4]:.10f}")
    print("all folds agree with independent augmented least squares and one-loss accounting")


if __name__=="__main__":
    main(*sys.argv[1:])
