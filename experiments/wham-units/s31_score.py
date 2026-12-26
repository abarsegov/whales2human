"""S31. Score locked proposals and evaluate local response at the true target separately."""
import json
from pathlib import Path
import sys
import time
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s31_pairs import (ARMS,VIEWS,REFS,STEP,CAL,CAL_LOCK,PROP,PROP_LOCK,TRACKS,LOCK,
                       register,read,save,code,sha)
import s31_source as src

FILES=('truth','decisions','shape','summary','increments')


def table(name):
    return ROOT/('s31-'+name+'.csv')


def verify():
    prop=json.loads(PROP_LOCK.read_text())
    cal=json.loads(CAL_LOCK.read_text())
    locked=json.loads(LOCK.read_text())
    seal=ROOT/'s31-seal.json'
    stamp=json.loads(seal.read_text())
    ref=ROOT/'s31-ref.json'
    assert sha(PROP)==prop['proposals'] and sha(CAL_LOCK)==prop['cal']
    assert sha(CAL)==cal['thresholds'] and code('s31_pairs.py')==cal['code'] and sha(LOCK)==cal['lock']
    assert sha(TRACKS)==locked['predictions'] and sha(seal)==locked['seal']
    assert sha(ref)==stamp['ref'] and code('s31_source.py')==json.loads(ref.read_text())['source']
    assert len(read(PROP))==2688
    return sum(x['cpu'] for x in (prop,cal,locked))


def truth():
    rows=[]
    for i in range(20,44):
        times,j,u,levels=src.latent(i)
        assert np.allclose(np.diff([levels[k][j] for k in ('Low','Minus','Plus','High')]),2*u,
                           rtol=0.,atol=1e-12)
        rows.append(dict(draw=i,sample=times[j],u=u))
    save(table('truth'),rows)
    return {r['draw']:(int(r['sample'])*88200,r['u']) for r in rows}


def main():
    start=time.process_time()
    cpu=verify()
    targets=truth()
    with np.load(TRACKS,allow_pickle=False) as z:
        ticks=z['ticks']
        ix={k:j for j,k in enumerate(zip(z['draw'],z['case'],z['view']))}
        score=z['pred'][:,:,:,1]
        keep=z['keep'][:,0,:]
    directions={('Minus','Cross'):1,('Minus','Within'):-1,('Plus','Cross'):-1,('Plus','Within'):1}
    decisions=read(PROP)
    out=np.zeros((24,4,4,3,3,3),dtype=bool)
    for r in decisions:
        i=int(r['draw'])
        a=ARMS.index(r['arm'])
        v=VIEWS.index(r['view'])
        k=REFS.index(r['ref'])
        e=('Null','Cross','Within').index(r['edit'])
        b=int(r['winner'])
        sign=directions.get((r['ref'],r['edit']),0)
        correct=b>=0 and abs(ticks[0,b]-targets[i][0])<=STEP and sign*float(r['delta'])>1e-10
        r['raw_hit']=int(correct)
        r['hit']=int(correct and int(r['call']))
        out[i-20,a,v,k,e]=[int(r['call']),r['raw_hit'],r['hit']]
    save(table('decisions'),decisions)
    shape=[]
    local=np.zeros((24,4,4,2,2),dtype=bool)
    gains=np.full((24,4,4,2,3),np.nan)
    mapping=[register(ticks[0],t) for t in ticks]
    for (i,(t,u)) in targets.items():
        for k,c in enumerate(REFS[:2]):
            peaks=np.flatnonzero(keep[ix[i,c,'A']] & (abs(ticks[0]-t)<=STEP))
            assert len(peaks)<=1
            p=int(peaks[0]) if len(peaks) else -1
            for v,view in enumerate(VIEWS):
                j=int(mapping[v][p]) if p>=0 else -1
                for a,arm in enumerate(ARMS):
                    inc=np.full(3,np.nan)
                    if j>=0:
                        inc=np.diff([score[ix[i,h,view],a,j] for h in ('Low','Minus','Plus','High')])
                    l,m,h=inc
                    rising=bool(np.all(inc>0))
                    center=bool(m>0 and m>2*max(abs(l),abs(h)))
                    shape.append(dict(draw=i,arm=arm,view=view,ref=c,peak=p,query=j,
                                      L=l,C=m,U=h,rising=int(rising),center=int(center)))
                    local[i-20,a,v,k]=[rising,center]
                    gains[i-20,a,v,k]=inc/(2*u)
    save(table('shape'),shape)
    summary=[]
    increments=[]
    for a,arm in enumerate(ARMS):
        for v,label in enumerate((*VIEWS,'All')):
            sel=slice(None) if v==4 else slice(v,v+1)
            good=out[:,a,sel,:2,1:,1:].all((1,2))
            raw_c,c=good[:,0].T
            raw_w,w=good[:,1].T
            fp=out[:,a,sel,:,0,0].any(1)
            fs,fn=fp[:,:2].any(1),fp[:,2]
            rising,center=local[:,a,sel].all((1,2)).T
            passed=int(c.sum()>=20 and w.sum()>=20 and (fs|fn).sum()<=3)
            summary.append(dict(arm=arm,view=label,cross=c.sum(),within=w.sum(),raw_cross=raw_c.sum(),
                                raw_within=raw_w.sum(),false_any=(fs|fn).sum(),false_sign=fs.sum(),
                                false_noise=fn.sum(),cross_only=(c&~w).sum(),within_only=(w&~c).sum(),
                                rising=rising.sum(),center=center.sum(),transfer=passed))
            g=gains[:,a,sel].reshape(-1,3)
            use=g[np.isfinite(g).all(1)]
            l,m,h=np.median(use,axis=0) if len(use) else [float('nan')]*3
            increments.append(dict(arm=arm,view=label,n=len(use),L=l,C=m,U=h))
    save(table('summary'),summary)
    save(table('increments'),increments)
    joint={r['arm']:r for r in summary if r['view']=='All'}
    center={k:int(r['center']) for k,r in joint.items()}
    lead=bool(center['H-G']>=20 and center['H-G']>=5+max(center['P'],center['D-G']) and center['HR-G']<20)
    cpu+=time.process_time()-start
    files={table(n).name:sha(table(n)) for n in FILES}
    size=sum(f.stat().st_size for f in ROOT.glob('s31-*') if f.is_file())
    assert size<256*2**20 and cpu<300
    with (ROOT/'s31-ledger.json').open('x') as f:
        json.dump(dict(outputs=files,proposal_lock=sha(PROP_LOCK),code=code('s31_score.py'),
                       transfer=joint['H-G']['transfer'],center_lead=lead,cpu=cpu,bytes=size),f,indent=2)
    print('Sealed scores and shape analysis, CPU seconds',round(cpu,2),'bytes',size)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
