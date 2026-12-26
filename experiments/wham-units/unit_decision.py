"""Peleng S3. Feature-level synthetic replay: python -I -B unit_decision.py"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import json
import math
import numpy as np
from sklearn.metrics import adjusted_rand_score
from threadpoolctl import threadpool_limits
from unit_checks import (check,metadata,save,FAMILIES,VIEWS,stability,states,
                         component,boundaries)
from unit_probes import fit

N = 25
BASE = ("P0","P1","A","AQ","D","B0","KB0")
QREF = BASE+("C","KC","CS")
CONTRASTS = ("C","Q")
MARGIN = .02

def generate(family,index,matrix):
    rng = np.random.default_rng([26122653,family,index])
    def normal(*shape):
        return rng.normal(size=shape)
    truth=None
    if family==0:
        truth=np.stack([states(rng,40) for _ in range(N)])
        z=(8*np.eye(8)[truth]-1)/np.sqrt(7)
    elif family==1:
        start=rng.uniform(0,2*np.pi,(N,1))
        rate=rng.choice([-1,1],size=(N,1))*rng.uniform(.08,.24,(N,1))
        theta=(start+rate*np.arange(40))[:,:,None]*np.arange(1,5)
        z=np.concatenate((np.cos(theta),np.sin(theta)),axis=2)*np.sqrt(2)
    else:
        z=normal(N,40,8)
    if family<2:
        means=z.reshape(N,4,10,8).mean(axis=2).reshape(N,32)
        pairs=np.einsum("nti,ntj->nij",z[:,:-1],z[:,1:]).reshape(N,64)/39
        expected=np.c_[means,pairs] @ matrix
        y=expected+.05*normal(N,40)
        rev_y=expected+.05*normal(N,40)
    else:
        y,rev_y=normal(N,40),normal(N,40)
    # Independent nuisance channels. H preserves underlying Z across sensors.
    def make(signal,sd,target):
        return dict(H=signal+sd*normal(N,40,8), D=normal(N,40,8), A=normal(N,100,8),y=target)
    main=make(z,.06,y)
    earlier=make(z,.08,y)
    receiver=make(z,.10,rev_y)
    bg=normal(N,40,8)
    background=make(bg,.06,normal(N,40))
    bg2=make(bg,.10,normal(N,40))
    def rms(x):
        return np.sqrt(np.mean(x*x,axis=(1,2),keepdims=True))
    added={"y":y}
    for key in ("H","A","D"):
        x,noise=main[key],background[key]
        added[key]=x+noise*(rms(x)/rms(noise))*10**(-6/20)
    ratio=float(np.linalg.norm(main["H"])/np.linalg.norm(background["H"]))
    return dict(clean=main,earlier=earlier,receiver=receiver,added=added,
                background=background,background_receiver=bg2,ratio=ratio,
                truth=truth,number=index)

def inventory(labels):
    # Runs starting or ending at an interior edge never count.
    durations=[[] for _ in range(8)]
    for x in labels:
        b=boundaries(x)
        for i,j in zip(b,b[1:]):
            durations[int(x[i])].append(j-i)
    return dict(count=[len(v) for v in durations],
                occupancy=np.bincount(labels.ravel(),minlength=8).tolist(),
                durations=durations)

def recurring(train,valid,simulation):
    def hits(group):
        return (np.array([k["count"] for k in group])>=2).sum(0)
    a,b=hits(train),hits(valid)
    good=(2*a>=len(train))&(2*b>=len(valid))
    out={"train":a.tolist(),"test":b.tolist()}
    if simulation:
        a,b=hits(valid[:12]),hits(valid[12:])
        good &= (a>=4)&(b>=4)
        out.update(strata=[a.tolist(),b.tolist()])
    out.update(ids=np.flatnonzero(good).tolist(),passed=bool(good.sum()>=4))
    return out

def loss_row(pred,y,active):
    losses={k:float(np.mean((v-y)**2)) for k,v in pred.items()}
    check(all(math.isfinite(v) for v in losses.values()),"nonfinite loss")
    out={"loss":losses}
    for h,pool in (("C",BASE),("Q",QREF)):
        if h not in active:
            continue
        winner=min(pool,key=losses.get)
        b=losses[winner]
        out[h]=dict(best=winner,gain=(1-losses[h]/b if b>1e-12 else 0.))
    return out

def evaluate(model,item,active):
    report=dict(number=item["number"],rms=item["ratio"],views={},stability={})
    labels={}
    for name in ("clean",*VIEWS,"background","background_receiver"):
        if name=="background_receiver" and "Q" not in active:
            continue
        a=item[name]
        # Keep the target out of the prediction call.
        preds,labels[name]=model.predict({k:v for k,v in a.items() if k!="y"})
        if "Q" not in active:
            preds = {k:v for k,v in preds.items() if k in BASE+("C",)}
        y=model.standard_y(a["y"])
        if name!="background_receiver":
            report["views"][name]=loss_row(preds,y,active)
        if name=="clean":
            report["views"]["rotated"]=loss_row(preds,np.roll(y,-12,axis=0),active)
    if "Q" in active:
        clean=labels["clean"]
        report["inventory"]=inventory(clean)
        for v in VIEWS:
            report["stability"][v]=component(clean,labels[v])
        report["background_stability"]=component(labels["background"],labels["background_receiver"])
        report["cuts"]=int(np.count_nonzero(np.diff(clean,axis=1)))
        report["truth"]=None
        if item["truth"] is not None:
            truth=item["truth"]
            report["truth"]={"ari":float(adjusted_rand_score(truth.ravel(),clean.ravel())),
                             "boundary":component(clean,truth)}
    for k in active:
        g=report["views"]["clean"][k]["gain"]
        report[k]=dict(vote=g>MARGIN,
                       differences={v:g-report["views"][v][k]["gain"]
                                    for v in ("background","rotated")})
    return report

def fold(items,train,test,simulation,active):
    check(not set(train)&set(test),"shared components")
    inputs={k:np.concatenate([items[i]["clean"][k] for i in train])
            for k in ("A","D","H","y")}
    model=fit(inputs)
    check(model.hidden_error is None,"invalid partition, no replacement")
    if "Q" not in active:
        model.hidden_codes=None
        model.probes={k:v for k,v in model.probes.items() if k in BASE+("C",)}
        return [evaluate(model,items[i],active) for i in test],dict(training=list(train),test=list(test))
    labels=model.hidden_codes.labels(inputs["H"]).reshape(len(train),N,40)
    train_inv=[inventory(x) for x in labels]
    rows=[evaluate(model,items[i],active) for i in test]
    recurrence=recurring(train_inv,[r["inventory"] for r in rows],simulation)
    return rows,dict(training=list(train),test=list(test),recurrence=recurrence)

def med(x):
    return float(np.median(x))

def vote_tail(n,v):
    return sum(math.comb(n,i) for i in range(v,n+1))/2**n

def decision(rows,fold_info,simulation,active):
    rows=sorted(rows,key=lambda r:r["number"])
    n=len(rows)
    check(n==(24 if simulation else 16) and len({r["number"] for r in rows})==n,"group count")
    out=dict(contrasts={})
    if "Q" in active:
        views={v:stability([r["stability"][v] for r in rows]) for v in VIEWS}
        bg=med([r["background_stability"]["excess"] for r in rows])
        gap=views["receiver"]["excess"]-bg
        stable=all(v["pass"] for v in views.values())
        seq=[d for r in rows for group in r["inventory"]["durations"] for d in group]
        out=dict(views=views,recurrence=[f["recurrence"]["ids"] for f in fold_info],
                 stable=stable,receiver_minus_background=gap,
                 median_cuts_per_window=med([r["cuts"]/N for r in rows]),
                 median_interior_run_bins=med(seq) if seq else None,
                 contrasts={})
        if rows[0]["truth"] is not None:
            out.update(median_ari=med([r["truth"]["ari"] for r in rows]),
                       median_truth_f1=med([r["truth"]["boundary"]["f1"] for r in rows]))
    order=sorted(range(n),key=lambda i:(rows[i]["rms"],rows[i]["number"]))
    for k in active:
        def values(v):
            return np.array([r["views"][v][k]["gain"] for r in rows])
        plus=values("clean")
        votes=int((plus>MARGIN).sum())
        rms=[med(plus[order[:n//2]]),med(plus[order[n//2:]])]
        null={v:med(values(v)) for v in ("rotated","background")}
        delta={v:med(plus-values(v)) for v in null}
        perturb={v:med(values(v)) for v in VIEWS}
        gates={"votes":votes>=(18 if simulation else 11),"median":med(plus)>MARGIN,
               "rms_halves":min(rms)>0,"perturbations":min(perturb.values())>0,
               "negative_gain":max(null.values())<MARGIN,"negative_difference":min(delta.values())>0}
        if k=="Q":
            gates.update(transition=stable,above_background=gap>=.1,
                         recurrence=all(f["recurrence"]["passed"] for f in fold_info))
        stats=dict(n=n,votes=votes,median=med(plus),rms=rms,negative_gain=null,
                   paired_delta=delta,perturbations=perturb)
        if simulation:
            strata=[med(plus[:12]),med(plus[12:])]
            drop=[np.delete(plus,i) for i in range(n)]
            worst=max(vote_tail(n-1,int((x>MARGIN).sum())) for x in drop)
            gates.update(strata=min(strata)>0,leave_one_out=worst<=.025)
            stats.update(strata=strata,tail=vote_tail(n,votes),worst_drop_tail=worst,
                         median_interval=sorted(plus.tolist())[6:18:11],
                         drop_medians=[med(x) for x in drop])
        stats.update(pass_all=all(gates.values()),failed=[g for g,v in gates.items() if not v])
        out["contrasts"][k]=stats
    return out

def run_family(f,matrix):
    components=[generate(f,i,matrix) for i in range(16)]
    rows,folds=[],[]
    for j in range(4):
        train=[i for i in range(16) if i%4!=j]
        hold=list(range(j,16,4))
        r,info=fold(components,train,hold,False,CONTRASTS)
        rows.extend(r)
        folds.append(info)
    dev=decision(rows,folds,False,CONTRASTS)
    out=dict(dev=dev,simulation=None,advanced=[k for k in CONTRASTS if dev["contrasts"][k]["pass_all"]])
    ledger=dict(development=rows,folds=folds)
    if out["advanced"]:
        components.extend(generate(f,i,matrix) for i in range(16,40))
        followup,info=fold(components,list(range(16)),list(range(16,40)),True,out["advanced"])
        out["simulation"]=decision(followup,[info],True,out["advanced"])
        ledger.update(simulation=followup,new_fit=info)
    passed=[]
    if out["simulation"]:
        passed=[k for k,v in out["simulation"]["contrasts"].items() if v["pass_all"]]
    out["passed"]=passed
    out["classification"]="discrete" if "Q" in passed else ("continuous" if "C" in passed else "neither")
    out["expected"]=("discrete","continuous","neither")[f]
    out["hit"]=out["classification"]==out["expected"]
    save("ledger-"+FAMILIES[f]+".json",ledger)
    return out

def main():
    check(json.loads((ROOT/"unit-checks.json").read_text(encoding="utf8"))["controls"]["rank_rejected"],
          "S1 must pass first")
    report=dict(metadata=metadata("unit_decision.py"),families={})
    matrix=np.random.default_rng(26122654).normal(size=(96,40))/np.sqrt(96)
    for f,name in enumerate(FAMILIES):
        out=run_family(f,matrix)
        report["families"][name]=out
        print(name, "advanced",out["advanced"],"classification",out["classification"],flush=True)
    report["discriminates"]=all(v["hit"] for v in report["families"].values())
    save("unit-decision.json",report)

if __name__=="__main__":
    with threadpool_limits(1):
        main()
