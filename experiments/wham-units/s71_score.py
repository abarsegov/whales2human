"""S71. Position and edge comparisons on previously locked similarities."""
import sys,csv,json,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s71_source import ARMS,CASES,SHIFTS,DEN,parameters,sha
from s71_predict import SEAL,PRED,LOCK,load,matrix,matrices,unit
TRUTH=ROOT/'s71-truth.json'
LEDGER=ROOT/'s71-ledger.json'
FIELDS='near left right flanks delta edge margin minflank'.split()
RET=('target0','target101','target99','target103')
COUNTS='quiet present valid stable position beyond bilateral'.split()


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


def metrics(gs,target):
    h=[[off(g) for g in view] for view in gs]
    unavailable=any(x is None for view in h for x in view)
    if unavailable:
        return [dict(valid=0,stable=0,position=0,beyond=0,bilateral=0,
                     **{k:-3. for k in (*FIELDS,*RET)}) for _ in range(2)]
    def dot(a,b):
        return float(np.clip(np.sum(a*b),-1,1))
    edge=1.-sum(dot(a,b) for a,b in zip(*h))/4
    rows=[]
    for view in h:
        near,left,right=[dot(view[0],g) for g in view[1:]]
        flank=(left+right)/2
        delta=near-flank
        margin=delta-edge
        individual=near-max(left,right)
        position=delta>=.05
        beyond=position and margin>=.05
        vals=[near,left,right,flank,delta,edge,margin,individual]
        retention=[dot(g,target) if target is not None else -3. for g in view]
        rows.append(dict(valid=1,stable=int(max(1-near,1-flank,edge)<=.001),
                         position=int(position),beyond=int(beyond),bilateral=int(beyond and individual>=.025),
                         **dict(zip(FIELDS,vals)),**dict(zip(RET,retention))))
    return rows


def gates(totals):
    control=(all(totals['U'][c]['stable']>=20 for c in ('X','Rank','Flat')) and
             totals['U']['Noise']['present']==0)
    out={'control':control}
    for metric in ('position','beyond','bilateral'):
        def ok(a):
            return all(totals[a][c][metric]>=20 for c in ('X','Flat'))
        out[metric]=control and ok('H')
        out[metric+'_shared']=out[metric] and ok('D')
    return out


def summarize(scenes):
    totals={a:{} for a in ARMS}
    for a in ARMS:
        for c in CASES:
            rows=[v for v in scenes if (v['arm'],v['case'])==(a,c)]
            assert len(rows)==24
            total={k:sum(v[k] for v in rows) for k in COUNTS}
            for k in (*FIELDS,*RET):
                values=[v[k] for v in rows if v[k]!=-3.]
                total[k]=float(np.median(values)) if values else None
            totals[a][c]=total
    return dict(totals=totals,gates=gates(totals))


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
        k=q['draw'],q['case'],q['receiver'],q['edge']
        assert k not in keys
        keys[k]=i
        for j,row in enumerate(bundle.T.ravel()):
            assert truth[row]==dict(q,row=int(row),shift=SHIFTS[j])
            found[int(row)]={a:t for a,(t,g) in matrices(data,row).items()}
    assert len(keys)==384 and len(found)==3072
    rows,scenes=[],[]
    for d in range(24):
        z=[parameters(d,r)[1] for r in (0,1)]
        for c in CASES:
            for j,a in enumerate(ARMS):
                part=[]
                quiet=True
                present=False
                for r in (0,1):
                    views=[]
                    for e in (0,1):
                        i=keys[d,c,r,e]
                        bundle=save['bundles'][i]
                        meta=truth[bundle[0,0]]
                        times=np.array(meta['samples'],dtype=np.int64)*DEN
                        gs=[]
                        for k,pair in enumerate(bundle):
                            values=[found[int(u)][a] for u in pair]
                            assert [len(t) for t in values]==save['counts'][i,j,k].tolist()
                            quiet=quiet and all(len(t)==0 for t in values)
                            complete=all(len(t)==len(times)==30 and np.max(abs(t-times))<=560*DEN for t in values)
                            g=matrix(save,i,j,k)
                            present=present or g is not None
                            gs.append(g if complete else None)
                        views.append(gs)
                    target=None
                    if c in ('X','Rank'):
                        x=z[r][1 if c=='X' else 2]
                        target=off(np.outer(x,x))
                    for e,item in enumerate(metrics(views,target)):
                        rows.append(dict(draw=d,case=c,arm=a,receiver=r,edge_layout=e,**item))
                        part.append(item)
                assert len(part)==4
                out=dict(draw=d,case=c,arm=a,quiet=int(quiet),present=int(present))
                for k in COUNTS[2:]:
                    out[k]=int(all(v[k] for v in part))
                for k in (*FIELDS,*RET):
                    out[k]=sum(v[k] for v in part)/4 if all(v[k]!=-3. for v in part) else -3.
                scenes.append(out)
    assert len(rows)==2688 and len(scenes)==672
    result=summarize(scenes)
    filenames={}
    for name,values in [('records',rows),('scenes',scenes)]:
        path=ROOT/('s71-'+name+'.csv')
        if check:
            with path.open(newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in w.items()} for w in values]
        else:
            with path.open('x',newline='') as f:
                writer=csv.DictWriter(f,list(values[0]),lineterminator='\n')
                writer.writeheader()
                writer.writerows(values)
        filenames[path.name]=sha(path)
    path=ROOT/'s71-results.json'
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
    print('PASS S71 position and edge comparisons',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
