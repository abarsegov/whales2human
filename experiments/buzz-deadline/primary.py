"""Predeclared 15-second deadline. Refit the complete model on common rows."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import model as m


def matched(*groups):
    keys = set.intersection(*(set(g) for g in groups))
    for i in keys:
        assert all(g[i][:3]==groups[0][i][:3] and np.array_equal(g[i][4],groups[0][i][4])
                   for g in groups)
    return [{i:r for i,r in g.items() if i in keys} for g in groups]


def savings(v):
    return 100*(1-v[...,1:]/v[...,:1])


def rows(v):
    return np.vstack([v.mean(0),(v.sum(0)-v)/(len(v)-1)])


def fit(data):
    return m.by_date(data,m.predict(data))


def evaluate(label,data,detail=False):
    loss = fit(data)
    means = rows(loss)
    rates = savings(means)
    wins = int(np.sum(loss[:,0]>loss[:,1]))
    ahead = int(np.sum(loss[:,2]>loss[:,1]))
    meets = (rates[0,0]>=1 and rates[0,0]>rates[0,1] and wins>=4 and
             np.all(rates[1:,0]>0) and np.all(rates[1:,0]>rates[1:,1]))
    print(label,len(data),int(sum(v[4][1] for v in data.values())),
          *(f"{z:.9f}" for z in means[0]),*(f"{z:+.6f}" for z in rates[0]),wins,ahead,"pass" if meets else "fail")
    if detail:
        print("  date recent% older% without_date_recent% without_date_older%")
        for d,one,without in zip(m.DATES,savings(loss),rates[1:]):
            print(" ",d,*(f"{x:+.6f}" for x in np.r_[one,without]))
    return loss


def report(before,after,counts):
    print("direction lag_s nominal recent lag_lt15s after15 recent common removed added common_with_new_boundary")
    for d,a,b in m.directions():
        x = {i for i,r in before.items() if r[1]==b}
        y = {i for i,r in after.items() if r[1]==b}
        ages = {before[i][3][-1] for i in x}
        assert len(ages)==1
        old = ages.pop()
        late = sum(before[i][3][-1]<15 for i in x)
        move = sum(before[i][3][-1]!=after[i][3][-1] for i in x & y)
        assert move == (len(x & y) if old < 15 else 0)
        print(a,b,f"{old:.3f}",len(x),int(sum(before[i][4][1] for i in x)),
              late,len(y),int(sum(after[i][4][1] for i in y)),len(x&y),len(x-y),len(y-x),move)
    print("At 15 s",sorted(sum(counts.values(),Counter()).items()))
    print("Total too late",sum(int(x[3][-1]<15) for x in before.values()),
          "removed",len(before.keys()-after.keys()),"added",len(after.keys()-before.keys()))
    for i in before.keys() & after.keys():
        assert np.array_equal(before[i][3][8:16],after[i][3][8:16])
    common0,common15 = matched(before,after)
    print("mode n recent adapted_mse recent_mse older_mse recent% older% win_base win_old rule")
    raw = evaluate("nominal",before,True)
    guarded = evaluate("deadline15",after,True)
    start = evaluate("common0",common0,True)
    end = evaluate("common15",common15,True)
    # This is a telescoping decomposition along the specified path.
    v = [savings(q.mean(0))[0] for q in (raw,start,end,guarded)]
    print("change_pp remove_rows refit_history add_rows total")
    print(*(f"{z:+.7f}" for z in [*np.diff(v),v[-1]-v[0]]))


if __name__ == "__main__":
    tracks,nominal = m.replay()
    report(nominal,*m.select(tracks,15000))
