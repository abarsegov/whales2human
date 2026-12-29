"""Check what the primary threshold detects on this design under two specified generators."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fit import panels, Regression, pct


def main():
    train, test = panels()
    o, f = Regression(train, False), Regression(train, True)
    xo, to, tf = o.transform(train), o.transform(test), f.transform(test)
    motion = o.fit(train.y)
    aux = o.fit(train.a)
    rx, rt = train.a - xo@aux, test.a - to@aux
    print("A residual SD train and RMS test", *(f"{v:.6f}" for v in
          [np.sqrt(train.w@(rx**2)), np.sqrt(test.w@(rt**2))]))
    control = f.fit(xo@motion + 0.10*rx)
    assert abs(control[-1]/f.sd[-1] - .10) < 1e-8
    assert np.max(np.abs(tf@control - to@motion - .10*rt)) < 1e-8
    print("noiseless coefficient", format(control[-1]/f.sd[-1],".10f"))
    rng = np.random.Generator(np.random.PCG64(4786))
    n, m = len(rx), len(rt)
    for beta in (0., .10):
        draws = rng.normal(0,43,size=(500,n+m))
        y = (xo@motion + beta*rx)[:,None] + draws[:,:n].T
        target = (to@motion + beta*rt)[:,None] + draws[:,n:].T
        full = f.fit(y)
        mse_o = test.w @ ((target-to@o.fit(y))**2)
        mse_f = test.w @ ((target-tf@full)**2)
        s = 1-mse_f/mse_o
        count = int(((s>=.05) & (full[-1]>0)).sum())
        print("coefficient", beta, "S median 2.5 97.5",
              *(pct(q) for q in np.quantile(s,[.5,.025,.975],method="linear")),
              "above gate with positive slope", count, "/ 500")


if __name__ == "__main__":
    main()
