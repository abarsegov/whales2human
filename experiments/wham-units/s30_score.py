"""Score S30 after proposal lock. No threshold is chosen from the test labels."""
import csv
import json
import sys
import time
from pathlib import Path
from hashlib import sha256
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s28_score import measure,save
from s30_select import TRACKS,LOCK,sha,CASES,VIEWS,ARMS
import s30_source as src

FILES=[ROOT/f's30-{n}.csv' for n in ('table','summary','compare','diagnostics','pairs','localization')]
LEDGER=ROOT/'s30-ledger.json'
DEN=88200


def bound(t,y,mask,truth,timing):
    centers,signs=truth
    exception=np.flatnonzero(signs!=signs[0])
    assert len(exception)==1
    j=int(exception[0])
    assert 0<j<len(centers)-1
    picked=np.flatnonzero(mask)
    if timing<.90 or len(picked)<3:
        return 0,0
    delta=np.abs(t[picked,None]-centers[None,j-1:j+2])
    peaks=delta.argmin(0)
    if not (np.all(delta[peaks,np.arange(3)]<=768*16000*2) and np.all(np.diff(peaks)==1)):
        return 0,0
    # After multiplication by the background polarity, the exception
    # must be the strict minimum for a common offset to isolate it.
    strength=signs[0]*y[picked,1]
    k=peaks[1]
    return 1,int(strength[k]<np.min(np.delete(strength,k)))


def decisions():
    lock=json.loads(LOCK.read_text())
    assert sha(TRACKS)==lock['predictions']
    assert sha256((ROOT/'s28_score.py').read_text('utf8').encode()).hexdigest()=='a3db7c873560e7533d70c993fd60503915361631bc972e632578a0f825cd2678'
    with np.load(TRACKS,allow_pickle=False) as ar:
        pred,keep,ticks=ar['pred'],ar['keep'],ar['ticks']
        assert tuple(ar['cases'])==CASES==src.CASES and tuple(ar['arms'])==ARMS
    rows=[]
    for i in range(24):
        centers,levels=src.latent(i)
        inside=(centers>=96000)&(centers<160000)
        for c,name in enumerate(CASES):
            if name=='Noise':
                truth=(np.empty(0,dtype=np.int64),np.empty(0,dtype=int))
            else:
                truth=(centers[inside]*DEN,np.sign(levels[name][inside]).astype(int))
            for v,view in enumerate(VIEWS):
                for a,arm in enumerate(ARMS):
                    slot=i,c,v,a
                    z=measure(ticks[v],pred[slot],keep[slot],truth)
                    adj=possible=''
                    if name.startswith('Flip'):
                        adj,possible=bound(ticks[v],pred[slot],keep[slot],truth,z['timing'])
                        if z['hits']==z['proposed']==2 and z['marked']>=.9:
                            assert possible
                    rows.append(dict(draw=i,case=name,view=view,arm=arm,**z,adjacent=adj,possible=possible))
    assert len(rows)==5040
    return rows


def summarize(rows):
    index={(r['arm'],r['case'],r['view'],r['draw']):r for r in rows}
    assert len(index)==5040
    reports=[]
    details=[]
    passed={}
    for arm in ARMS:
        def field(case,key):
            return np.array([[index[arm,case,v,i][key] for v in VIEWS] for i in range(24)])
        flags={}
        for name,c in [('binary','Binary'),('spread','Spread')]:
            flags[name]=((field(c,'timing')>=.90)&(field(c,'marked')>=.90)&(field(c,'switch')>=.80)).all(1)
        flags['order']=flags['binary']&flags['spread']
        for name,c in [('plus','Plus'),('minus','Minus')]:
            flags[name]=((field(c,'marked')>=.90)&(field(c,'proposed')==0)).all(1)
        flags['constant']=flags['plus']&flags['minus']
        flags['false_any']=(field('Plus','proposed')+field('Minus','proposed')).any(1)
        adjacent,possible=[],[]
        for name,c in [('flip_plus','FlipPlus'),('flip_minus','FlipMinus')]:
            flags[name]=((field(c,'timing')>=.90)&(field(c,'marked')>=.90)&
                         (field(c,'proposed')==2)&(field(c,'hits')==2)).all(1)
            adjacent.append(field(c,'adjacent').all(1))
            possible.append(field(c,'possible').all(1))
        flags['isolated']=flags['flip_plus']&flags['flip_minus']
        flags['adjacent']=adjacent[0]&adjacent[1]
        flags['possible']=possible[0]&possible[1]
        assert np.all(flags['isolated']<=flags['possible']) and np.all(flags['possible']<=flags['adjacent'])
        for v,view in enumerate(VIEWS):
            flags['noise_'+view]=field('Noise','peaks')[:,v]>0
        flags['all_ok']=flags['order']&flags['constant']&flags['isolated']
        counts={k:int(z.sum()) for k,z in flags.items()}
        reliable=int(min(counts[k] for k in ('order','constant','isolated'))>=20 and
                     max(counts['noise_'+v] for v in VIEWS)<=3)
        reports.append(dict(arm=arm,**counts,reliable=reliable))
        for j,polarity in enumerate(('Plus','Minus')):
            switches=field(polarity,'proposed')
            details.append(dict(arm=arm,background=polarity,
                                **{'changes_'+v:int(switches[:,ix].sum()) for ix,v in enumerate(VIEWS)},
                                **{'records_'+v:int((switches[:,ix]>0).sum()) for ix,v in enumerate(VIEWS)},
                                adjacent=int(adjacent[j].sum()),possible=int(possible[j].sum())))
        flags['quiet']=~flags['false_any']
        passed[arm]=flags
    changes={}
    for metric in ('order','constant','isolated','possible','quiet'):
        was,now=passed['H-G'][metric],passed['H-T'][metric]
        changes[metric]=dict(metric=metric,before=int(was.sum()),after=int(now.sum()),
                             gains=int((now&~was).sum()),losses=int((was&~now).sum()),net=int(now.sum()-was.sum()))
    useful=int(changes['isolated']['net']>=5 and changes['order']['losses']<=2
               and next(r['reliable'] for r in reports if r['arm']=='H-T'))
    return reports,[dict(**q,useful=useful) for q in changes.values()],details


def paired():
    """Diagnostic using a second matched recording after the single-record lock."""
    rows=[]
    totals=[]
    with np.load(TRACKS,allow_pickle=False) as ar:
        pred,keep,ticks=ar['pred'],ar['keep'],ar['ticks']
    for a,arm in enumerate(ARMS):
        success=np.zeros((24,2,3),dtype=bool)
        shares=np.zeros((24,2,3))
        for i in range(24):
            times,levels=src.latent(i)
            changed=np.flatnonzero(levels['Plus']!=levels['FlipPlus'])
            assert len(changed)==1
            true_time=times[changed[0]]*DEN
            for j,pol in enumerate(('Plus','Minus')):
                c=CASES.index(pol)
                other=CASES.index('Flip'+pol)
                for v,view in enumerate(VIEWS):
                    selected=np.flatnonzero(keep[i,c,v,a])
                    delta=pred[i,other,v,a,selected,1]-pred[i,c,v,a,selected,1]
                    hit=False
                    share=0.
                    winner=-1
                    if len(selected) and np.max(abs(delta))>1e-10:
                        k=int(np.argmax(abs(delta)))
                        winner=int(selected[k])
                        match=abs(ticks[v,selected]-true_time)<=2*768*16000
                        assert match.sum()<=1
                        hit=match[k] and ((-1 if j==0 else 1)*delta[k]>0)
                        share=float(np.sum(delta[match]**2)/np.sum(delta**2))
                    success[i,j,v]=hit
                    shares[i,j,v]=share
                    rows.append(dict(draw=i,background=pol,view=view,arm=arm,winner=winner,hit=int(hit),share=share))
        local={pol+'_'+view:int(success[:,j,v].sum()) for j,pol in enumerate(('plus','minus'))
               for v,view in enumerate(VIEWS)}
        joint=success.all(2)
        both=int(joint.all(1).sum())
        totals.append(dict(arm=arm,**local,plus=int(joint[:,0].sum()),minus=int(joint[:,1].sum()),
                           both=both,median_min_share=float(np.median(shares.min((1,2)))),passed=int(both>=20)))
    assert len(rows)==1440 and len(totals)==10
    return rows,totals


def main():
    start=time.process_time()
    assert not any(p.exists() for p in [*FILES,LEDGER])
    rows=decisions()
    reports=summarize(rows)
    for path,items in zip(FILES,[rows,*reports,*paired()]):
        save(path,items)
    files=list(ROOT.glob('s30-*.*'))
    size=sum(p.stat().st_size for p in files)
    cpu=time.process_time()-start
    assert size<200*2**20 and cpu<120
    with LEDGER.open('x') as f:
        json.dump(dict(cpu=cpu,bytes=size,hashes={p.name:sha(p) for p in [*FILES,LOCK,TRACKS]}),f,indent=2)
    print('S30 scored 5040 sealed tracks. CPU seconds',round(cpu,3))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
