"""Score S29 after proposal lock. No threshold is chosen from the test labels."""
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
from s29_select import TRACKS,LOCK,sha,CASES,VIEWS,ARMS
import s29_source as src

FILES=[ROOT/f's29-{n}.csv' for n in ('table','summary','compare','diagnostics')]
LEDGER=ROOT/'s29-ledger.json'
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
                        base=(0,0,0,3,4,4,4,7)[a]
                        adj,possible=bound(ticks[v],pred[i,c,v,base],keep[slot],truth,z['timing'])
                        if z['hits']==z['proposed']==2 and z['marked']>=.9:
                            assert possible
                    rows.append(dict(draw=i,case=name,view=view,arm=arm,**z,adjacent=adj,possible=possible))
    assert len(rows)==4032
    return rows


def summarize(rows):
    index={(r['arm'],r['case'],r['view'],r['draw']):r for r in rows}
    assert len(index)==4032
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
    for metric in ('order','constant','isolated','quiet'):
        was,now=passed['H-L'][metric],passed['H-G'][metric]
        changes[metric]=dict(metric=metric,before=int(was.sum()),after=int(now.sum()),
                             gains=int((now&~was).sum()),losses=int((was&~now).sum()),net=int(now.sum()-was.sum()))
    useful=int(changes['constant']['net']>=5 and max(changes[n]['losses'] for n in ('order','isolated'))<=2
               and next(r['reliable'] for r in reports if r['arm']=='H-G'))
    return reports,[dict(**q,useful=useful) for q in changes.values()],details


def main():
    start=time.process_time()
    assert not any(p.exists() for p in [*FILES,LEDGER])
    rows=decisions()
    reports=summarize(rows)
    for path,items in zip(FILES,[rows,*reports]):
        save(path,items)
    files=list(ROOT.glob('s29-*.*'))
    size=sum(p.stat().st_size for p in files)
    cpu=time.process_time()-start
    assert size<200*2**20 and cpu<120
    with LEDGER.open('x') as f:
        json.dump(dict(cpu=cpu,bytes=size,hashes={p.name:sha(p) for p in [*FILES,LOCK,TRACKS]}),f,indent=2)
    print('S29 scored 4032 sealed tracks. CPU seconds',round(cpu,3))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
