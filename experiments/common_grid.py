"""CU-02. python -I common_grid.py DATA_ROOT."""
from collections import Counter, defaultdict
import csv
from math import log1p
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common_cutoff import edge, sc, U, LAG, BIG, ARMS, roster, oldest, np
from scipy.special import expit


def limits(waits,streams,bad):
    # Rebuild the #1336 end of follow-up in integer ticks, before stopping at a return.
    ends,blocks,flags = {},defaultdict(list),defaultdict(list)
    for tag,s in streams.items():
        for _,end,rows in sc.wj.clusters(s.group):
            for r in rows:
                ends[r['line']] = end
                if r['focal']==0 and not r['complete']:
                    blocks[tag].append(r['last'])
                if r['line'] in bad:
                    flags[tag].append(r['start'])
    def get(w,e):
        t = w['tag']
        limit = min([e+60*U,ends[w['line']]]+
                    [a for a in flags[t]+blocks[t] if a>e])
        assert abs(limit/U-w['limit'])<1e-9
        return limit
    return get


def grid(root,detail=None):
    waits,index,target,streams = roster(root)
    assert len(waits)==1002
    _,_,bad = sc.load(root)
    limit = limits(waits,streams,bad)
    with sc.wj.checked(root,'deployments.csv',{'deployments.csv':edge.WEAR}).open() as f:
        bounds = {'sw'+r['tag'][-4:]:((int(r['on_whale_s'])+90)*U,
                                      (int(r['off_whale_s'])-30)*U)
                  for r in csv.DictReader(f)}
    groups = defaultdict(list)
    for w in waits:
        if w['tag'] not in edge.SKIP:
            groups[w['tag']].append(w)
    counts = Counter()
    rows,labels,dates,primary = [],[],[],[]
    positives = set()
    for tag in sorted(groups):
        lo,hi = bounds[tag]
        rate,_,acc,_ = edge.sensor(root,tag)
        for w in groups[tag]:
            line = w['line']
            r = index[line]
            e = r['end']
            end = limit(w,e)
            event = target[line] if w['event'] else None
            stop = event if event is not None else end
            assert abs(stop/U-w['stop'])<1e-9
            duration = (e-r['start'])/U
            for c in range(e+LAG,stop,LAG):
                assert (c-e)%LAG==0 and e<c<stop
                horizon = c+2*LAG
                counts['scheduled']+=1
                if oldest(c,rate)*2*U<lo*rate or horizon>hi:
                    counts['wear']+=1
                    continue
                full = horizon<=end
                if not full:
                    counts['short']+=1
                    if event is None or event>horizon:
                        continue
                hit = event is not None and c+LAG<event<=horizon
                early = event is not None and event<=c+LAG
                # For each 100 ms point use the last sample strictly before it.
                ix = [(rate*(c-k*(U//10))-1)//(2*U) for k in range(21)]
                assert 0<=ix[-1]==oldest(c,rate) and ix[0]<len(acc)
                if not np.isfinite(acc[ix]).all():
                    counts['nonfinite']+=1
                    continue
                step = np.linalg.norm(np.diff(acc[ix],axis=0),axis=1)
                motion = list(np.log(1e-10+np.array([step[:10].mean(),step[10:].mean()])))
                h,cues = streams[tag].features(c+3*LAG//2,c,w['due'],duration,hit)
                elapsed = log1p((c-e)/U)
                rows.append(h+motion+cues+[1.,elapsed,elapsed**2])
                labels.append(int(hit))
                if detail is not None:
                    detail.append((line,early))
                dates.append(w['date'])
                primary.append(full)
                if hit:
                    assert line not in positives
                    positives.add(line)
                if early:
                    counts['early primary' if full else 'early added']+=1
    print('selection',sorted(counts.items()))
    return np.array(rows,float),np.array(labels,float),np.array(dates),np.array(primary)


def fit(x,y):
    # Damped Newton iteration. Column zero is the unpenalized intercept.
    b = np.zeros(x.shape[1])
    penalty = np.eye(len(b))
    penalty[0,0] = 0
    def loss(v):
        z = x@v
        return np.logaddexp(0,z).sum()-y@z+v@penalty@v/2
    for _ in range(80):
        p = expit(x@b)
        g = x.T@(p-y)+penalty@b
        if np.max(abs(g))<1e-6:
            break
        step = np.linalg.solve(x.T@(x*(p*(1-p))[:,None])+penalty,g)
        scale = 1.
        while loss(b-scale*step)>loss(b)+1e-10:
            scale /= 2
            assert scale>1e-10
        b -= scale*step
    assert np.max(abs(x.T@(expit(x@b)-y)+penalty@b))<1e-5
    return b


def evaluate(x,y,days,omit=None):
    keep = days!=omit
    x,y,days = x[keep],y[keep],days[keep]
    hit = y==1
    q = x[:,10]>0
    print('omit',omit,'bins / targets / Q bins / Q targets / Q target dates',
          len(y),hit.sum(),q.sum(),sum(hit&q),len(set(days[hit&q])))
    lp = np.zeros((len(ARMS),len(y)))
    for d in sorted(set(days)):
        test = days==d
        for j,cols in enumerate(ARMS):
            design = x[:,[13,14,15]+cols]
            beta = fit(design[~test],y[~test])
            z = design[test]@beta
            lp[j,test] = y[test]*z-np.logaddexp(0,z)
    base,m,q1,d1,p,q0 = lp
    g = np.column_stack([m-base,q1-m,d1-m,q1-d1,p-m,q0-base])
    print('nats per target: motion Q D Q-D P Q-no-motion')
    dates,loo = [],[]
    for day in sorted(set(days)):
        test = days==day
        n = hit[test].sum()
        if n:
            dates.append(g[test].sum(0)/n)
        loo.append(g[~test,1].sum()/hit[~test].sum())
        if omit is None:
            print(day,test.sum(),n,sum((q&hit)[test]),'Q total nats',f'{g[test,1].sum():.7f}')
    pooled = g.sum(0)/hit.sum()
    for label,v in [('pooled',pooled),('targets',g[hit].sum(0)/hit.sum()),
                    ('nonhits',g[~hit].sum(0)/hit.sum()),('equal date',np.mean(dates,axis=0))]:
        print(label,*(f'{u:.8f}' for u in v))
    print('Q dates positive / dates / deletion bounds',sum(a[1]>0 for a in dates),
          len(dates),min(loo),max(loo),flush=True)
    return pooled,sum(hit&q)>=50 and len(set(days[hit&q]))>=5


def main(root):
    x,y,days,full = grid(root)
    assert np.isfinite(x).all()
    for key,keep in [('complete',full),('known',np.ones(len(x),bool))]:
        print(key,flush=True)
        result,ok = evaluate(x[keep],y[keep],days[keep])
        drop,_ = evaluate(x[keep],y[keep],days[keep],BIG)
        print('support',ok,'pass',ok and result[1]>=.01 and result[3]>0 and drop[1]>0)


if __name__=='__main__':
    main(Path(sys.argv[1]))
