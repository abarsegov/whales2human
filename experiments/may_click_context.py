"""CM-01. python -IB may_click_context.py CU_DATA MAY_DATA."""
from bisect import bisect_left
from math import log
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from two_click_transfer import cu, HZ, STEP, LIMIT, recordings, transfer, DATES
from two_click_age import ll


def recent(t,c,unit,x):
    left = bisect_left(t,c-unit)
    right = bisect_left(t,c)
    n = right-left
    age = 1+(10*(c-t[right-1])-1)//unit if n else 0
    assert 0<=age<=10 and bool(age)==bool(n)
    q,p = x[10]>0,x[12]>0
    assert not p or n>=1
    assert not q or (p and n>=2)
    return n,age


def train_data(root):
    detail = []
    x,late,days,full = cu.grid(root,detail)
    line,early = np.array(detail,int).T
    ticks = np.rint(np.expm1(x[:,14])/.3).astype(int)
    use = full & (ticks<=98)
    feats = x[use][:,[13,14,15,0,1,2,3,5,6,7,10,11,12]]
    _,idx,_,streams = cu.roster(root)
    pulses = {k:sorted(int(t) for seq in s.pulses for t in seq) for k,s in streams.items()}
    counts = []
    for v,j,k in zip(feats,line[use],ticks[use],strict=True):
        r = idx[j]
        c = int(r['end'])+int(k)*cu.LAG
        counts.append(recent(pulses[r['tag']],c,cu.U,v))
    assert (use.sum(),early[use].sum())==(15724,847)
    return feats,early[use].astype(float),days[use],np.array(counts)


def test_data(root):
    x,y,files,_ = transfer(root)
    counts = []
    for key,frames,rows in recordings(root):
        own = [r for r in rows if r.wearer]
        outside = [r for r in rows if not r.wearer]
        pulses = sorted(int(t) for r in outside for t in r.marks)
        for j,p in enumerate(own):
            nxt = own[j+1].start if j+1<len(own) else frames+1
            if p.end+LIMIT>frames or nxt<=p.end:
                continue
            for c in range(p.end+STEP,min(p.end+99*STEP,nxt),STEP):
                i = len(counts)
                assert key==files[i] and abs(x[i,1]-np.log1p((c-p.end)/HZ))<1e-12
                assert y[i,0]==(c<nxt<=c+STEP)
                n,age = recent(pulses,c,HZ,x[i])
                # Independent direct window scan, including potential equal timestamps.
                intervals = [c-int(t) for r in outside for t in r.marks if c-HZ<=t<c]
                assert len(intervals)==n
                if n:
                    assert (age-1)*HZ<min(intervals)*10<=age*HZ
                counts.append((n,age))
    assert len(counts)==len(files)==3466 and y[:,0].sum()==166
    return x,y[:,0],files,np.array(counts)


def predictors(x,history):
    n,age = history.T
    common = x[:,:10]
    a,b = (n>=1)*log(2),(n>=2)*log(2)
    q,p = x[:,10],x[:,12]
    baseline = np.column_stack([common,b,a,np.log1p(n),age[:,None]==np.arange(1,11)])
    return dict(H=common,A=np.column_stack([common,a]),AP=np.column_stack([common,a,p]),
                B=np.column_stack([common,b]),Q=np.column_stack([common,q]),
                BQ=np.column_stack([common,b,q]),F=baseline,FQ=np.column_stack([baseline,q]))


def main(train_root,may_root):
    x,y,days,h = train_data(train_root)
    t,z,files,r = test_data(may_root)
    dates = np.array([DATES[f[:6]] for f in files])
    groups = {'pooled':np.ones(len(t),bool)}
    groups.update({d:dates==d for d in sorted(set(dates))})
    b,q = r[:,0]>=2,t[:,10]>0
    parts = [q,b&~q,~b]
    assert sum(int(m.sum()) for m in parts)==3466
    support = True
    for d,m in groups.items():
        hits = [int(z[m&u].sum()) for u in parts]
        print('support',d,'Q, B without Q, neither bins',*[int((m&u).sum()) for u in parts],
              'hits',*hits)
        support &= min(hits[:2])>=(10 if d=='pooled' else 2)
    print('train support Q, B without Q bins',int((x[:,10]>0).sum()),
          int(((x[:,10]==0)&(h[:,0]>=2)).sum()))
    tr,te = predictors(x,h),predictors(t,r)
    passed = True
    errors = []
    for omit in (None,cu.BIG):
        use = days!=omit
        score = {}
        for name,v in tr.items():
            score[name],_,error,grad = ll(v[use],y[use],te[name],z)
            errors.append([error,grad])
        for rich,base in [('BQ','B'),('FQ','F'),('Q','H'),('B','H'),('A','H'),('AP','A')]:
            diff = score[rich]-score[base]
            tag = rich+'-'+base
            for d,m in groups.items():
                gain = diff[m].sum()/z[m].sum()
                terms = [diff[m&u].sum() for u in parts]
                assert abs(sum(terms)-diff[m].sum())<1e-10
                print('gain',omit,tag,d,f'{gain:.9f}','nats by part',*[f'{v:.7f}' for v in terms])
                if tag in ('BQ-B','FQ-F'):
                    passed &= gain>0
                    if tag=='BQ-B' and d=='pooled' and omit is None:
                        passed &= gain>=.01
                if tag=='Q-H' and d=='pooled' and omit is None:
                    assert abs(gain-.038762508)<1e-8
            if tag in ('BQ-B','FQ-F'):
                loo = [(diff[files!=f].sum()/z[files!=f].sum(),f) for f in sorted(set(files))]
                print('range',omit,tag,*min(loo),*max(loo))
                passed &= min(loo)[0]>0
    print('check max probability difference and BFGS gradient',*np.max(errors,axis=0))
    print('decision support',support,'score rule',bool(passed),'pass',bool(passed and support))


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
