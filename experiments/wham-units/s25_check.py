import sys, time, csv, json, hashlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from threadpoolctl import threadpool_limits
from s24_replay import load_records, rounded_edges

R = Path(__file__).resolve().parent
ARMS = ('H','HR','D','U','V','P')
CONDS = ('Missing','Reverse')
START = time.process_time()
def budget():
    if time.process_time()-START > 600:
        raise TimeoutError('600 CPU seconds exceeded; verification incomplete')
def readcsv(name):
    with (R/name).open(newline='',encoding='utf-8-sig') as f:
        reader=csv.DictReader(f)
        assert reader.fieldnames and len(reader.fieldnames)==len(set(reader.fieldnames))
        return list(reader)
def index(rows, fields):
    out={}
    for r in rows:
        key=tuple(r[x] for x in fields)
        assert key not in out, key
        out[key]=r
    return out
def digest(name):
    h=hashlib.sha256()
    with (R/name).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''): h.update(b)
    return h.hexdigest()
def aligned(x,y,n,q,u,L):
    return y-x==u-q and max(x,q)<min(x+n,q+L)
def main():
    seal=json.loads((R/'s24-seal.json').read_text())
    ledger=json.loads((R/'s24-ledger.json').read_text())
    for field,name in [('axes','s22-axes.npz'),('picks','s24-picks.csv'),('limits','s24-limits.json')]:
        assert digest(name)==seal[field], name
    assert digest('s24-seal.json')==ledger['seal'] and digest('s24-table.csv')==ledger['table']
    limits=json.loads((R/'s24-limits.json').read_text())
    picks=index(readcsv('s24-picks.csv'),('arm','condition','method','draw'))
    table=index(readcsv('s24-table.csv'),('arm','condition','method','draw'))
    rows=index(readcsv('s25-queries.csv'),('arm','condition','draw'))
    sums=index(readcsv('s25-summary.csv'),('arm','condition'))
    assert set(rows)=={(a,c,str(i)) for a in ARMS for c in CONDS for i in range(24,48)}
    assert set(sums)=={(a,c) for a in ARMS for c in CONDS}
    perm=[np.random.Generator(np.random.PCG64([26122724,1000,k])).permutation(24) for k in (0,1)]
    truth={}
    for i in range(24,48):
        g=np.random.Generator(np.random.PCG64([26122724,i,0]))
        L=int(g.integers(16,25)); q,t,s=map(int,g.integers(1,40-L,size=3))
        truth[i]=(L,q,t,s)
    with np.load(R/'s22-axes.npz',allow_pickle=False) as f:
        axes={a:np.asarray(f[a],dtype=np.float64) for a in ('H','HR','D')}
    ids=np.arange(24,48)
    with threadpool_limits(limits=1):
        for a in ARMS:
            threshold=limits[a]['triple']
            assert type(threshold) is int and threshold==max(int(picks[a,'Cal','triple',str(i)]['score']) for i in range(24))
            q=load_records(axes,ids,'query',a)
            for cond in CONDS:
                # Put the partner first for both conditions, so set positions are absolute draw order.
                partner_case, replacement_case, third_case = ('forward','null','blank') if cond=='Missing' else ('third','blank','reverse')
                p=load_records(axes,ids,partner_case,a)
                r=load_records(axes,ids,replacement_case,a)
                third=load_records(axes,ids,third_case,a)
                gp=np.einsum('aid,bjd->abij',q,p,optimize=True)
                gr=np.einsum('aid,bjd->abij',q,r,optimize=True)
                gh=np.einsum('aid,bjd->abij',q,third,optimize=True)
                gph=np.einsum('aid,bjd->abij',p,third,optimize=True)
                grh=np.einsum('aid,bjd->abij',r,third,optimize=True)
                original=np.zeros((24,24),bool); replace=np.zeros((24,24),bool); mask=np.zeros(24,bool)
                for n in range(12,29):
                    budget(); m=41-n
                    ep=rounded_edges(q,p,gp,n); er=rounded_edges(q,r,gr,n)
                    eh=rounded_edges(q,third,gh,n)
                    eph=rounded_edges(p,third,gph,n); erh=rounded_edges(r,third,grh,n)
                    for qi in range(24):
                        L,tq,tt,ts=truth[qi+24]; u=tt if cond=='Missing' else ts
                        for x in range(m):
                            hs=np.flatnonzero(eh[qi*m+x]>threshold)
                            if not hs.size: continue
                            for side,edges,cross,sets in ((0,ep,eph,original),(1,er,erh,replace)):
                                ps=np.flatnonzero(edges[qi*m+x]>threshold)
                                if not ps.size: continue
                                ii,jj=np.nonzero(cross[np.ix_(ps,hs)]>threshold)
                                if not ii.size: continue
                                starts=ps[ii]; sets[qi,starts//m]=True
                                if side==0 and not mask[qi]:
                                    for pos in starts:
                                        j,y=divmod(int(pos),m)
                                        if j!=qi or not aligned(x,y,n,tq,u,L):
                                            mask[qi]=True; break
                        budget()
                summary={k:0 for k in ('calls','winners','mask_losses','after_mate','lost','gained','after_all','multiple','placebo_lost','placebo_gained')}
                for qi in range(24):
                    draw=qi+24; key=(a,cond,'triple',str(draw)); row=rows[a,cond,str(draw)]
                    op=original[qi]; rp=replace[qi]; call=int(op.any())
                    pick=picks[key]; sealed=int(int(pick['score'])>threshold)
                    assert call==sealed==int(table[key]['call']), (key,'S24 call')
                    if cond=='Missing':
                        null=(a,'Null','triple',str(draw))
                        assert int(rp.any())==int(int(picks[null]['score'])>threshold)==int(table[null]['call']), (key,'Null')
                    L,tq,tt,ts=truth[draw]
                    side=0 if cond=='Missing' else 1
                    pos=int(pick['j'] if side==0 else pick['k'])
                    y=int(pick['t'] if side==0 else pick['s'])
                    winner=int(bool(call and int(perm[side][pos])==qi and aligned(int(pick['q']),y,int(pick['n']),tq,tt if side==0 else ts,L)))
                    single=np.array([bool(rp[j] or np.any(np.delete(op,j))) for j in range(24)])
                    after=int(single[qi]); lost=int(call and not after); gained=int(not call and after)
                    pl=sum(int(call and not single[j]) for j in range(24) if j!=qi)
                    pg=sum(int(not call and single[j]) for j in range(24) if j!=qi)
                    values={'original_set':''.join(map(str,op.astype(int))),'replacement_set':''.join(map(str,rp.astype(int))), 'single_calls':''.join(map(str,single.astype(int))), 'after_mask':int(mask[qi]),'call':call,'winner_aligned':winner,'after_mate':after,'lost':lost,'gained':gained,'after_all':int(rp.any()),'multiple':int(op.sum()>1),'placebo_lost':pl,'placebo_gained':pg}
                    for k,v in values.items(): assert row[k]==str(v),(key,k,row[k],v)
                    for k,v in {'calls':call,'winners':winner,'mask_losses':call-int(mask[qi]),'after_mate':after,'lost':lost,'gained':gained,'after_all':int(rp.any()),'multiple':int(op.sum()>1),'placebo_lost':pl,'placebo_gained':pg}.items(): summary[k]+=v
                for k,v in summary.items():
                    actual=float(sums[a,cond][k]); expected=v/23 if k.startswith('placebo_') else v
                    assert abs(actual-expected)<1e-9,(a,cond,k,actual,expected)
                budget(); print('verified',a,cond,'CPU',round(time.process_time()-START,2),flush=True)
    budget(); print('PASS independent enumeration; CPU seconds',round(time.process_time()-START,2))
if __name__=='__main__':
    if not __debug__: raise RuntimeError('assertions required')
    main()
