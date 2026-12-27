"""S53. Compare transferred prediction and residual shape after the fit seal."""
from pathlib import Path
import csv,sys,json,time
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s53_fit import STAMP,FITS,previous,sources,sha,EFFECTS,POLICIES,REGIONS,MODELS
LEDGER=ROOT/'s53-ledger.json'
GROUPS=dict(Remote=EFFECTS[:2],Exterior=EFFECTS[2:6])
FLAGS=('aligned','shape','explained')


def read():
    previous()
    meta=json.loads(STAMP.read_text())
    assert meta['fits']==sha(FITS) and meta['scripts']==sources()
    with np.load(FITS,allow_pickle=False) as f:
        raw,res,cross=(f[k] for k in ('raw','residual','cross'))
    with np.load(ROOT/'s52-tracks.npz',allow_pickle=False) as f:
        ticks,refs=f['ticks'],f['targets']
    dif=abs(176400*refs[:,:,None]-ticks.sum(0))
    assert dif.min(2).max()<=24576000
    tail=(dif.argmin(2)[:,:,None]-12+np.arange(15)).reshape(24,75)
    assert tail.min()>=0 and tail.max()<435 and np.all(np.diff(tail,axis=1)>0)
    return raw,res,cross,tail


def measure(raw,res,cross,tail):
    rows=[]
    for c,i,k,r in np.ndindex(2,11,4,2):
        y=raw[:,c,i]
        z=res[:,c,i,k-1] if k else y
        w=cross[:,c,i,k-1] if k else y
        if r:
            y,z,w=[np.take_along_axis(a,tail[:,None,:],2) for a in (y,z,w)]
        total=np.mean(y*y,axis=-1)
        assert total.min()>1e-20
        energy=np.mean(z*z,axis=-1)
        rms=np.sqrt(energy)
        retain=energy/total
        forecast=1.-np.mean(w*w,axis=-1)/total
        norm=z/np.maximum(rms[:,:,None],1e-10)
        norm[rms<1e-10]=0.
        a,b=norm[:,0],norm[:,1]
        mat=a@b.T/z.shape[-1]
        sync=np.diag(mat).copy()
        np.fill_diagonal(mat,-2.)
        other=mat.max(1)
        shift=np.mean(a*np.roll(b,(217,30)[r],axis=1),axis=1)
        for d in range(24):
            aligned=int(rms[d].min()>=1e-10 and sync[d]-shift[d]>=.30 and sync[d]>other[d])
            rows.append(dict(draw=d,policy=POLICIES[c],effect=EFFECTS[i],model=MODELS[k],
                             region=REGIONS[r],rms_B=rms[d,0],rms_E=rms[d,1],
                             retain_B=retain[d,0],retain_E=retain[d,1],
                             predict_B=forecast[d,0],predict_E=forecast[d,1],
                             sync=sync[d],shift=shift[d],other=other[d],aligned=aligned,
                             shape=int(aligned and retain[d].min()>=.25),
                             explained=int(forecast[d].min()>=.5)))
    return rows


def match(rows):
    with (ROOT/'s52-measures.csv').open(newline='') as f:
        old={(int(w['draw']),w['policy'],w['effect'],w['region']):w for w in csv.DictReader(f)
             if w['effect'] in EFFECTS[:6]}
    assert len(old)==576
    err=0.
    for w in rows:
        if w['effect'] in EFFECTS[:6] and w['model']=='Original':
            q=old.pop((w['draw'],w['policy'],w['effect'],w['region']))
            assert int(q['aligned'])==w['aligned']
            for col in ('rms_B','rms_E','sync','shift','other'):
                err=max(err,abs(float(q[col])-w[col]))
    assert not old and err<1e-9
    return float(err)


def aggregate(rows):
    by={(w['draw'],w['policy'],w['effect'],w['model'],w['region']):w for w in rows}
    assert len(by)==len(rows)==4224
    per,summary=[],[]
    counts={}
    sets={e:(e,) for e in EFFECTS}
    sets.update(GROUPS)
    for name,items in sets.items():
        counts[name]={}
        for m in MODELS:
            block=[]
            for d in range(24):
                w=dict(draw=d,effect=name,model=m)
                for flag in FLAGS:
                    for r in REGIONS:
                        w[flag+r]=int(all(by[d,p,e,m,r][flag] for e in items for p in POLICIES))
                    w[flag]=w[flag+'Full']*w[flag+'Tail']
                block.append(w)
            per.extend(block)
            counts[name][m]={k:sum(w[k] for w in block) for k in list(block[0])[3:]}
            for r in REGIONS:
                tab=[by[d,p,e,m,r] for d in range(24) for e in items for p in POLICIES]
                row=dict(effect=name,model=m,region=r)
                for key in ('retain','predict','rms'):
                    # Equal weight per contrast, receiver and noise policy. Descriptive only.
                    v=[w[key+'_'+view] for w in tab for view in 'BE']
                    row[key]=float(np.median(v))
                for key in ('sync','shift','other'):
                    row[key]=float(np.median([w[key] for w in tab]))
                for flag in FLAGS:
                    row[flag]=counts[name][m][flag+r]
                summary.append(row)
    return per,summary,counts


def decisions(counts,err):
    smooth=counts['Smooth']['Drift']['shape']
    noise=counts['Noise']['Drift']['shape']
    ok=smooth>=20 and noise<=4
    outcomes={}
    for e in GROUPS:
        a=counts[e]
        outcomes[e]=dict(residual=ok and a['Drift']['shape']>=20,
                         transfers={m:ok and a[m]['explained']>=20 for m in MODELS[1:]})
    return dict(valid=ok,old_max=err,counts=counts,decisions=outcomes)


def main():
    start=time.process_time()
    assert not LEDGER.exists()
    rows=measure(*read())
    err=match(rows)
    per,summary,counts=aggregate(rows)
    gates=decisions(counts,err)
    assert len(per)==1248 and len(summary)==104
    files={}
    for tag,table in [('measures',rows),('draws',per),('summary',summary)]:
        path=ROOT/('s53-'+tag+'.csv')
        with path.open('x',newline='',encoding='utf8') as f:
            out=csv.DictWriter(f,list(table[0]),lineterminator='\n')
            out.writeheader()
            out.writerows(table)
        files[path.name]=sha(path)
    path=ROOT/'s53-gates.json'
    with path.open('x') as f:
        json.dump(gates,f,indent=2,allow_nan=False)
    files[path.name]=sha(path)
    with LEDGER.open('x') as f:
        json.dump(dict(files=files,seal=sha(STAMP),cpu=time.process_time()-start),f,indent=2)
    print('Sealed S53 scores',sha(LEDGER),'controls',gates['valid'])


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
