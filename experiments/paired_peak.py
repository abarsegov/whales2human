"""SP-01. Run python -I paired_peak.py INPUT_ROOT alongside the pinned #244 files."""
from collections import Counter,defaultdict
from pathlib import Path
from statistics import fmean
import csv
import hashlib
import math
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError('Run with assertions')
for filename,want in [('vowel_move.py','0f363e3b4c00b9797b6b610c28177aabd9d83923'),
                      ('inputs.sha256','fdd64a549a04189fc706771a56b2686e6787023e')]:
    raw = (HERE/filename).read_bytes()
    assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==want
sys.path.insert(0,str(HERE))
import vowel_move as vm

DAYS = ('2014-04-29','2015-03-19','2015-03-31','2015-04-01')


def get_cases(root):
    table = vm.build(root,verbose=False)
    counts = Counter(c['date'] for c in table)
    assert len(table)==206 and [counts[d] for d in DAYS]==[16,53,88,49]
    y = np.array([c['y'] for c in table])
    category = np.array([c['cue'] for c in table])
    gain = vm.lodo(table,y,category)[0]
    print('T-244 all manual',len(table),'saving %.8f' % gain)
    assert abs(gain+.0202)<.0001
    calls = {c.row:c for group in vm.load(root)[0].values() for c in group}
    wanted = [c for c in table if c['cue']==0]
    numbers = {int(float(calls[c['row']].num)) for c in wanted}
    path = root/'S182C/clickspec.csv'
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60'
    power = defaultdict(list)
    with path.open(encoding='utf-8-sig',newline='') as f:
        stream = csv.reader(f)
        header = next(stream)
        assert header[:2]==['codanum','clicknum']
        cols = [j for j,h in enumerate(header) if j>1 and 1000<=float(h)<10000]
        freq = np.array([float(header[j]) for j in cols])
        np.testing.assert_array_equal(freq,np.arange(5,43)*234.375)
        for line in stream:
            k = int(float(line[0]))
            if k in numbers:
                power[k].append((int(float(line[1])),[float(line[j]) for j in cols]))
    excluded = Counter()
    keep = []
    for c in wanted:
        a = calls[c['row']]
        assert a.tag==c['pair'][0] and a.valid and c['t0']==a.end
        clicks = power[int(float(a.num))]
        if len(clicks)!=a.n or len(set(r[0] for r in clicks))!=a.n:
            excluded['count or index'] += 1
            continue
        data = np.array([r[1] for r in clicks])
        if not np.isfinite(data).all() or data.min()<=0:
            excluded['power'] += 1
            continue
        peaks = data.argmax(axis=1)
        logged = np.log(data)
        np.testing.assert_array_equal(peaks,(logged-logged.mean(1,keepdims=True)).argmax(1))
        cue = fmean(math.log(freq[j]) for j in peaks)
        keep.append(dict(c,peak=cue))
    assert len(keep)+sum(excluded.values())==len(wanted)
    print('hand a / kept / exclusions',len(wanted),len(keep),dict(excluded))
    print('used by date',[sum(c['date']==d for c in keep) for d in DAYS])
    return keep


def fit(X,y,train,check):
    mu,sd = X[train].mean(0),X[train].std(0)
    use = sd>1e-10
    design = np.column_stack([np.ones(len(y)),(X[:,use]-mu[use])/sd[use]])
    Z = design[train]
    penalty = np.eye(Z.shape[1])
    penalty[0,0] = 0.
    beta = np.linalg.solve(Z.T@Z+penalty,Z.T@y[train])
    pred = design@beta
    if check:
        alt = np.linalg.lstsq(np.vstack([Z,penalty]),np.r_[y[train],np.zeros(len(beta))],rcond=None)[0]
        np.testing.assert_allclose(pred,design@alt,rtol=1e-9,atol=1e-9)
    return pred,float(beta[-1]) if use[-1] else None


def evaluation(rows,logdepth=True,rotations=False,show=False):
    days = np.array([c['date'] for c in rows])
    X = np.array([c['x'] for c in rows])
    if logdepth:
        X = np.column_stack([X,np.log1p(np.maximum(0,X[:,[4,0]])/10)])
    cue = np.array([c['peak'] for c in rows])
    y = np.array([c['y'] for c in rows])
    base,aug = np.full(len(rows),np.nan),np.full(len(rows),np.nan)
    byday,coef = {},[]
    for d in sorted(set(days)):
        train = days!=d
        assert train.any()
        pb,_ = fit(X,y,train,True)
        pc,beta = fit(np.column_stack([X,cue]),y,train,True)
        test = ~train
        base[test] = (y[test]-pb[test])**2
        aug[test] = (y[test]-pc[test])**2
        byday[d] = base[test].mean(),aug[test].mean()
        coef.append(beta)
        if show:
            print(d,'n / persistence / base / peak / standardized beta',test.sum(),
                  '%.7f %.7f %.7f' % (((X[test,1]-y[test])**2).mean(),*byday[d]),
                  round(beta,8) if beta is not None else 'constant')
    mse0,mse1 = map(fmean,zip(*byday.values()))
    improvement = mse0-mse1
    relative = improvement/mse0
    wins = sum(a>b for a,b in byday.values())
    print('errors / gain / relative / dates better %.8f %.8f %.8f %.8f' % (mse0,mse1,improvement,relative),wins)
    if not rotations:
        return improvement

    groups = defaultdict(list)
    for i,c in enumerate(rows):
        groups[c['pair'],c['ctype']].append(i)
    groups = [sorted(groups[k],key=lambda i:(rows[i]['t0'],rows[i]['row'])) for k in sorted(groups)
              if len(groups[k])>=2]
    movable = sum(map(len,groups))
    varying = sum(len(g) for g in groups if np.ptp(cue[g])>1e-10)
    rng = np.random.default_rng(221783)
    null = []
    for _ in range(999):
        rc = cue.copy()
        for g in groups:
            rc[g] = np.roll(cue[g],int(rng.integers(len(g))))
        loss = []
        for d in byday:
            train = days!=d
            pred,_ = fit(np.column_stack([X,rc]),y,train,False)
            loss.append(((y[~train]-pred[~train])**2).mean())
        null.append(mse0-fmean(loss))
    extreme = sum(x>=improvement for x in null)
    tail = (1+extreme)/1000
    print('movable / in varying groups / rotations >= observed / plus-one tail',movable,varying,extreme,tail)
    groups = vm.exchanges(rows)
    ids = defaultdict(list)
    for group in groups:
        ids[days[group[0]]].append((base[group]-aug[group]).mean())
        assert len({days[i] for i in group})==1
    print('exchanges',len(groups),'sizes by day',[len(ids[d]) for d in DAYS],
          'equal exchanges then dates saving %.8f' % fmean(fmean(v) for v in ids.values()))
    return relative,wins,coef,movable,tail,groups


def main(root):
    rows = get_cases(root)
    if len(set(c['date'] for c in rows))<3:
        print('inconclusive, fewer than three dates for omission checks')
        return
    print('primary')
    relative,wins,coef,movable,tail,groups = evaluation(rows,rotations=True,show=True)
    omissions = []
    for d in DAYS:
        print('without',d)
        omissions.append(evaluation([c for c in rows if c['date']!=d]))
    print('without log depth')
    evaluation(rows,False)
    first = [rows[g[0]] for g in groups]
    if {c['date'] for c in first}==set(DAYS):
        print('first per exchange')
        evaluation(first)
    support = (min(sum(c['date']==d for c in rows) for d in DAYS)>=5
               and movable>=20 and all(v is not None for v in coef))
    if not support:
        verdict = 'inconclusive'
    elif relative>=.01 and wins>=3 and sum(v>0 for v in coef)>=3 and tail<=.05 and min(omissions)>0:
        verdict = 'replication candidate'
    else:
        verdict = 'retire this forecast'
    print('support',support,'positive training signs',sum(v is not None and v>0 for v in coef))
    print(verdict)


if __name__=='__main__':
    main(Path(sys.argv[1]))
