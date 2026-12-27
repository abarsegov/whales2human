"""S72. Exact returns and carrier comparisons on previously locked similarities."""
import sys,csv,json,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s72_source import ARMS,CASES,SETS,DEN,frames,steps,sha
from s72_predict import SEAL,PRED,LOCK,load,matrix,matrices,unit
TRUTH=ROOT/'s72-truth.json'
LEDGER=ROOT/'s72-ledger.json'
DETAIL='E Pm Pp Cm Cp Om Op P C O gain against'.split()
FLAGS='valid allvalid exact compensated restored stable'.split()
RAW='E Pm Pp Cm Cp Om Op'.split()


def off(g):
    if g is None:
        return None
    n=len(g)
    h=g.copy()
    np.fill_diagonal(h,0.)
    r=h.sum(axis=1)/(n-2)
    h=h-r[:,None]-r[None,:]+r.sum()/(n-1)
    np.fill_diagonal(h,0.)
    assert np.max(abs(h.sum(axis=0)))<1.e-8
    return unit(h)


def views(z):
    # Endpoints first, then the two plain, compensating and opposite pairs.
    assert len(z) in (4,8)
    vals=[float(z[0]@z[1])]+[float((z[0]+z[1])@v/2) for v in z[2:]]
    return dict(zip(RAW,vals))


def measure(gs,case):
    u=[off(g) for g in gs]
    v=[None if g is None else g.ravel() for g in u]
    out={**dict.fromkeys(FLAGS,0),**dict.fromkeys(DETAIL,-3.)}
    if any(x is None for x in v[:4]):
        return out
    out.update(valid=1,**views(v[:4]))
    out['P']=.5*(out['Pm']+out['Pp'])
    out['exact']=int(out['E']>=.90 and out['E']-max(out['Pm'],out['Pp'])>=.10)
    if case=='Flat':
        out['stable']=int(min(out['E'],out['Pm'],out['Pp'])>=.99)
    if len(v)==4 or any(x is None for x in v[4:]):
        return out
    out.update(allvalid=1,**views(v))
    if case in ('X','Rank'):
        out['stable']=int(min(out[k] for k in RAW)>=.99)
    out['C']=.5*(out['Cm']+out['Cp'])
    out['O']=.5*(out['Om']+out['Op'])
    out['gain']=out['C']-out['P']
    out['against']=out['C']-out['O']
    fixed=all(out['C'+t]-max(out['P'+t],out['O'+t])>=.05 for t in 'mp')
    out['compensated']=int(out['exact'] and fixed)
    out['restored']=int(out['compensated'] and all(abs(out['C'+t]-out['E'])<=.05 for t in 'mp'))
    return out


def frame_counts(arrays):
    def equal(x,y):
        assert x.shape==y.shape==(352,32)
        return float(np.mean(np.all(x==y,axis=1)))
    a,b=arrays[:2]
    v=[equal(a,b)]+[.5*(equal(a,q)+equal(b,q)) for q in arrays[2:]]
    return dict(zip(RAW,v+[-3.]*(7-len(v))))


def scene(d,c,a,part):
    assert len(part)==2
    row=dict(draw=d,case=c,arm=a)
    for name in FLAGS+['quiet','present']:
        row[name]=int((any if name=='present' else all)(w[name] for w in part))
    for name in DETAIL:
        x,y=[v[name] for v in part]
        row[name]=.5*(x+y) if min(x,y)>-3 else -3.
    return row


def gates(totals,emb):
    ctrl=all(totals['U'][c]['stable']>=20 for c in ('X','Rank','Flat')) and totals['U']['Noise']['present']==0
    out=dict(control=ctrl,embeddings=all(emb[c]['pass_count']>=20 for c in ('X','Flat')))
    for k in ('exact','compensated','restored'):
        def ok(a):
            return all(totals[a][c][k]>=20 for c in ('X','Flat'))
        out[k]=ctrl and ok('H')
        out[k+'_shared']=out[k] and ok('D')
    return out


def summarize(scenes,raw):
    totals={a:{} for a in ARMS}
    emb={}
    for c in CASES:
        for a in ARMS:
            records=[v for v in scenes if v['arm']==a and v['case']==c]
            assert len(records)==24
            t={k:sum(v[k] for v in records) for k in FLAGS+['quiet','present']}
            for k in DETAIL:
                x=[v[k] for v in records if v[k]>-3.]
                t[k]=float(np.median(x)) if x else None
            totals[a][c]=t
        ref=[[v for v in raw if v['case']==c and v['draw']==d] for d in range(24)]
        assert all(len(q)==4 for q in ref)
        emb[c]=dict(pass_count=sum(min(t['E'] for t in q)>=.95 for q in ref))
        for k in RAW:
            x=[sum(t[k] for t in q)/4 for q in ref if q[0][k]>-3.]
            emb[c][k]=float(np.median(x)) if x else None
    return dict(totals=totals,embeddings=emb,gates=gates(totals,emb))


def main(check):
    start=time.process_time()
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    assert sha(TRUTH)==json.loads(SEAL.read_text())['truth']
    truth=json.loads(TRUTH.read_text())
    data=load()
    with np.load(PRED,allow_pickle=False) as file:
        save={k:file[k] for k in file.files}
    assert np.array_equal(save['pairs'],data['pairs'])
    keys={}
    found={}
    for i,pair in enumerate(save['pairs']):
        q=truth[pair[0]]
        k=q['draw'],q['case'],q['receiver'],q['variant']
        assert k not in keys and (q['shift'],q['rotation'])==SETS[q['variant']]
        keys[k]=i
        assert truth[pair[1]]==dict(q,row=int(pair[1]),shift=q['shift']+27)
        for row in pair:
            found[int(row)]={a:t for a,(t,g) in matrices(data,row).items()}
    assert len(keys)==1344 and len(found)==2688
    rows,scenes,raw=[],[],[]
    for d in range(24):
        for c in CASES:
            ids=[[keys[d,c,r,k] for k in range(4 if c=='Noise' else 8)] for r in (0,1)]
            for r in (0,1):
                for p in (0,1):
                    frameset=[]
                    for i in ids[r]:
                        row=save['pairs'][i,p]
                        k=truth[row]['shift']
                        ix=np.arange(32,384)+steps(k)-frames(k)[0]
                        assert min(ix)>=0 and max(ix)<459
                        frameset.append(data['latent'][row,ix])
                    raw.append(dict(draw=d,case=c,receiver=r,member=p,**frame_counts(frameset)))
            for j,a in enumerate(ARMS):
                part=[]
                for r in (0,1):
                    quiet=True
                    present=False
                    gs=[]
                    for i in ids[r]:
                        pair=save['pairs'][i]
                        times=np.asarray(truth[pair[0]]['samples'],dtype=np.int64)*DEN
                        det=[found[int(u)][a] for u in pair]
                        assert [len(t) for t in det]==save['counts'][i,j].tolist()
                        quiet=quiet and all(len(t)==0 for t in det)
                        complete=all(len(t)==len(times)==30 and np.max(abs(t-times))<=560*DEN for t in det)
                        g=matrix(save,i,j)
                        present=present or g is not None
                        gs.append(g if complete else None)
                    item=dict(draw=d,case=c,arm=a,receiver=r,quiet=int(quiet),present=int(present),**measure(gs,c))
                    rows.append(item)
                    part.append(item)
                scenes.append(scene(d,c,a,part))
    assert len(rows)==1344 and len(scenes)==672 and len(raw)==384
    result=summarize(scenes,raw)
    filenames={}
    for name,values in [('records',rows),('scenes',scenes),('frames',raw)]:
        path=ROOT/('s72-'+name+'.csv')
        if check:
            with path.open(newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in w.items()} for w in values]
        else:
            with path.open('x',newline='') as f:
                writer=csv.DictWriter(f,list(values[0]),lineterminator='\n')
                writer.writeheader()
                writer.writerows(values)
        filenames[path.name]=sha(path)
    path=ROOT/'s72-results.json'
    if check:
        assert result==json.loads(path.read_text())
    else:
        with path.open('x') as f:
            json.dump(result,f,indent=2,allow_nan=False)
    filenames[path.name]=sha(path)
    ledger=dict(lock=sha(LOCK),files=filenames)
    if check:
        assert ledger==json.loads(LEDGER.read_text())
    else:
        with LEDGER.open('x') as f:
            json.dump(ledger,f,indent=2)
    print('PASS S72 exact and carrier comparisons',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
