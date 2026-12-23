"""GP-09. python -IB gap_rescue.py MAY_DATA"""
from collections import defaultdict
from fractions import Fraction
from math import ceil, floor
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
import xlrd

sys.path.insert(0,str(Path(__file__).resolve().parent))
from gap_mark import DAYS, DATES, levels, recordings, pins


def rescue(t,previous,target,candidates,last):
    # t and candidate boundaries in hundredths of a second.
    assert all(len(row)<2 or row[1]>=t for row in candidates)
    before,frame,choices,closed = False,False,set(),set()
    for row in candidates:
        if len(row)<2:
            continue
        a,b = row[:2]
        before |= b<target
        frame |= floor(b)+1<target
        for k in range(t+1,t+20):
            if (k<=last and 100<=k-previous<=800 and k<target<k+20
                and k-80<=a<k-20 and floor(b)+1<=k):
                choices.add(k)
        first = max(t+1,ceil(previous+100),floor(a)+21,floor(b)+1)
        stop = min(last,floor(previous+800),floor(a)+80,ceil(target)-1)
        closed.update(range(first,stop+1))
    assert choices==closed
    spare = target-min(choices) if choices else 0
    return np.array([1,before,frame,bool(choices),spare>=5,spare>=10],int)


def build(folder,book):
    # With integer tick boundaries, x in [l,r) iff floor(x) in [l,r).
    sheet = xlrd.open_workbook(str(folder/book)).sheet_by_index(0)
    own,other = [],[]
    for r in range(1,sheet.nrows):
        times = tuple(sorted(Fraction.from_float(v)*100 for v in sheet.row_values(r)[4:] if v!=''))
        (own if sheet.cell_value(r,1)==1 else other).append(times)
    starts = sorted(s[0] for s in own)
    pulses = sorted(floor(v) for row in own for v in row)
    begin = np.array(list(map(floor,starts)),int)
    high,noise,low = levels(folder/book.replace('.xls','.flac'))
    last = len(high)-20
    t = np.arange(300,last+1)
    pos = np.searchsorted(begin,t)
    ok = np.array([bool(k) and 100<=int(i)-starts[k-1]<=800 for i,k in zip(t,pos)])
    i,j = t[ok],pos[ok]
    y = (np.searchsorted(begin,i+20)>j).astype(int)
    flags = np.zeros((len(i),2),int)
    for p in other:
        m = (i>floor(p[0])+20)&(i<=floor(p[0])+80)
        flags[m,0] = 1
        if len(p)>=2:
            flags[m & (i>floor(p[1])),1] = 1
    flags0 = i%20==0
    lost = np.zeros(6,int)
    for c,k in zip(i[flags0],j[flags0]):
        c = int(c)
        a = [p for p in other if c-80<=p[0]<c-20]
        if (k<len(starts) and starts[k]<c+20 and a
            and all(len(p)<2 or p[1]>=c for p in a)):
            lost += rescue(c,starts[k-1],starts[k],a,last)
    assert lost[0]==y[flags0]@(flags[flags0,0]-flags[flags0,1])
    def count(times,width):
        return np.searchsorted(times,i)-np.searchsorted(times,i-width)
    age = np.array([float(int(c)-starts[k-1])/100 for c,k in zip(i,j)])
    pace = np.array([float(starts[k-1]-starts[k-2])/100 if k>=2 else 0. for k in j])
    columns = [age,np.log(age),np.minimum(10,pace),j>=2,np.minimum(10,abs(age-pace)),
               count(begin,800),count(pulses,20),count(pulses,100)]
    for left,right in [(80,20),(100,0)]:
        def view(v):
            return np.lib.stride_tricks.sliding_window_view(v,left-right)[i-left]
        columns += [view(high).max(1),np.median(view(noise),axis=1),view(low).mean(1),
                    view(high>noise+12).sum(1)]
    return np.column_stack([i%20,y,flags,*columns]),lost


def ll(x,y,z,w):
    norm = x.mean(0)
    scale = np.maximum(1e-6,x.std(0))
    def design(a):
        return np.column_stack([np.ones(len(a)),np.clip((a-norm)/scale,-10,10)])
    train = design(x)
    def f(b):
        v = train@b
        penalty = 10*b
        penalty[0] = 0
        return (np.sum(np.logaddexp(0,v)-y*v)+.5*penalty@b,
                train.T@(expit(v)-y)+penalty)
    fit = minimize(f,np.zeros(train.shape[1]),method='L-BFGS-B',jac=True,
                   options=dict(ftol=1e-13,gtol=1e-9,maxiter=600))
    assert fit.success and max(abs(fit.jac))<.01,fit.message
    v = design(z)@fit.x
    return 1000*np.mean(np.logaddexp(0,v)-w*v)


def audit(groups,k):
    data = [v[v[:,0]==k,1:] for v in groups]
    daily = []
    for d,test in enumerate(data):
        train = data[1-d]
        vals = []
        for extra in [[],[1],[2]]:
            cols = list(range(3,test.shape[1]))+extra
            vals.append(ll(train[:,cols],train[:,0],test[:,cols],test[:,0]))
        base,p,q = vals
        y = test[:,0]
        counts = [len(y),int(y.sum()),int(test[:,1].sum()),int(y@test[:,1]),
                  int(test[:,2].sum()),int(y@test[:,2])]
        if k==0:
            assert counts==[[2648,107,206,28,160,16],[2108,69,91,9,62,6]][d]
            np.testing.assert_allclose([base,base-p,base-q],
                                       [[161.7943099,3.0037885,.5542822],
                                        [134.8805704,.9826687,.5912404]][d],atol=.002,rtol=0)
            print('check',DAYS[d],*counts,'base P Q',*(f'{x:.6f}' for x in (base,base-p,base-q)))
        print('day',10*k,DAYS[d],*counts,f'{base-p:+.7f}',f'{base-q:+.7f}')
        daily.append([base-p,base-q])
    p,q = np.mean(daily,axis=0)
    passed = min(a[1] for a in daily)>0 and q>=1 and q>=p/2
    print('phase',10*k,'mean P Q',f'{p:.7f}',f'{q:.7f}',bool(passed))
    return bool(passed),q


def main(folder):
    keep = {key for key,_,_ in recordings(folder)}
    books = {Path(p).stem:p for p in pins('inputs.sha256')}
    assert len(keep)==17
    by_day = defaultdict(list)
    missing = {}
    for key in sorted(keep):
        rows,lost = build(folder,books[key])
        by_day[DATES[key[:6]]].append(rows)
        missing[key] = lost
    reference = (Path(__file__).resolve().parent/'gp8.txt').read_text(encoding='utf8')
    for line in reference.splitlines():
        f = line.split()
        if f[0]=='flags' and f[1] in keep:
            assert missing[f[1]][0]==int(f[5])-int(f[7])
    groups = [np.vstack(by_day[d]) for d in DAYS]
    print('day columns offset_ms date ticks targets P Pt Q Qt P_gain Q_gain')
    results = [audit(groups,k) for k in range(20)]
    print('rescue columns lost before completed qualified spare50 spare100')
    for key,m in missing.items():
        if m[0]:
            print('loss',key,*m)
    success = True
    for day in DAYS:
        v = sum(m for key,m in missing.items() if DATES[key[:6]]==day)
        print('rescue',day,*v)
        success &= 2*v[3]>=v[0]
    passed = [10*k for k,(yes,_) in enumerate(results) if yes]
    gains = [(q,10*k) for k,(_,q) in enumerate(results)]
    print('decision rescue',bool(success),'phase passes',len(passed),passed)
    print('range Q mean,offset_ms',*min(gains),*max(gains))


if __name__=='__main__':
    main(Path(sys.argv[1]))
