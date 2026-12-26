"""JP. Predict any marked return at 1-4 s from opener, including after a competitor."""
import csv
from hashlib import sha1
import importlib.util
from math import exp, log, log1p
from pathlib import Path
import sys

import numpy as np


def load(path):
    source = path/'score.py'
    raw = source.read_bytes().replace(b'\r\n',b'\n')
    assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest() == '8079c5f3883ca5684c7b275074c5d93081eaa683'
    spec = importlib.util.spec_from_file_location('parent',source)
    p = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(p)
    p.censor(True)
    return p


def block(d):
    return {'078':'078+085','085':'078+085','090':'090+091','091':'090+091'}.get(d,d)


def setup(p, data, veto=True):
    codas, _ = p.read_s19a(data)
    if veto:
        p.mark_disputed(codas)
    study = p.Study([x for x in codas if x.tag in p.FIRST])
    if veto:
        assert (len(study.all), len(study.cases), len(study.codas)) == (846,806,3016)
        for cue, count in ((1,(98,262,139.6)), (0,(323,544,348.2))):
            cases = [k for k in study.cases if k.cue==cue]
            got = (sum(k.y for k in cases), len(cases), round(sum(k.p for k in cases),1))
            assert got==count, got
            print('parent C next, resolved, expected',cue,*got)
        ids = {}
        with (data/'retagged.csv').open(encoding='utf-8-sig',newline='') as f:
            for row in csv.DictReader(f):
                if row['Tag'] in p.FIRST and row['Focal']=='1.0':
                    key = row['IDN']
                    b = block(row['Tag'][2:5])
                    assert key and ids.setdefault(key,b)==b
        assert len(set(ids.values()))==11
    return study


def inputs(k):
    r, a, t = k.home, k.pair[0], k.t
    stop = t+1
    x = []
    for role in (1,0):
        history = [v.t for v in r.between(t-30, t) if v.t<t and v.focal==role]
        x += [sum(u>=t-h for u in history) for h in (2,5,15,30)]
        x += [log1p(float(t-history[-i]) if len(history)>=i else 30) for i in (1,2)]
    x.append(len({v.voice for v in r.between(t-15,t) if v.t<t and v.focal==0}))
    w = [v for v in r.between(t,stop) if v.focal==1]
    seq = [q for q in a.clicks if q <= stop]
    x += [len(w),sum(q<=stop for v in w for q in v.clicks),len(seq),
          float(stop-seq[-1]), float(stop-w[-1].t),
          float(seq[1]-seq[0]) if len(seq)>1 else 0,
          float((seq[-1]-seq[1])/(len(seq)-2)) if len(seq)>2 else 0,
          int(len(seq)>1),int(len(seq)>2)]
    return x


def first(k):
    w = [v for v in k.home.between(k.t+1,k.t+4) if v.focal==1 and v.t>k.t+1]
    return w[0].line if w else -1


def assemble(s):
    x = np.asarray([inputs(k) for k in s.all])
    j = np.array([k.cue for k in s.all])
    b = np.array([block(k.date) for k in s.all])
    y = np.array([int(first(k)>0) for k in s.all])
    assert x.shape == (len(y),22)
    return x, j, b, y


def support(s, d):
    _,j,b,y = d
    print('block, n, W return, unique targets, joined n and returns, plain n and returns')
    supported = 0
    for g in sorted(set(b)):
        ix = b==g
        both = ((ix & (j==1)), (ix & (j==0)))
        distinct = {first(k) for k in s.all if block(k.date)==g} - {-1}
        print(g,sum(ix),sum(y[ix]),len(distinct),*(t for m in both for t in (sum(m),sum(y[m]))))
        supported += int(len(set(j[ix]))==len(set(y[ix]))==2)
    print('support',supported,'of',len(set(b)))
    marginal = []
    for k,g in zip(s.all,b):
        clocks = s.clocks(*(d for d in s.dates if block(d)==g))
        (runner,) = [r for r in k.run if r[0]==0]
        age = runner[1]
        hz = clocks.curve(runner[0], *runner[2:])
        h = sum(v*max(0, min(age+3,(i+1)*.25)-max(age,i*.25)) for i,v in enumerate(hz))
        marginal.append(1-exp(-h))
    for arm in (1,0):
        keep = j==arm
        print('J, N, observed W return, marginal expected',arm,sum(keep),sum(y[keep]),
              '%.6f' % sum(np.array(marginal)[keep]))


def sigmoid(z):
    return 1/(1 + np.exp(-np.clip(z, -60, 60)))


def model(x, y):
    beta = np.zeros(x.shape[1])
    beta[0] = log(y.mean() / (1-y.mean()))
    reg = np.eye(len(beta))*10
    reg[0, 0] = 0
    for _ in range(70):
        p = sigmoid(x @ beta)
        grad = x.T @ (p-y) + reg @ beta
        if np.max(abs(grad)) < 1e-8:
            return beta
        step = np.linalg.solve(x.T @ ((p*(1-p))[:, None] * x) + reg, grad)
        beta -= step/max(1., np.max(abs(step))/2.)
    raise ValueError('Newton convergence')


def folds(x,j,b):
    for g in sorted(set(b)):
        test = b==g
        raw = np.c_[x,j]
        u = raw[~test]
        z = (raw-u.mean(axis=0))/np.where(np.ptp(u,axis=0)==0,1,u.std(axis=0))
        z = np.c_[np.ones(len(x)),np.clip(z,-4,4)]
        yield g,test,z[~test],z[test]


def evaluate(parts,y):
    results = []
    all_losses = np.zeros((len(y),2))
    for g,test,u,v in parts:
        for k,end in enumerate((-1,None)):
            beta = model(u[:,:end],y[~test])
            all_losses[test,k] = (sigmoid(v[:,:end]@beta)-y[test])**2
        row = all_losses[test].mean(axis=0)
        results.append([row[0],row[1],row[0]-row[1],beta[-1]])
    return np.array(results),all_losses


def fmt(vals):
    return ' '.join('%.9f' % v for v in vals)


def stats(d,name,byblock=False):
    x,j,b,y = d
    scores,loss = evaluate(folds(x,j,b),y)
    diff = loss[:,0]-loss[:,1]
    print(name,'issues, return, joined',len(y),sum(y),sum(j))
    if byblock:
        print('block B J gain coefficient | joined B J gain | plain B J gain')
        for g,a in zip(sorted(set(b)),scores):
            arms = []
            for role in (1,0):
                idx = (b==g)&(j==role)
                arms += [fmt([*loss[idx].mean(0),diff[idx].mean()]) if idx.any() else '-']
            print(g,fmt(a),'|',*arms,sep=' ')
    print('equal block B J gain',fmt(scores.mean(0)[:3]),'better blocks, positive slopes',
          int(sum(scores[:,2]>0)),int(sum(scores[:,3]>0)), 'of',len(scores))
    print('by issue B J gain',fmt([*loss.mean(0),diff.mean()]))
    return scores


def keep(d,mask):
    return tuple(x[mask] for x in d)


def contest(d):
    x,j,b,y = d
    stats(d,'full',True)
    stats((x[:,:13],j,b,y),'without own prefix',True)
    for g in sorted(set(b)):
        xx,jj,bb,yy = keep(d,b!=g)
        q,_ = evaluate(folds(xx,jj,bb),yy)
        print('drop and refit',g,'%.9f' % q[:,2].mean())


def run(p,data,s,d,step):
    if step in ('contest','all'):
        contest(d)
    if step in ('attacks','all'):
        attacks(p,data,s,d)
    if step in ('sim','all'):
        simulate(d)


def attacks(p,data,s,d):
    tagwide = np.array([int(any(v.focal==1 and v.tag==k.tag and k.t+1 < v.t <= k.t+4 for v in s.codas))
                        for k in s.all])
    assert np.all(tagwide>=d[3])
    stats((*d[:3], tagwide),'allow other REC outcomes')
    # Parent anchors retain the cue but not the identity of the joined row.
    def eligible(k):
        joined = [v for v in k.home.between(k.t+p.MS10,k.t+1)
                  if v.focal==0 and not p.is_copy(v,k.pair[0],k.t+1)]
        assert bool(joined)==bool(k.cue)
        return not joined or sum(q<=k.t+1 for q in joined[0].clicks)>=3
    many = np.array([eligible(k) for k in s.all])
    stats(keep(d,many),'plain or three joiner clicks')
    use = np.zeros(len(s.all),bool)
    last = {}
    for i,k in sorted(enumerate(s.all), key=lambda z: (z[1].tag,z[1].t,z[1].line)):
        if k.tag not in last or k.t-last[k.tag]>=4:
            use[i] = True
            last[k.tag] = k.t
    stats(keep(d,use),'thinned')
    stats(assemble(setup(p,data,False)),'without dispute veto')


def simulate(d):
    x,j,b,_ = d
    z = -1.3 + .45*np.log1p(x[:,1]) + .30*np.log1p(x[:,7]) + .08*x[:,15]
    u = np.random.default_rng(18063462).random((200,len(z)))
    parts = list(folds(x,j,b))
    for value in (0,1.5):
        ok = 0
        gains = []
        for y in (u < sigmoid(z+value*j)).astype(float):
            scores,_ = evaluate(parts,y)
            g = scores[:,2]
            gains.append(g.mean())
            ok += int(g.mean()>=.005 and sum(g>0)>=8 and min(scores[:,3])>0)
        print('conditional log-odds term, passes, gain q05 q50 q95',value,ok,'of',len(gains),
              fmt(np.quantile(gains,[.05,.5,.95])))


def main():
    p = load(Path(sys.argv[1]))
    data = Path(sys.argv[2])
    s = setup(p,data)
    d = assemble(s)
    support(s,d)
    if sys.argv[3]!='support':
        run(p,data,s,d,sys.argv[3])


if __name__=='__main__':
    main()
