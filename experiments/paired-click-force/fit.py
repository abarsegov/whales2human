"""FL49. Date-held prediction, ordinary weighted normal equations."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit


def bins(days,joint):
    return np.minimum(days,2) if joint else days


def weights(days,joint):
    each = Counter(days)
    grouped = Counter(bins(np.array(list(each)),joint))
    return np.array([1 / (len(grouped)*grouped[g]*each[d])
                     for d,g in zip(days,bins(days,joint))])


def predict(x,y,days,joint=False,verify=True):
    # y can have one column per calibration panel.
    pred = np.zeros_like(y,dtype=float)
    g = bins(days,joint)
    assert len(set(g)) >= 2
    for k in np.unique(g):
        te = g==k
        tr = ~te
        xx = x[tr]
        yy = y[tr].reshape(tr.sum(),-1)
        w = weights(days[tr],joint)
        mu = w@xx
        scale = np.sqrt(w@((xx-mu)**2))
        scale[np.ptp(xx,axis=0)==0] = 1
        z = (xx-mu)/scale
        b = w@yy
        design = z.T*w
        co = np.linalg.solve(design@z + np.eye(x.shape[1])*.01, design@(yy-b))
        pred[te] = (b+((x[te]-mu)/scale)@co).reshape(pred[te].shape)
    if verify:
        alt = audit.oof(x,y,days,joint)
        np.testing.assert_allclose(pred,alt,rtol=1e-8,atol=1e-8)
    return pred


def estimate(x, fresh, old, y, days, joint=False):
    methods = [x,np.column_stack((x,fresh)),np.column_stack((x,old))]
    pred = np.column_stack([predict(z,y,days,joint) for z in methods])
    loss = (pred-y[:,None])**2
    return weights(days,joint)@loss, loss


def show(label, scores):
    print(label,"MSE",*("%.8f"%v for v in scores),"gain %",
          *("%.5f"%(100*(1-v/scores[0])) for v in scores[1:]))
