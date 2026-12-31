"""S121 audit with optional blockwise source reconstruction."""
from pathlib import Path
from math import comb
from bisect import bisect_left,bisect_right
import time,sys
import numpy as np
from scipy.special import expit
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
import s112_verify as old
import s112_axischeck as axes
import s119_verify as independent

ARMS='HBDUT'
MODES='GCRZ'
MAXPROJ=0.


def check_raw(p,raw):
    global MAXPROJ
    spec=old.read('s112-lock.json')
    for n,v in spec['bulk'].items():
        assert axes.sha(n)==v
    with np.load(P/'s107-cache.npz',allow_pickle=False) as cache:
        for b,offset in [(102,0),(99,960)]:
            with np.load(P/f's{b}-events.npz',allow_pickle=False) as z:
                active=axes.locate(z,p,b).ravel()
                assert np.array_equal(np.sort(active),np.flatnonzero(p[f'keep{b}']))
                for a in ARMS:
                    key='H' if a=='B' else a
                    w=dict(H=1280,D=32,T=1,U=4)[key]
                    vec=p['axis'+a] if a!='T' else np.ones(1)
                    sizes=spec['fit'][a]['scales'] if a!='T' else [1.]
                    for j in active:
                        arr=z[f'{j}_{key}']
                        answer=np.einsum('ij,j->i',arr,vec[:w]/sizes[0])
                        if key in 'HD':
                            layer=cache[f'{b}_{j}_{key}']
                            answer+=np.einsum('ij,j->i',layer,vec[w:]/sizes[1])
                        diff=abs(answer-raw[ARMS.index(a),offset+j])
                        assert diff.max()<1.e-7
                        MAXPROJ=max(MAXPROJ,diff.max())


def recenter(x,scale):
    mu=x.sum(1)[:,None]/30
    y=x-mu
    sd=np.sqrt(np.sum(y*y,axis=1)/30)[:,None]
    assert sd.min()>0
    return [x,y,mu+y*scale/sd,y/sd]


def calibration(p,raw,ranks,log):
    global MAXPROJ
    tr=p['keep102']
    te=p['keep99']
    assert tr.sum()==768 and te.sum()==384
    assert not raw[:,~np.r_[tr,te]].any() and not ranks[:,:,~te].any()
    rows=iter(old.get('s121-scales.csv'))
    for i,a in enumerate(ARMS):
        x=raw[i,:960][tr]
        y=raw[i,960:][te]
        delta=x-x.sum(1)[:,None]/30
        sigma=np.sqrt(np.sum(delta*delta,axis=1)/30)
        b=np.sqrt(np.sum(sigma*sigma)/768)
        orig=y-y.sum(1)[:,None]/30
        predicted=np.sqrt(30)*orig/np.linalg.norm(orig,axis=1)[:,None]
        err=abs(predicted-p[a][te]).max()
        assert err<=1e-7 and abs(log['errors'][a]-err)<1e-8
        MAXPROJ=max(MAXPROJ,err)
        for k,(s,t) in enumerate(zip(recenter(x,b),recenter(y,b))):
            ordered=sorted(s.ravel().tolist())
            flat=t.ravel().tolist()
            check=[bisect_left(ordered,v)-(len(ordered)-bisect_right(ordered,v)) for v in flat]
            assert np.array_equal(check,ranks[i,k,te].ravel()),(a,k)
            outside=sum(int(v<ordered[0] or v>ordered[-1]) for v in flat)
            old.verify(next(rows),arm=a,mode=MODES[k],train=s.size,transfer=t.size,outside=outside,
                       train_within=np.sqrt(s.var(1).mean()),train_between=s.mean(1).std(),
                       test_within=np.sqrt(t.var(1).mean()),test_between=t.mean(1).std())
    assert next(rows,None) is None


def audit_coordinates(z,t,name,summary,draws):
    # Axes are placement, draw, law, rendering, event.
    ss=(t*t).sum((2,3,4))
    zz=(z*z).sum((2,3,4))
    cross=(z*t).sum((2,3,4))
    gains=np.stack([(2*cross-zz)/ss,(-2*cross-zz)/ss])
    wins=np.sum(np.min(gains,axis=1)>0,axis=1)
    for j in range(24):
        old.verify(next(draws),**name,draw=j,plus0=gains[0,0,j],plus30=gains[0,1,j],
                   minus0=gains[1,0,j],minus30=gains[1,1,j])
    better=1 if wins[0]>=wins[1] else -1
    n=int(max(wins))
    p=min(1.,sum(comb(24,i) for i in range(25-n))/8388608.)
    error=t-better*z
    pooled=1-(error**2).sum((1,2,3,4))/ss.sum(1)
    mae=np.abs(error).mean((1,2,3,4))
    agree=float((np.sign(z[0])==np.sign(z[1])).sum()/z[0].size)
    extra={}
    for i,law in enumerate('GCSI'):
        for slot,millis in enumerate(('0','30')):
            extra[law+millis]=1-(error[slot,:,i]**2).sum()/(t[slot,:,i]**2).sum()
    ok=bool(p<=.025 and min(pooled)>=.25 and min(extra.values())>0)
    old.verify(next(summary),**name,plus=int(wins[0]),minus=int(wins[1]),polarity=better,p=p,
               skill0=pooled[0],skill30=pooled[1],mae0=mae[0],mae30=mae[1],
               sign_agreement=agree,passed=int(ok),**extra)
    return ok


def temporal(z,a,mode,rows):
    logg=independent.logk(np.sign(z))
    logs=independent.logk(independent.fun(z))
    result=[]
    for pair,t,ids in [('GS',logg-logs,2),('GI',logg,3)]:
        delta=t[:,:,0]-t[:,:,ids]
        votes=[]
        for d in range(24):
            v=delta[:,d].ravel()
            value=min(v,key=abs) if all(v>0) or all(v<0) else 0.
            votes.append(int(np.sign(value))*int(32*(expit(abs(value))-.5)+.5))
        # Enumerate subset sums independently using a frequency dictionary.
        hist={0:1}
        for q in votes:
            nxt=hist.copy()
            for k,n in hist.items():
                nxt[k+q]=nxt.get(k+q,0)+n
            hist=nxt
        total=sum(n for k,n in hist.items() if k<=0)
        assert sum(hist.values())==2**24
        hit=total/2**24<=.025
        old.verify(next(rows),arm=a,mode=mode,pair=pair,plus=sum(k>0 for k in votes),
                   minus=sum(k<0 for k in votes),zero=votes.count(0),positive=sum(k for k in votes if k>0),
                   negative=-sum(k for k in votes if k<0),assignments=total,p=total/2**24,passed=int(hit))
        result.append(hit)
    return result


def verify_outputs(y,ids,ranks):
    u=(y/5000).reshape(24,2,4,30).transpose(0,2,1,3)
    t=np.stack([u,u])
    m=abs(t)*2-1
    summary=iter(old.get('s121-skills.csv'))
    draws=iter(old.get('s121-draws.csv'))
    times=iter(old.get('s121-temporal.csv'))
    coord={}
    signals={}
    for i,a in enumerate('HBDUTYM'):
        for j,mode in enumerate(MODES if i<5 else 'G'):
            if a in 'YM':
                z=t if a=='Y' else m
            else:
                z=ranks[i,j][ids].reshape(24,2,4,2,30).transpose(3,0,2,1,4)/23041
            scores=[audit_coordinates(z,v,dict(arm=a,mode=mode,target=label),summary,draws)
                    for label,v in [('signed',t),('folded',m)]]
            test=temporal(z,a,mode,times)
            if mode=='G':
                coord[a]=scores
                signals[a]=test
    assert all(next(it,None) is None for it in [summary,draws,times])
    ok=coord['Y']==[True,False] and coord['M']==[False,True] and coord['U'][0] and not any(coord['T'])
    valid=all(signals['Y']) and signals['M']==signals['T']==[False,False]
    verdict=dict(coordinates=coord,temporal=signals,controls=ok,time_controls=valid,
                 signed=ok and coord['H'][0],folded=ok and coord['H'][1],
                 mechanism=ok and coord['H'][0] and valid and all(signals['H']),unit_claim=False)
    assert old.read('s121-gates.json')==verdict


def main(large):
    start=time.process_time()
    old.check_files()
    lock=old.read('s121-lock.json')
    audit=old.read('s121-ledger.json')
    assert audit['lock']==old.sha('s121-lock.json') and lock['prior']==old.sha('s120-ledger.json')
    assert lock['axis']==old.sha('s112-lock.json')
    prev=old.read('s120-ledger.json')
    assert prev['prior']==old.sha('s119-ledger.json') and prev['code']['s120_core.py']==old.sha('s120_core.py')
    assert old.read('s119-ledger.json')['lock']==old.sha('s119-lock.json')
    assert old.read('s119-lock.json')['code']['s119_core.py']==old.sha('s119_core.py')
    assert old.sha('s120-gates.json')==prev['outputs']['s120-gates.json']
    assert not old.read('s120-gates.json')['release']
    assert len(lock['code'])==4 and len(audit['outputs'])==4
    checks={**lock['code'],**audit['outputs'],'s121-raw.npy':lock['raw'],
            's121-ranks.npy':lock['ranks'],'s121-scales.csv':lock['scales']}
    for n,h in checks.items():
        assert old.sha(n)==h,n
    raw=np.load(P/'s121-raw.npy',allow_pickle=False)
    ranks=np.load(P/'s121-ranks.npy',allow_pickle=False)
    assert raw.shape==(5,1440,30) and ranks.shape==(5,4,480,30)
    assert ranks.dtype==np.int32 and np.isfinite(raw).all() and abs(ranks).max()<=23040
    with np.load(P/'s112-blind.npz',allow_pickle=False) as p:
        y,ids=old.verify_paths(p)
        if large:
            check_raw(p,raw)
        calibration(p,raw,ranks,lock)
    verify_outputs(y,ids,ranks)
    elapsed=time.process_time()-start
    assert old.MAXERR<=1e-8 and MAXPROJ<=1e-7 and elapsed<1250
    print('PASS S121 verified sources',large,'raw and normalized worst',MAXPROJ,'tables',old.MAXERR,
          'CPU',round(elapsed,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--sources']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--sources' in sys.argv)
