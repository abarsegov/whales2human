"""CM-02. python -IB may_click_pause.py CU_DATA MAY_DATA."""
from bisect import bisect_left
from pathlib import Path
from math import log
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import may_click_context as cm

LO,G,HI = 545263,608928,2145515
US = 1000000


def direct(t,c,u,g):
    a = bisect_left(t,c-u)
    b = bisect_left(t,c)
    return any((j==0 or US*(t[j]-t[j-1])>=g*u) and US*(t[j+1]-t[j])<g*u
               for j in range(a,b-1))


def intervals(t,c,u):
    spans = []
    for j in range(bisect_left(t,c-u),bisect_left(t,c)-1):
        # g must be strictly above the following gap, at most the prior one.
        left = max(LO,1+US*(t[j+1]-t[j])//u)
        right = min(HI,US*(t[j]-t[j-1])//u) if j else HI
        if left<=right:
            spans.append((left,right))
    return spans


def train(root):
    detail = []
    feat,late,days,full = cm.cu.grid(root,detail)
    k = np.rint(np.expm1(feat[:,14])/.3).astype(int)
    keep = full & (k<=98)
    x = feat[keep][:,[13,14,15,0,1,2,3,5,6,7,10,11,12]]
    line,y = np.array(detail,int)[keep].T
    _,idx,_,streams = cm.cu.roster(root)
    seq = {key:sorted(int(t) for row in s.pulses for t in row) for key,s in streams.items()}
    counts,flags = [],[]
    for i,row,tick in zip(line,x,k[keep],strict=True):
        c = int(idx[i]['end'])+int(tick)*cm.cu.LAG
        t = seq[idx[i]['tag']]
        counts.append(cm.recent(t,c,cm.cu.U,row))
        flags.append(direct(t,c,cm.cu.U,G))
    assert len(y)==15724 and y.sum()==847
    return cm.predictors(x,np.asarray(counts))['F'],y.astype(float),days[keep],x[:,10]>0,np.array(flags)


def test(root):
    x,y,files,counts = cm.test_data(root)
    direct_checks,spans = [],[]
    for key,frames,rows in cm.recordings(root):
        own = [r for r in rows if r.wearer]
        t = sorted(int(p) for r in rows if not r.wearer for p in r.marks)
        for j,r in enumerate(own):
            if r.end+cm.LIMIT>frames:
                continue
            nxt = own[j+1].start if j+1<len(own) else frames+1
            for k in range(1,99):
                c = int(r.end)+k*cm.STEP
                if c>=nxt:
                    break
                h = len(spans)
                assert files[h]==key and abs(x[h,1]-np.log1p(.3*k))<1e-12
                direct_checks.append([direct(t,c,cm.HZ,g) for g in (LO,G,HI)])
                spans.append(intervals(t,c,cm.HZ))
    assert len(spans)==len(y)
    points = sorted({LO,HI+1}|{a for s in spans for a,b in s}|{b+1 for s in spans for a,b in s})
    assert sum(b-a for a,b in zip(points,points[1:]))==HI-LO+1
    flags = np.zeros((len(points)-1,len(y)),bool)
    for i,s in enumerate(spans):
        for a,b in s:
            flags[bisect_left(points,a):bisect_left(points,b+1),i] = True
    for j,g in enumerate((LO,G,HI)):
        np.testing.assert_array_equal(flags[bisect_left(points,g+1)-1],np.array(direct_checks)[:,j])
    return (cm.predictors(x,counts)['F'],y,files,x[:,10]>0,np.array(direct_checks)[:,1],
            flags,np.array(points))


def ll(z,v):
    return -np.logaddexp(0,(1-2*z)*v)


def add(a,*bits):
    return np.column_stack([a]+[v*log(2) for v in bits])


def main(train_root,may_root):
    a,y,days,q,r = train(train_root)
    b,z,files,Q,R,flags,points = test(may_root)
    dates = np.array([cm.DATES[f[:6]] for f in files])
    groups = {'pooled':np.ones(len(z),bool)}
    groups.update({d:dates==d for d in sorted(set(dates))})
    print('train Q R discordant hits',sum(q),sum(r),sum(q!=r),int(y[q!=r].sum()))
    for key,m in groups.items():
        print('support',key,'Q only R only bins',sum(m&Q&~R),sum(m&R&~Q),
              'hits',int(z[m&Q&~R].sum()),int(z[m&R&~Q].sum()))
    passed = True
    for omit in [None,cm.cu.BIG]:
        use = days!=omit
        def fit(data):
            return cm.cu.fit(data[use],y[use])
        base = ll(z,b@fit(a))
        w = fit(add(a,q))
        pred0 = b@w[:-1]
        pred1 = pred0+log(2)*w[-1]
        original = ll(z,add(b,Q)@w)
        swap = ll(z,add(b,R)@w)
        retrain = ll(z,add(b,R)@fit(add(a,r)))
        both = ll(z,add(b,R,Q)@fit(add(a,r,q)))
        diff = np.stack([original-base,swap-base,retrain-base,both-retrain])
        assert np.max(abs((swap-original)[R==Q]))<1e-10
        for key,m in groups.items():
            v = diff[:,m].sum(1)/z[m].sum()
            print('gain',omit,key,'Q swap refit add-Q',*[f'{x:.9f}' for x in v])
            if omit is None:
                passed &= v[1]>0 and v[2]>0
                if key=='pooled':
                    assert abs(v[0]-.014728823)<1e-8
                    passed &= v[1]>=.8*v[0]
            elif key=='pooled':
                passed &= v[1]>0
        loo = [(diff[1,files!=f].sum()/z[files!=f].sum(),f) for f in sorted(set(files))]
        print('range',omit,'swap deletion',*min(loo),*max(loo))
        if omit is None:
            passed &= min(loo)[0]>0
            all_score = np.where(flags,ll(z,pred1),ll(z,pred0))-base
            np.testing.assert_allclose(all_score[bisect_left(points,G+1)-1],diff[1],rtol=0,atol=1e-10)
            print('check threshold count, intervals, distinct masks',HI-LO+1,len(flags),
                  len(np.unique(np.packbits(flags,axis=1),axis=0)))
            for name,m in groups.items():
                gains = all_score[:,m].sum(1)/z[m].sum()
                mismatch = flags[:,m]!=Q[m]
                hits = mismatch@z[m]
                print('range',name,'gain',gains.min(),gains.max(),'mismatches',
                      mismatch.sum(1).min(),mismatch.sum(1).max(),'discordant hits',hits.min(),hits.max())
            for i,row in enumerate(all_score):
                print('band',points[i],points[i+1]-1,int((flags[i]!=Q).sum()),
                      int(z[flags[i]!=Q].sum()),f'{row.sum()/z.sum():.10f}')
    print('decision pause substitute',bool(passed))


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
