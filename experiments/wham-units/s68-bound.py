"""S68 supplementary upper bounds after prediction lock. No alternative decisions."""
import itertools,json,sys,time,math
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s68_predict import load,SEAL,LOCK,PRED,sha,matrices,combine,project
from s68_source import DEN


def masks():
    # Choose the orientation that agrees with at least 26 of 30 signs.
    count=sum(math.comb(30,i) for i in range(5))
    changes=np.zeros((count,30),bool)
    offset=0
    for size in range(5):
        n=math.comb(30,size)
        if size:
            cols=np.array(list(itertools.combinations(range(30),size)))
            changes[np.arange(offset,offset+n)[:,None],cols]=True
        assert np.all(changes[offset:offset+n].sum(axis=1)==size)
        offset+=n
    assert offset==count==31931
    codes=changes.astype(np.int64)@(1<<np.arange(30))
    assert len(np.unique(codes))==count
    return np.where(changes,-1.,1.)


def upper(sign,p,m):
    assert p.shape==(30,30) and sum(sign)==0
    raw=m*sign
    # Project centered normalized vectors directly.
    y=raw-raw.mean(axis=1,keepdims=True)
    norm=np.sqrt((y*y).sum(axis=1))
    assert (norm>0).all()
    y/=norm[:,None]
    values=np.einsum('ij,ij->i',y@p,y)
    # Cross-check every value using positive-set sums in an orthonormal basis.
    # The denominator for k positives is k*(30-k)/30.
    e,v=np.linalg.eigh(p)
    basis=v[:,e>.5]
    assert np.max(abs(basis.sum(axis=0)))<1e-6
    basis-=basis.mean(axis=0)
    pos=(raw+1)/2
    k=pos.sum(axis=1)
    assert k.min()>=11 and k.max()<=19
    check=np.sum((pos@basis)**2,axis=1)*30/(k*(30-k))
    assert max(abs(check-values))<1e-8
    return float(values.max())


def main(check):
    start=time.process_time()
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    ledger=json.loads((ROOT/'s68-ledger.json').read_text())
    assert ledger['lock']==sha(LOCK) and all(sha(ROOT/n)==h for n,h in ledger['files'].items())
    t=ROOT/'s68-truth.json'
    assert sha(t)==json.loads(SEAL.read_text())['truth']
    truth=json.loads(t.read_text())
    data=load()
    saved=json.loads(PRED.read_text())
    m=masks()
    out={}
    fields=['unavailable','dominated','reference_block','either','current_candidate','current_issued']
    for mode in ('Line','Space'):
        out[mode]={}
        for c in ('Ref','X'):
            groups=[[] for _ in range(24)]
            for w in saved['rows']:
                b=w['base']
                case=truth[b]
                if (case['case'],w['arm'],w['mode'])!=(c,'H',mode):
                    continue
                sign=np.array(case['labels'])
                tracks=[matrices(data,i)['H'] for i in w['rows']]
                ready,g=combine(tracks)
                p,r=project(g,mode)
                complete=all(len(a)==30 and max(abs(a-np.asarray(case['samples'])*DEN))<=560*DEN
                             for a,gram in tracks)
                valid=bool(complete and ready and p is not None)
                dominated=block=right=False
                if valid:
                    top=upper(sign,p,m)
                    scores=np.array(saved['references']['30-'+str(r)])
                    assert len(scores)==199
                    dominated=bool(w['score']>top+1.e-8)
                    block=bool(np.sum(scores>top+1.e-8)>=10)
                    right=bool(abs(np.dot(sign,w['labels']))>=22)
                    assert not (dominated and right) and not (block and right and w['call'])
                groups[case['draw']].append([not valid,dominated,block,
                    not valid or dominated or block,right,bool(right and w['call'])])
            assert all(len(records)==4 for records in groups)
            arr=np.asarray(groups,bool)
            rows=np.any(arr,axis=1)
            rows[:,4:]=np.all(arr[:,:,4:],axis=1)
            summary=dict(views=dict(zip(fields,arr.sum(axis=(0,1)).tolist())),
                         draws=dict(zip(fields,rows.sum(axis=0).tolist())))
            summary['maximizer_ceiling']=int(np.sum(~np.any(rows[:,0:2],axis=1)))
            summary['issued_ceiling']=24-summary['draws']['either']
            assert summary['maximizer_ceiling']>=summary['draws']['current_candidate']
            assert summary['issued_ceiling']>=summary['draws']['current_issued']
            expected=json.loads((ROOT/'s68-results.json').read_text())['totals']['H'][mode]
            assert summary['draws']['current_candidate']==expected[c.lower()+'_candidate']
            assert summary['draws']['current_issued']==expected[c.lower()]
            summary['draw_ids']={name:np.flatnonzero(rows[:,j]).tolist() for j,name in enumerate(fields)}
            out[mode][c]=summary
    path=ROOT/'s68-bound.json'
    if check:
        assert json.loads(path.read_text())==out
    else:
        with path.open('x') as f:
            json.dump(out,f,indent=2,allow_nan=False)
    print('PASS S68 exhaustive agreement bounds',sha(path),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Require assertions with optional --check')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
