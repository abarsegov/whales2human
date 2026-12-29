"""Post hoc decomposition in millionths of squared log acceleration."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import model as m
import primary as p
import independent as alt
from transition import gate


def changes(first,second):
    # First supplies all measurements. Second supplies the age in column 17.
    assert list(first)==list(second)
    return {i:(d,b,t,np.r_[x[:-1],second[i][3][-1]],y)
            for i,(d,b,t,x,y) in first.items()}


def omit(data):
    return {i:(d,b,t,x[:-1],y) for i,(d,b,t,x,y) in data.items()}


def score(label, data):
    pred = m.predict(data)
    other = alt.predict(data)
    assert set(pred)==set(other)
    assert max(np.max(np.abs(pred[i]-other[i])) for i in pred)<1e-8
    val = m.by_date(data,pred)
    avg = val.mean(0)
    print(label,len(data),*(f"{z:.9f}" for z in avg),*(f"{z:+.7f}" for z in p.savings(avg)),
          *(f"{1e6*(avg[0]-a):+.5f}" for a in avg[1:]))
    return val*1e6


def parts(z):
    # final columns: adapted loss change, recent loss change, older loss
    # change, recent saving change and older saving change.
    return np.column_stack((z,z[:,:1]-z[:,1:]))


def report(key,z):
    delta = parts(z)
    for name,rows in [("all",range(6)),("182",[1]),("other5",[0,2,3,4,5])]:
        v = delta[list(rows)].sum(0)/6
        print(key,name,*(f"{x:+.6f}" for x in v))
    return delta.mean(0)


def run():
    full_left, left, right, full_right = gate()
    print("mode n adapted recent older recent% older% D_recent D_older")
    full0 = score("full_left",full_left)
    a = score("common_left",left)
    b = score("lag_alone",changes(left,right))
    c = score("measurements_alone",changes(right,left))
    d = score("common_right",right)
    full1 = score("full_right",full_right)
    score("omit_lag_left",omit(left))
    score("omit_lag_right",omit(right))
    own0 = score("B_only_left",p_only(left))
    own1 = score("B_only_right",p_only(right))
    np.testing.assert_allclose(own0,own1,rtol=0,atol=1e-7)
    print("contributions in millionths, each group carries 1/6 even when printed alone")
    print("step dates d_adapted d_recent d_older d_Drecent d_Dolder")
    remove = report("remove",a-full0)
    lag = report("age",((b-a)+(d-c))/2)
    sensor = report("values",((c-a)+(d-b))/2)
    add = report("add",full1-d)
    total = report("total",full1-full0)
    np.testing.assert_allclose(lag+sensor+remove+add,total,atol=1e-7,rtol=0)
    assert total[3]>0
    alone = p.savings(a.mean(0))[0] < 0 < p.savings(b.mean(0))[0]
    print("age share of total recent D change",f"{lag[3]/total[3]:+.7f}")
    print("age alone flips sign",bool(alone),"both criteria pass",bool(alone and lag[3]>=total[3]/2))


def p_only(panel):
    return {i:(d,b,t,x[8:16],y) for i,(d,b,t,x,y) in panel.items()}


if __name__=="__main__":
    run()
