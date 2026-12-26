"""PW. Look only to the left of each forecast cutoff. See past-spectrum-plan.md."""
from pathlib import Path
import sys

import numpy as np
import soundfile as sf

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from pt_read import inventory
from pt_forecast import replay

NAMES = ("T", "N", "R", "P", "X")
HANN = np.hanning(360)
F = np.fft.rfftfreq(360,1/60000)
BANDS = [(F>=lo)&(F<lo+4000) for lo in range(2000,26000,4000)]


def bands(samples):
    assert len(samples)==360
    power=abs(np.fft.rfft((samples-samples.mean())*HANN))**2
    return np.array([power[m].sum() for m in BANDS])


def shape(x):
    z=np.log(.001+x/max(1e-14,x.sum()))
    return z-z.mean()


def logit(p):
    return np.log(p)-np.log1p(-p)


def prefix(times,role,audio,t,forecasts):
    assert len(audio)==60*t and (times<t).all()
    a,b=times[role==0],times[role==1]
    lag=t-a[-1]
    assert 0<lag<=128 and 0<t-b[-1]<=384
    def history(x):
        gap=x[-1]-x[-2] if len(x)>1 else 2048
        return [np.log1p(t-x[-1]),np.log1p(min(2048,gap)),sum(x>=t-384)]
    off=logit(forecasts['B']/4096)
    ok=(lag>=8 and a[-1]>=26)
    timing=[off,logit(forecasts['C1']/4096)-off,*history(a),*history(b),int(ok)]
    feat=np.zeros(27)
    clean=False
    contrast=0.
    if ok:
        mark=a[-1]
        clean=np.count_nonzero((times>=mark-18)&(times<=mark+8))==1
        sig,bg,pre=(bands(audio[(mark+m)*60:(mark+m+6)*60]) for m in (-2,-10,-18))
        excess=max(0.,sig.sum()-bg.sum())
        impulse=bg+excess/6  # matched power on the identical measured background
        assert np.isclose(impulse.sum(),max(sig.sum(),bg.sum()))
        feat=np.r_[np.log(1e-14+np.array([sig.sum(),bg.sum(),pre.sum()])),
                   shape(bg),shape(impulse),shape(pre),shape(sig)]
        contrast=(sig[3:].sum()-sig[:3].sum())/max(sig.sum(),1e-14)
    return np.r_[timing,feat],clean,contrast


def build(root):
    core=[s for s in inventory(root) if s.panel=='core']
    assert len(core)==17
    rows=[]
    probes=0
    for s in core:
        wave,sr=sf.read(root/(s.name+'.flac'),dtype='float64')
        assert sr==60000 and wave.shape==(s.frames,) and np.isfinite(wave).all()
        times,role=np.array(s.points).T
        preds=replay(s,modes=('B','C1'))
        for j,(tick,v) in enumerate(preds.items()):
            t=32*tick
            take=times<t
            vec,clean,contrast=prefix(times[take],role[take],wave[:60*t],t,v.forecast)
            hit=int(np.any((times>=t)&(times<t+32)&(role==1)))
            assert hit==v.label
            if j in (0,len(preds)//2,len(preds)-1):
                # Rebuild PT state after physically removing unobserved annotations.
                from dataclasses import replace
                cut=replace(s,points=[u for u in s.points if u[0]<t])
                q=replay(cut,modes=('B','C1'),stop=tick)
                assert q==v.forecast
                # Decode only the true sample prefix through libsndfile as an extra check.
                short,_=sf.read(root/(s.name+'.flac'),frames=60*t,dtype='float64')
                v2=prefix(times[take],role[take],short,t,q)
                np.testing.assert_array_equal(v2[0],vec)
                probes+=1
            rows.append(np.r_[s.day,s.index,tick,hit,int(clean),contrast,vec])
    table=np.asarray(rows)
    assert table.shape==(1051,42) and table[:,3].sum()==92 and np.isfinite(table).all()
    assert len(set(map(tuple,table[:,:3])))==len(table)
    print('rows, hits, files with rows, prefix checks',len(table),int(table[:,3].sum()),
          len(np.unique(table[:,1])),probes)
    for d in (20,23):
        day=table[table[:,0]==d]
        for name,z in [('all',day),('usable',day[day[:,14]==1]),('isolated',day[day[:,4]==1])]:
            print(d,name,len(z),int(z[:,3].sum()),len(set(z[:,1])))
    return table


def feature(rows,name):
    x=rows[:,6:]
    if name=='T':
        return x[:,:9]
    common=x[:,:18]
    if name=='N':
        return common
    start={'R':18,'P':24,'X':30}[name]
    return np.c_[common,x[:,start:start+6]]


def design(x,train):
    center=x[train].mean(0)
    s=x[train].std(0)
    z=np.clip((x-center)/np.where(s<1e-10,1.,s),-3,3)
    return np.c_[np.ones(len(x)),z]


def logistic(x):
    return 1/(1+np.exp(-x))


def solve(z,y,off):
    # Newton steps with exact logistic Hessian. One column of y per repetition.
    w=np.zeros((y.shape[1],z.shape[1]))
    eye=64*np.eye(z.shape[1])
    for _ in range(30):
        p=logistic(off[:,None]+z@w.T)
        g=(p-y).T@z+64*w
        if abs(g).max()<1e-8:
            break
        h=np.matmul(z.T[None,:,:]*(p*(1-p)).T[:,None,:],z[None,:,:])+eye
        w-=np.linalg.solve(h,g[:,:,None])[:,:,0]
    else:
        raise ArithmeticError("fit failed to converge")
    return w


def predict(rows,y):
    y=np.atleast_2d(y).T
    assert y.shape[0]==len(rows)
    pred=np.zeros((5,len(rows),y.shape[1]))
    offset=rows[:,6]
    for d in (20,23):
        test=rows[:,0]==d
        assert 0<test.sum()<len(rows)
        train=~test
        for j,name in enumerate(NAMES):
            z=design(feature(rows,name),train)
            w=solve(z[train],y[train],offset[train])
            pred[j,test]=logistic(offset[test,None]+z[test]@w.T)
    assert np.all((pred>0)&(pred<1))
    return pred


def compare(rows,y,p):
    y=np.atleast_2d(y).T
    metrics=[]
    for scores in [-np.log2(np.where(y==1,p,1-p)),(p-y)**2]:
        loss=np.stack([scores[:,rows[:,0]==d].mean(axis=1) for d in (20,23)])
        metrics.append(loss)
    metrics=np.stack(metrics) # loss, day, model, replica
    gain=metrics[:,:,:4]-metrics[:,:,4:5]
    worst=gain.mean(axis=1).min(axis=1)
    passed=(worst[0]>=.005)&(gain[0].min(axis=(0,1))>0)&(worst[1]>0)
    return metrics,gain,worst,passed


def controls(rows):
    r=np.random.default_rng(26122604)
    for name,boost in [('null',0),('planted',2)]:
        prob=logistic(rows[:,6]+boost*rows[:,5])
        y=(r.random((200,len(rows)))<prob).astype(float)
        # Batch to bound the Hessian workspace.
        results=[compare(rows,a,predict(rows,a)) for a in np.array_split(y,20)]
        wins=np.concatenate([v[-1] for v in results])
        low=np.concatenate([v[2][0] for v in results])
        print(name,'passes',sum(wins),'of',len(wins),'minimum gain p05/50/95',
              np.percentile(low,[5,50,95]).round(7),'mean events',round(y.sum()/200,3))


def report(rows,label):
    y=rows[:,3]
    p=predict(rows,y)
    m,g,w,ok=compare(rows,y,p)
    print(label,len(y),'hits',int(y.sum()),'pass',bool(ok[0]))
    print('model | log loss 20 23 | Brier 20 23 | mean log, Brier savings of X')
    for j,name in enumerate(NAMES):
        a=m[:,:,j,0].ravel()
        if j<4:
            a=np.r_[a,g[:,:,j,0].mean(1)]
        print(name,' '.join(f'{v:.8f}' for v in a))
    print('minimum log saving',round(float(w[0,0]),8))
    return w[0,0]


def omission(rows):
    # A core file with no eligible bins leaves both fits and evaluation unchanged.
    vals=[]
    for i in sorted(set(rows[:,1])):
        r=rows[rows[:,1]!=i]
        y=r[:,3]
        vals.append(compare(r,y,predict(r,y))[2][0,0])
    print('omissions changing panel, positive, range',len(vals),sum(x>0 for x in vals),
          np.round([min(vals),max(vals)],8))
    report(rows[rows[:,14]==1],'usable')
    report(rows[rows[:,4]==1],'isolated')


if __name__=='__main__':
    mode,root=sys.argv[1],Path(sys.argv[2])
    if mode=='build':
        table=build(root)
        np.save(sys.argv[3],table)
    else:
        x=np.load(root,allow_pickle=False)
        if mode=='control':
            controls(x)
        elif mode=='score':
            report(x,'primary')
        elif mode=='stress':
            omission(x)
        else:
            raise SystemExit('build AUDIO LOCAL.npy | control/score/stress LOCAL.npy')
