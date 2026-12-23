"""AW-02. python -I any_completion.py S19A.csv"""
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from any_wearer import p,baseline,observe
import numpy as np


def design(tr,cases,calls):
    encode = p.cues(calls,tr)
    return np.array([c.base()+(encode(c)[0],) for c in cases],float)


def solve(train,x,y):
    # All responses are columns. The centered and scaled predictors are shared.
    mu = x[train].mean(axis=0)
    sd = x[train].std(axis=0)
    sd[sd==0] = 1
    z = (x-mu)/sd
    a = z[train]
    center = y[train].mean(axis=0)
    gram = a.T@a+10*np.eye(a.shape[1])
    rhs = a.T@(y[train]-center)
    b = np.linalg.solve(gram,rhs)
    assert np.max(abs(gram@b-rhs))<1e-8
    return (center+z@b).clip(0,1),b[-1]/sd[-1]


def results(cases,calls,y,dev):
    tags = np.array([c.tag for c in cases])
    losses = np.full((len(cases),2,y.shape[1]),np.nan)
    flagged = np.zeros(len(cases),bool)
    for tag in dev+p.LATER:
        test = tags==tag
        tr = p.training(tag,dev)
        train = np.isin(tags,tr)
        assert not np.any(test&train)
        x = design(tr,cases,calls)
        flagged[test] = x[test,-1]>=p.FLAG_BITS
        for j,a in enumerate([x[:,:-1],x]):
            preds,_ = solve(train,a,y)
            losses[test,j] = (preds[test]-y[test])**2
    _,slope = solve(np.isin(tags,dev),design(dev,cases,calls),y)
    def panel(panel_tags):
        keep = np.isin(tags,panel_tags)
        yes = y[keep].sum(0)
        supported = ((yes>=5)&(keep.sum()-yes>=5)&(keep.sum()>=30)&
                     (len(set(tags[keep]))>=3)&(flagged[keep].sum()>=5))
        base,full = np.mean([losses[tags==tag].mean(0) for tag in panel_tags],axis=0)
        assert np.all(base>0)
        return 100*(1-full/base),supported
    return panel,slope


def check(cases,calls,y,dev,stats,slope):
    mask = [i for i,c in enumerate(cases) if c.tag in dev+p.LATER]
    subset = [cases[i] for i in mask]
    for col in (0,170,511):
        labels = {cases[i].a.row:int(y[i,col]) for i in mask}
        def outcome(c):
            return labels[c.a.row]
        rows = p.score(subset,calls,outcome,dev)
        for tags in (dev,p.LATER):
            block = [r for r in rows if r['tag'] in tags]
            g,ok = stats(tags)
            assert abs(g[col]-p.gain(block))<1e-7
            assert ok[col]==p.supported(block)
        expected = p.fit(subset,calls,dev,outcome)[2][1][1]
        assert abs(slope[col]-expected)<1e-8
    print('parent cross-checks passed',len(dev),'training dates')


def describe(label,stats,slope,dev):
    a,sa = stats(dev)
    b,sb = stats(p.LATER)
    reject = (sa&((a<=0)|(slope<=0)))|(sb&(b<=0))
    hurdle = sa&sb&(slope>0)&(a>=2)&(b>=2)
    print(label,'dev supported, later supported, reject, joint hurdles',
          sa.sum(),sb.sum(),reject.sum(),hurdle.sum())
    for name,x in [('development',a),('later',b),('training slope',slope)]:
        print(name,'min, max, all zero, all one, positive',
              *(f'{v:.8f}' for v in [min(x),max(x),x[0],x[-1]]),sum(x>0))
    print('both positive',sum((a>0)&(b>0)),'best common gain',max(np.minimum(a,b)))


def main(path):
    cases,calls = baseline(path)
    info = observe(cases,calls)
    states = [info[c.a.row][0] for c in cases]
    assert set(states)=={'covered yes','covered no','early evidence only','no follow-up'}
    unknown = np.array([s=='no follow-up' for s in states])
    fixed = np.array([int(s in ('covered yes','early evidence only')) for s in states])
    assert unknown.sum()==9 and fixed.sum()==140
    y = np.tile(fixed[:,None],(1,512)).astype(float)
    y[unknown] = np.array(list(product((0,1),repeat=9))).T
    assert len(np.unique(y.T,axis=0))==512
    for tags,n,a,u in [(p.DEV,163,113,6),(p.LATER,37,27,3)]:
        f = np.array([c.tag in tags for c in cases])
        assert (f.sum(),fixed[f].sum(),unknown[f].sum())==(n,a,u)
    print('cases, assignments',*y.shape)
    rest = tuple(tag for tag in p.DEV if tag!='061b')
    stats,slope = results(cases,calls,y,p.DEV)
    check(cases,calls,y,p.DEV,stats,slope)
    describe('full',stats,slope,p.DEV)
    kept = stats(p.LATER)[0].copy()
    describe('drop scored 061b only, slope still full',stats,slope,rest)
    assert np.array_equal(kept,stats(p.LATER)[0])
    stats,slope = results(cases,calls,y,rest)
    check(cases,calls,y,rest,stats,slope)
    describe('refit without 061b',stats,slope,rest)


if __name__=='__main__':
    main(Path(sys.argv[1]))
