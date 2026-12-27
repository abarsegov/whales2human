"""S70. Correspondence and permutation scoring from already locked matrices."""
import sys,csv,json,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s70_source import ARMS,CASES,SHIFTS,DEN,rng,sha
from s70_predict import SEAL,PRED,LOCK,load,matrix,matrices,unit
TRUTH=ROOT/'s70-truth.json'
LEDGER=ROOT/'s70-ledger.json'
VIEWS=('base','pool')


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


def perms(d,x):
    a=rng(d,30)
    b=rng(d,31)
    any_order=np.stack([a.permutation(30) for _ in range(199)])
    same=np.tile(np.arange(30),(199,1))
    for row in same:
        for sign in (-1,1):
            group=np.flatnonzero(x==sign)
            row[group]=b.permutation(group)
    assert np.all(x[same]==x)
    return np.stack([any_order,same])


def test(g,h,shuffles):
    a,b=off(g),off(h)
    if a is None or b is None:
        return dict(valid=0,full=-2.,score=-2.,excess=-2.,reach=-1,extra=-2.,within=-1,
                    hit=0,grade=0),np.full((2,199),-2.)
    assert g.shape==h.shape==(30,30)
    full=float(np.sum(g*h))
    score=float(np.sum(a*b))
    panel=np.einsum('ij,abij->ab',a,b[shuffles[:,:,:,None],shuffles[:,:,None,:]],optimize=False)
    excess,extra=(score-panel.mean(axis=1)).tolist()
    reach,within=(np.round(panel,10)>=np.round(score,10)).sum(axis=1).tolist()
    hit=excess>=.10 and reach<=9
    grade=hit and extra>=.05 and within<=9
    return dict(valid=1,full=full,score=score,excess=excess,reach=reach,extra=extra,within=within,
                hit=int(hit),grade=int(grade)),panel


def clock(gs):
    w=[off(g) for g in gs[:4]]
    if any(q is None for q in w):
        return dict(available=0,near=-2.,sides=-2.,delta=-2.,hit=0)
    n,l,r=[float(np.sum(w[0]*q)) for q in w[1:]]
    f=(l+r)/2
    return dict(available=1,near=n,sides=f,delta=n-f,hit=int(n-f>=.05))


def gates(total):
    def good(a,c,metric='hit'):
        return total[a][c]['pool'][metric]>=20
    def null(a,c,metric='hit'):
        entry=total[a][c]['pool']
        return entry['valid']>=20 and entry[metric]<=1
    def timing(a):
        return all(total[a][c]['clock']>=20 for c in ('X','Flat'))
    control=(all(good('U',c) for c in ('Ref','X','Rank')) and good('U','Rank','grade')
             and good('B','Ref') and null('U','X','grade') and null('U','Flat') and null('B','X') and null('T','X'))
    def signal(a):
        return control and good(a,'Ref') and good(a,'X') and null(a,'Flat')
    def grade(a):
        return control and good(a,'Rank') and good(a,'Rank','grade') and null(a,'X','grade') and null(a,'Flat')
    x=total['H']['X']
    return dict(clock=timing('H'),clock_shared=timing('H') and timing('D'),controls=control,
                transfer=signal('H'),transfer_shared=signal('H') and signal('D'),
                grade=grade('H'),grade_shared=grade('H') and grade('D'),
                pooling=signal('H') and x['gain']>=20 and x['loss']<=1)


def summarize(scenes,rows):
    total={a:{} for a in ARMS}
    for a in ARMS:
        for c in CASES:
            group=[x for x in scenes if x['arm']==a and x['case']==c]
            assert len(group)==24
            q={k:sum(x[k] for x in group) for k in ('quiet','present','available','clock','paired','gain','loss')}
            both=[x for x in group if x['available']]
            for k in ('near','sides','delta'):
                q[k]=float(np.median([x[k] for x in both])) if both else None
            for v in VIEWS:
                sub=[x for x in rows if x['arm']==a and x['case']==c and x['view']==v and x['valid']]
                r={k:sum(x[k] for x in sub) for k in ('valid','hit','grade')}
                for k in ('full','score','excess','extra'):
                    r[k]=float(np.median([x[k] for x in sub])) if sub else None
                q[v]=r
            total[a][c]=q
    return dict(totals=total,gates=gates(total))


def main(check):
    start=time.process_time()
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    assert sha(TRUTH)==json.loads(SEAL.read_text())['truth']
    truth=json.loads(TRUTH.read_text())
    data=load()
    with np.load(PRED,allow_pickle=False) as file:
        save={k:file[k] for k in file.files}
    assert np.array_equal(save['bundles'],data['bundles'])
    keys={}
    found={}
    for i,bundle in enumerate(save['bundles']):
        q=truth[bundle[0,0]]
        k=q['draw'],q['case'],q['receiver']
        assert k not in keys
        keys[k]=i
        for j,row in enumerate(bundle.T.ravel()):
            assert truth[row]==dict(q,row=int(row),shift=SHIFTS[j])
            found[int(row)]={a:t for a,(t,g) in matrices(data,row).items()}
    assert len(keys)==240 and len(found)==1920
    rows,checks,scenes,panels=[],[],[],[]
    for d in range(24):
        x=np.asarray(truth[save['bundles'][keys[d,'X',0],0,0]]['labels'])
        shuffles=perms(d,x)
        for c in CASES:
            for j,a in enumerate(ARMS):
                picked=[]
                clocks=[]
                quiet=True
                present=False
                for r in (0,1):
                    i=keys[d,c,r]
                    bundle=save['bundles'][i]
                    meta=truth[bundle[0,0]]
                    order=np.argsort(meta['identity'])
                    times=np.asarray(meta['samples'],dtype=np.int64)*DEN
                    if c!='Noise':
                        assert np.array_equal(np.sort(meta['identity']),np.arange(30))
                        if c in ('Ref','X'):
                            assert np.array_equal(np.asarray(meta['labels'])[order],x)
                    valid=[]
                    for k,pair in enumerate(bundle):
                        values=[found[int(u)][a] for u in pair]
                        assert [len(z) for z in values]==save['counts'][i,j,k].tolist()
                        quiet=quiet and all(len(z)==0 for z in values)
                        valid.append(all(len(z)==len(times)==30 and np.max(abs(z-times))<=560*DEN for z in values))
                    valid.append(all(valid[k] for k in (0,2,3)))
                    gs=[]
                    for k,complete in enumerate(valid):
                        g=matrix(save,i,j,k)
                        present=present or g is not None
                        gs.append(g[np.ix_(order,order)] if g is not None and complete else None)
                    item=clock(gs)
                    checks.append(dict(draw=d,case=c,arm=a,receiver=r,**item))
                    clocks.append(item)
                    picked.append(gs)
                tests=[]
                for view,k in zip(VIEWS,(0,4)):
                    t,p=test(picked[0][k],picked[1][k],shuffles)
                    rows.append(dict(draw=d,case=c,arm=a,view=view,**t))
                    panels.append(p)
                    tests.append(t)
                paired=all(t['valid'] for t in tests)
                difference=tests[1]['excess']-tests[0]['excess'] if paired else 0.
                avail=all(t['available'] for t in clocks)
                out=dict(draw=d,case=c,arm=a,quiet=int(quiet),present=int(present),available=int(avail),
                         clock=int(all(v['hit'] for v in clocks)),paired=int(paired),
                         gain=int(difference>=.05),loss=int(difference<=-.05))
                for name in ('near','sides','delta'):
                    out[name]=sum(v[name] for v in clocks)/2 if avail else -2.
                scenes.append(out)
    assert len(scenes)==840 and len(rows)==len(checks)==len(panels)==1680
    result=summarize(scenes,rows)
    filenames={}
    path=ROOT/'s70-panels.npy'
    if check:
        np.testing.assert_allclose(np.load(path,allow_pickle=False),np.stack(panels),rtol=0,atol=1e-9)
    else:
        with path.open('xb') as f:
            np.save(f,np.stack(panels),allow_pickle=False)
    filenames[path.name]=sha(path)
    for name,values in [('records',rows),('clock',checks),('scenes',scenes)]:
        path=ROOT/('s70-'+name+'.csv')
        if check:
            with path.open(newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in w.items()} for w in values]
        else:
            with path.open('x',newline='') as f:
                writer=csv.DictWriter(f,list(values[0]),lineterminator='\n')
                writer.writeheader()
                writer.writerows(values)
        filenames[path.name]=sha(path)
    path=ROOT/'s70-results.json'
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
    print('PASS S70 paired geometry and permutations',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
