"""GP-08. python -IB gap_mark.py MAY_DATA, same input setup as GP-06."""
from bisect import bisect_left
from fractions import Fraction
from pathlib import Path
import sys
import numpy as np
from scipy.special import expit
import xlrd
import soundfile as sf

sys.path.insert(0,str(Path(__file__).resolve().parent))
from two_click_transfer import recordings, pins, DATES

P, Q, BOTH, BAND = ['P','Q','Qband','bandOnly']
DAYS = sorted(set(DATES.values()))
DISPUTED = {'sw140a_Coda_15','sw140a_Coda_16'}


def levels(path):
    signal,rate = sf.read(path,dtype='float64')
    assert rate==60000 and signal.ndim==1
    a = signal[:signal.size//600*600].reshape(-1,600)
    power = abs(np.fft.rfft(a,axis=1)[:,1:20]/600)**2
    low = 10*np.log10(power.sum(1)+1e-14)
    high = 10*np.log10(np.square(np.diff(a,axis=1)).max(1)+1e-14)
    noise = np.zeros(len(high))
    # Earliest used frame is 200, so padding never enters the history.
    noise[100:] = np.median(np.lib.stride_tricks.sliding_window_view(high,100)[:-1],axis=1)
    return high,noise,low


def cases(root,key,book):
    sheet = xlrd.open_workbook(str(root/book)).sheet_by_index(0)
    starts,marks,others = [],[],[]
    for i in range(1,sheet.nrows):
        cells = sheet.row_values(i)
        p = sorted(100*Fraction(v) for v in cells[4:] if v!='')
        assert len(p)==cells[0] and cells[1] in (0,1)
        if cells[1]:
            starts.append(p[0])
            marks.extend(p)
        else:
            others.append(p)
    starts.sort()
    marks.sort()
    high,noise,low = levels(root/book.replace('.xls','.flac'))
    def count(a,l,r):
        return bisect_left(a,r)-bisect_left(a,l)
    for tick in range(300,len(high)-19,20):
        k = bisect_left(starts,tick)
        if not k or not 100<=tick-starts[k-1]<=800:
            continue
        age = float((tick-starts[k-1])/100)
        pace = float((starts[k-1]-starts[k-2])/100) if k>=2 else 0.
        features = [age,np.log(age),min(10,pace),int(k>=2),min(10,abs(age-pace)),
                    count(starts,tick-800,tick),count(marks,tick-20,tick),
                    count(marks,tick-100,tick)]
        for i,j in [(tick-80,tick-20),(tick-100,tick)]:
            features += [high[i:j].max(),np.median(noise[i:j]),low[i:j].mean(),
                         np.count_nonzero(high[i:j]-noise[i:j]>12)]
        recent = [p for p in others if tick-80<=p[0]<tick-20]
        second = [(int(p[1])+1<=tick,6<=int(p[1])-int(p[0])<=45)
                  for p in recent if len(p)>1]
        confirmed = any(a for a,_ in second)
        assert confirmed==any(len(p)>1 and p[1]<tick for p in recent)
        flags = {P:bool(recent),Q:confirmed,BOTH:any(a and b for a,b in second),
                 BAND:any(b for a,b in second)}
        yield key,features,flags,int(count(starts,tick,tick+20)>0)


def assemble(folder):
    # This checks all book hashes and the 17 eligible FLAC hashes.
    keep = {key for key,_,_ in recordings(folder)}
    books = {Path(p).stem:p for p in pins('inputs.sha256')}
    assert len(keep)==17 and len(books)==27
    data = [row for k in sorted(keep) for row in cases(folder,k,books[k])]
    keys,features,flags,outcomes = zip(*data)
    x,y = np.array(features,float),np.array(outcomes,float)
    cols = {a:np.array([f[a] for f in flags],float) for a in (P,Q,BOTH,BAND)}
    return x,y,np.array(keys),np.array([DATES[k[:6]] for k in keys]),cols


def model(x,y):
    # Ridge 10 on training-standardized slopes, no penalty on intercept.
    mu,sd = x.mean(0),np.maximum(x.std(0),1e-6)
    def transform(v):
        return np.column_stack([np.ones(len(v)),np.clip((v-mu)/sd,-10,10)])
    z = transform(x)
    pen = 10*np.eye(z.shape[1])
    pen[0,0] = 0
    b = np.zeros(z.shape[1])
    def loss(beta):
        eta = z@beta
        return np.logaddexp(0,eta).sum()-eta@y+.5*beta@pen@beta
    for _ in range(60):
        q = expit(z@b)
        grad = z.T@(q-y)+pen@b
        if np.max(abs(grad))<1e-6:
            break
        h = z.T@((q*(1-q))[:,None]*z)+pen
        update = np.linalg.solve(h,grad)
        for step in range(25):
            v = b-update*(.5**step)
            if loss(v)<=loss(b)+1e-10:
                break
        else:
            raise RuntimeError('line search')
        b = v
    assert np.max(abs(z.T@(expit(z@b)-y)+pen@b))<1e-5
    return lambda v:transform(v)@b


def estimate(x,y,files,days,cols,screen,arms):
    values = {a:np.full(len(y),np.nan) for a in arms}
    for day in DAYS:
        train = (days!=day)&screen
        test = (days==day)&screen
        for name in arms:
            a = None if name=='base' else P if name=='frozen' else name
            b = Q if name=='frozen' else a
            left = x if a is None else np.column_stack([x,cols[a]])
            right = x if b is None else np.column_stack([x,cols[b]])
            v = model(left[train],y[train])(right[test])
            values[name][test] = 1000*np.logaddexp(0,(1-2*y[test])*v)
    return values


def verify(values,days,y):
    for d,n,h,base,p in zip(DAYS,[2648,2108],[107,69],[161.794,134.881],[3.004,.983],strict=True):
        m = days==d
        b = values['base'][m].mean()
        gain = b-values[P][m].mean()
        print('check',d,m.sum(),int(y[m].sum()),'baseline P',f'{b:.7f}',f'{gain:.7f}',flush=True)
        assert m.sum()==n and y[m].sum()==h
        assert abs(b-base)<=.002 and abs(gain-p)<=.002


def gains(label,values,screen,days):
    results = []
    for d in DAYS:
        m = screen & (days==d)
        v = [(values['base'][m]-values[a][m]).mean() for a in (P,Q,'frozen',BOTH,BAND)]
        print('gain',label,d,*[f'{a:+.7f}' for a in v])
        results.append(v)
    p,q,*_ = np.mean(results,axis=0)
    win = min(v[1] for v in results)>0 and q>=1 and q>=p/2
    print('decision',label,'P_mean Q_mean',f'{p:.7f}',f'{q:.7f}',bool(win))
    return bool(win)


def main(folder):
    data = assemble(folder)
    x,y,files,days,cols = data
    all_rows = np.ones(len(y),bool)
    fits = estimate(*data,all_rows,['base',P])
    verify(fits,days,y)
    fits.update(estimate(*data,all_rows,[Q,'frozen',BOTH,BAND]))
    print('flags columns n targets and flags,flagged_targets for P Q Qband bandOnly')
    for k in [*DAYS,*sorted(set(files))]:
        m = (days==k)|(files==k)
        print('flags',k,m.sum(),int(y[m].sum()),
              *(int(a) for v in cols.values() for a in (v[m].sum(),v[m]@y[m])))
    print('gain columns P Q frozen Qband bandOnly, nats per 1000 ticks')
    gains('full',fits,all_rows,days)
    good = [k for k in sorted(set(files)) if gains('omit_'+k,fits,files!=k,days)]
    print('stability',len(good),'of',len(set(files)),'passed',*good)
    clean = ~np.isin(files,list(DISPUTED))
    alternative = estimate(*data,clean,list(fits))
    gains('refit',alternative,clean,days)


if __name__=='__main__':
    main(Path(sys.argv[1]))
