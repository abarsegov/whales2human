"""All nonoverlap schedules for T-5371. Each B tag keeps a single phase."""
from pathlib import Path
import importlib.util
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("history",Path(__file__).with_name("history.py"))
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
NAMES = ("M0","M1","stale","ascent")
EFFECTS = ("sound","vs_stale","ascent")


def effects(ll):
    return ll[..., [0,2,1]]-ll[..., [1,1,3]]


def cache(rows):
    dates = np.array([r["key"][0] for r in rows])
    tags = sorted({r["key"][2] for r in rows})
    idx = np.array([tags.index(r["key"][2]) for r in rows])
    parity = np.array([int(not r["even"]) for r in rows])
    times = np.array([r["key"][3] for r in rows])
    assert len(tags)==13 and all(r["covered"] for r in rows)
    bits = (np.arange(2**len(tags))[:,None]>>np.arange(len(tags)))&1
    take = bits[:,idx]==parity
    assert (take.sum(axis=0)==len(bits)//2).all()
    assert take[0].sum()==242 and np.array_equal(take[0],parity==0)
    days = sorted(set(dates))
    n_tags = np.zeros(len(days),int)
    for k,b in enumerate(tags):
        records = idx==k
        keys = {tuple(r["key"][:3]) for r,ok in zip(rows,records) if ok}
        assert len(keys)==1
        n_tags[days.index(next(iter(keys))[0])] += 1
        for phase in (0,1):
            selected = np.sort(times[records & (parity==phase)])
            assert selected.size and (np.diff(selected)>=120000).all()
    raw = np.array([r["x"] for r in rows],float)
    old = np.array([r["old"] for r in rows],float)
    cue = np.array([[r["cue"]] for r in rows],float)
    y = np.array([r["y"] for r in rows])
    print("schedules min max rows per schedule",len(bits),min(take.sum(1)),max(take.sum(1)))
    return dates,days,tags,idx,parity,n_tags,bits,take,raw,old,cue,y


def grid(p,rows):
    dates,days,tags,idx,parity,n_tags,bits,take,raw,old,cue,y = cache(rows)
    full = np.zeros((len(days),len(bits),4))
    fixed = np.zeros_like(full)
    train_only = np.zeros_like(full)
    dense = np.zeros((len(days),4))
    fits = 0
    for j,day in enumerate(days):
        test = dates==day
        other = ~test
        co = np.flatnonzero(other)
        target = np.flatnonzero(test)
        active = np.unique(idx[test])
        inactive = np.unique(idx[other])
        assert len(active)==n_tags[j] and not set(active)&set(inactive)
        # Full held-day weights preserve the original within-pair row counts.
        equal = h.weights([rows[i] for i in target])
        # Recompute these denominators over retained test decisions.
        pick = take[:,test].astype(float)
        for k in active:
            m = idx[test]==k
            pick[:,m] /= pick[:,m].sum(1)[:,None]*len(active)
        assert abs(pick.sum(1)-1).max()<1e-12 and abs(equal.sum()-1)<1e-12
        all_x = np.c_[raw,old,cue]
        fixed_weights = 1./((len(days)-1)*n_tags[[days.index(d) for d in dates[other]]])

        def refit(mask):
            cnt = np.bincount(idx[co[mask]],minlength=len(tags))
            assert np.all(cnt[inactive]>0)
            w = fixed_weights[mask]/cnt[idx[co[mask]]]
            assert abs(w.sum()-1)<1e-12
            select = np.r_[co[mask],target]
            tr = np.arange(len(select))<mask.sum()
            yy = y[select]
            assert yy[tr].min()==0 and yy[tr].max()==1
            z = h.standard(all_x[select],tr,w)
            squares = h.standard(z[:,p.SQUARES]**2,tr,w)
            m0 = np.c_[np.ones(len(select)),z[:,:13],z[:,19:29],squares]
            m1 = np.c_[m0,z[:,13:19]]
            inputs = (m0,m1,np.c_[m0,z[:,29:35]],np.c_[m1,z[:,35]])
            pred = np.column_stack([h.newton(x,yy,tr,w) for x in inputs])
            return -np.log(np.where(y[test,None]==1,pred,1-pred))

        losses = refit(np.ones(len(co),bool))
        dense[j] = equal@losses
        fixed[j] = pick@losses
        # Every code fixes all training phases and omits every test bit.
        code = bits[:,inactive]@(1<<np.arange(len(inactive)))
        order = np.argsort(code)
        blocks = order.reshape(1<<len(inactive),1<<len(active))
        assert np.all(code[blocks]==np.arange(len(blocks))[:,None])
        for block in blocks:
            retained = take[block[0],co]
            assert np.all(take[np.ix_(block,co)]==retained)
            cost = refit(retained)
            full[j,block] = pick[block]@cost
            train_only[j,block] = equal@cost
            fits += 1
    assert np.max(abs(h.scores(p,rows,NAMES)[1]-dense))<1e-10
    print("training sets excluding dense",fits)
    for index in (0,len(bits)-1,2730,5461):
        sub = [r for r,ok in zip(rows,take[index]) if ok]
        truth = h.scores(p,sub,NAMES)[1]
        assert np.max(abs(truth-full[:,index]))<1e-10
    even = effects(full[:,0]).mean(axis=0)
    assert round(even[0],9)==-.012321022 and round(even[2],6)==-.002994
    print("checked dense plus four schedules")
    return tags,bits,effects(dense),[effects(t) for t in (full,fixed,train_only)]


def describe(name,t,bits,tags):
    print(name,"min median mean max even odd positive material material5")
    mu = t.mean(axis=0)
    okay = (t>0).sum(axis=0)>=5
    for j,label in enumerate(EFFECTS):
        a = mu[:,j]
        print(label,h.show([a.min(),np.median(a),a.mean(),a.max(),a[0],a[-1]]),
              int(sum(a>0)),int(sum(a>=.005)),int(sum((a>=.005)&okay[:,j])))
        increments = np.array([a[b==1].mean()-a[b==0].mean() for b in bits.T])
        ranks = np.argsort(-abs(increments),kind="stable")
        for rank,k in enumerate(ranks):
            print("phase",label,rank+1,tags[k],f"{increments[k]:.9f}")
    print("joint positive material material5",
          *(int(z.sum()) for z in ((mu[:,:2]>0).all(axis=1),(mu[:,:2]>=.005).all(axis=1),
              ((mu[:,:2]>=.005)&okay[:,:2]).all(axis=1))))


def main(script):
    p = h.reader(script)
    rows,_ = h.design(p,p.load()[0])
    tags,bits,original,results = grid(p,rows)
    print("dense sound vs_stale ascent",h.show(original.mean(axis=0)))
    for key,t in zip(("refit","test_only","train_only"),results):
        describe(key,t,bits,tags)


if __name__ == "__main__":
    main(*sys.argv[1:])
