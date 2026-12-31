"""FL85. Why the same repeat-buzz probabilities can give opposite score gains."""
from collections import Counter, defaultdict
from hashlib import sha1, sha256
from math import exp, fsum, log, log1p
from pathlib import Path
import sys
import types

import numpy as np


def acquire(folder, module, pin):
    raw = (Path(folder)/(module+'.py')).read_bytes().replace(b'\r\n', b'\n')
    if sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest() != pin:
        raise ValueError('unexpected '+module)
    obj = sys.modules[module] = types.ModuleType(module)
    exec(compile(raw, module+'.py','exec'), obj.__dict__)
    return obj


def logistic(z):
    return 1/(1+exp(-z))


def refit(X, y, T):
    # Independent IRLS with a rectangular least-squares solve, not normal equations.
    mu, sd = X.mean(axis=0), X.std(axis=0)
    sd[sd<1e-10] = 1
    a = np.column_stack([np.ones(len(X)),(X-mu)/sd])
    penalty = np.eye(a.shape[1])[1:] * np.sqrt(10.)
    beta = np.zeros(a.shape[1])
    for i in range(65):
        eta = a @ beta
        p = 1/(1+np.exp(-eta))
        grad = a.T @ (p-y) + penalty.T @ (penalty @ beta)
        if max(abs(grad)) < 1e-9:
            break
        w = np.sqrt(p*(1-p))
        lhs = np.vstack([w[:,None]*a,penalty])
        rhs = np.r_[w*eta+(y-p)/w, np.zeros(len(penalty))]
        beta = np.linalg.lstsq(lhs, rhs, rcond=None)[0]
    else:
        raise ValueError('fit check failed')
    return beta[0]+((T-mu)/sd) @ beta[1:]


def confirm(fc, panel, subset):
    scores = fc.evaluate(panel, subset=subset, rotation=False)
    for held in sorted(fc.PAIR):
        train = [r for r in panel.rows if r.key in scores and r.pair != held]
        test = [r for r in panel.rows if r.key in scores and r.pair == held]
        X = np.array([r.design() for r in train])
        T = np.array([r.design() for r in test])
        c = refit(X, np.array([panel.y[r.key] for r in train]), T)
        q = refit(X, np.array([r.x for r in train]), T)
        for r,v,u in zip(test,c,q):
            h = scores[r.key]
            assert abs(h['eta']-v)<1e-8 and abs(h['q']-logistic(u))<1e-8
    return list(scores.values())


def gains(c,f,y):
    # Oriented integral. The extra log weight is >=0 on either half.
    def both(u,v):
        if y:
            a = log(v)-log(u)
        else:
            a = log1p(-v)-log1p(-u)
        b = (u-y)**2-(v-y)**2
        return a,b,a-2*b
    a,b,_ = both(c,f)
    low = both(min(c,.5),min(f,.5))[2]
    high = both(max(c,.5),max(f,.5))[2]
    assert abs(a-2*b-low-high)<1e-12
    return np.array([a,b,low,high])


def sweep(rows):
    # Direct threshold calculation. One affine function a-b*t per segment.
    events = defaultdict(list)
    events[.5] = []
    for c,f,y,w in rows:
        events[c].append((w*y,w))
        events[f].append((-w*y,-w))
    points = sorted(events)
    a = b = 0.
    total = np.zeros(4)
    lengths = Counter()
    for l,h in zip(points,points[1:]):
        a += fsum(x for x,_ in events[l])
        b += fsum(z for _,z in events[l])
        aa = 0 if abs(a)<1e-13 else a
        bb = 0 if abs(b)<1e-13 else b
        pivot = aa/bb if bb else -1
        cuts = [l,pivot,h] if l<pivot<h else [l,h]
        for i,j in zip(cuts,cuts[1:]):
            val = aa-bb*(i+j)/2
            lengths['positive' if val>0 else 'negative' if val<0 else 'zero'] += j-i
            gl = aa*log(j/i)+(bb-aa)*log((1-j)/(1-i))
            gb = 2*(j-i)*val
            total[:2] += gl,gb
            total[2 if j<=.5 else 3] += gl-2*gb
    return total,lengths


def mechanism(v):
    g,b,l,h = v
    return bool(b>0 and g<0 and g-l>0 and g-h<=0)


def report(name, scores):
    sizes = Counter(r['pair'] for r in scores)
    assert len(sizes) == 4
    by,lower = defaultdict(list), defaultdict(list)
    raw,old,new = [],[],[]
    for r in scores:
        w = 1/(4*sizes[r['pair']])
        c = logistic(r['eta'])
        f = logistic(r['eta']+log(1.5)*(r['x']-r['q']))
        y = r['y']
        assert 0<c<1 and 0<f<1
        row = gains(c,f,y)
        assert abs(row[0]-r['G'])<1e-11
        by[r['pair']].append(row)
        raw.append((c,f,y,w))
        lower[y,'up' if f>c else 'down'].append(w*row[2])
        old.append(w*r['C'])
        new.append(w*r['F'])
    parts = {k:np.mean(rows,0) for k,rows in by.items()}
    value = np.mean(list(parts.values()),0)
    replay, spans = sweep(raw)
    assert max(abs(value-replay)) < 1e-11
    assert abs(value[0]-fsum(old)+fsum(new)) < 1e-11
    first,last = fsum(old),fsum(new)
    n,yes = len(scores),sum(r['y'] for r in scores)
    if name == 'N':
        assert (n,yes)==(392,60) and abs(first-.349431955)<1e-8 and abs(last-.342934840)<1e-8
        assert abs(value[1]-.001828)<1e-6
    elif name == 'R':
        assert (n,yes)==(397,57) and abs(first-.368492)<.5e-6 and abs(last-.371536)<.5e-6
        assert abs(value[1]-.000614)<1e-6
    else:
        a,b = (.352552,.344818) if name=='N shared' else (.356456,.358626)
        assert (n,yes)==(372,53) and abs(first-a)<.5e-6 and abs(last-b)<.5e-6
    print(name,n,yes,'context %.9f updated %.9f' % (first,last))
    print('log, Brier, lower, upper', *('%.9f'%x for x in value))
    print('no lower %.9f no upper %.9f' % (value[0]-value[2],value[0]-value[3]),
          'lower mechanism',mechanism(value))
    print('width where update helps %.6f hurts %.6f' % (spans['positive'],spans['negative']))
    for group in sorted(lower):
        print('low contribution',*group,len(lower[group]),'%.9f'%fsum(lower[group]))
    deletes = []
    for k in sorted(by):
        omit = (value*4-parts[k])/3
        print('omit',k,'log %.9f Brier %.9f lower %.9f upper %.9f' % tuple(omit),mechanism(omit))
        deletes.extend(value+(parts[k]-v)/(4*(len(by[k])-1)) for v in by[k])
    print('omit one row log range %.9f %.9f' % (min(x[0] for x in deletes),max(x[0] for x in deletes)),
          'Brier %.9f %.9f' % (min(x[1] for x in deletes),max(x[1] for x in deletes)),
          'criterion',sum(map(mechanism,deletes)), 'of',n)


def main(args):
    folder, raw, root = args
    inp = acquire(folder,'inputs','2af34a879145a8f18d1d9be5ad90350fccc4c178')
    fc = acquire(folder,'forecast','d165a0521713837422c20763566eb51f7134dbf5')
    tags = inp.load(raw, root)
    p = fc.build(tags,rotate=False)
    pairs = sorted((r.a_id,r.key) for r in p.rows)
    key = sha256(''.join(f'{i},{j}\n' for i,j in pairs).encode()).hexdigest()
    assert key == 'cab85a0f1ffbef5c60f4f590ec3af4a5283105777df430b2f1badd8386cba58f'
    r = fc.build(tags,30000,rotate=False)
    joint = set(p.y)&set(r.y)
    assert len(joint)==372 and all(p.y[k]==r.y[k] for k in joint)
    for name,panel,cohort in [('N',p,None),('R',r,None),('N shared',p,joint),('R shared',r,joint)]:
        report(name,confirm(fc,panel,cohort))
    print('pins, panel, independent regressions, score and threshold identities verified')


if __name__ == '__main__':
    main(sys.argv[1:])
