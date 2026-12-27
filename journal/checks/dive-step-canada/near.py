import pickle,sys,numpy as np,glob,os
WORK=os.environ["WORK"]
from pathlib import Path
from datetime import datetime,timezone
import together as T, box, archive as A
far=T.far; WK=Path(WORK)
r=pickle.load(open(WK/'together.pkl','rb')); cal=r['cal']; box.use(A.PLACES[r['place']])
FILES=sorted((T.begin(p.stem),p) for p in (WK/'clicks').glob('*.npz') if '.tmp' not in p.name); TS=np.array([t for t,_ in FILES])
def heard(lo,hi):
    """all clicks with direction between two times: t, bearing, elevation, snr col1, freq col8; and covered seconds list"""
    out=[]; cov=[]
    for t,p in FILES[np.searchsorted(TS,lo-300):np.searchsorted(TS,hi)]:
        with np.load(p) as z: d=z['d'].astype(float)
        cov.append((t,t+300))
        if len(d)<4: continue
        d,u=box.L.directions(d,cal,box.SNR); k=d[:,8]<far.KHZ; d,u=d[k],u[k]
        if not len(d): continue
        az,el=far.turn(box.bearing(u,cal['up'])),np.degrees(np.arcsin(np.clip(u@np.asarray(cal['up'])/np.linalg.norm(u,axis=1),-1,1)))
        out.append(np.column_stack([t+d[:,0],az,el,d[:,1],d[:,8]]))
    return (np.concatenate(out) if out else np.zeros((0,5))),cov
if __name__=='__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    f,ax=plt.subplots(4,1,figsize=(16,18))
    for a,(lo,hi,y) in zip(ax,[('20210615T10','20210615T16',(40,170)),('20210615T17','20210616T02',(20,180)),('20211010T01','20211010T10',(-180,20)),('20210504T18','20210505T03',(-180,180))]):
        L,H=(datetime.strptime(x,"%Y%m%dT%H").replace(tzinfo=timezone.utc).timestamp() for x in (lo,hi))
        c,cov=heard(L,H); print(lo,len(c),len(cov)*5/60,'h of',(H-L)/3600)
        a.plot((c[:,0]-L)/3600,c[:,1],',',c='k',alpha=.5); a.set_ylim(*y); a.set_title(lo,fontsize=8)
        for s,e in cov: a.plot([(s-L)/3600,(e-L)/3600],[y[0]+1]*2,'g-',lw=2)
    plt.tight_layout(); plt.savefig('b.png',dpi=62)
