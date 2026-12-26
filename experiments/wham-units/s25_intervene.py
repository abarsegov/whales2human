"""S25. Threshold graph interventions on sealed S24 outputs, no new fit."""
import sys
import csv
import json
import time
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s22_fit import sha
from s22_score import save_csv
from s24_search import features, permutation, lengths, Edge, ARMS

HASH = {
    's24_cache/complete.json':'a697bb363d707bd90ff06501b89e781c273f8d312900d69ae8236a5cc8874357',
    's22-axes.npz':'30e7dffe58be411cbfaf49641f3c06268827e58d37d741563c2b53b2225191ff',
    's24-picks.csv':'33bbbaf63b75ddacaf887d530c08c1e9181fe11308764c588a1dd08f34ac4d82',
    's24-limits.json':'09c6fc6dcb588df31835adf78d53a8078a5913fe8cafa6ae281061210f148db6',
    's24-table.csv':'6000636b2684a609b787893b96a2ccf1d67920e81697ba9593b0426a67929b24',
    's24_search.py':'966651c4fe7328ae3a6187d7a345abc5e7bd3ab48fd7bb08ad82f7495ad3522c',
}
# Disk names of the partner, replacement and unchanged third bank.
SPEC = {'Missing': ('forward','null','blank',0), 'Reverse': ('third','blank','reverse',1)}
TEST = range(24,48)


def positions(side):
    truth=[]
    for i in TEST:
        g=np.random.default_rng(np.random.SeedSequence([26122724,i,0]))
        duration=int(g.integers(16,25))
        starts=g.integers(1,40-duration,3)
        truth.append((starts[0],starts[side+1],duration))
    return np.array(truth)


def edges(q,partner,other,nq,np_,no,cut):
    qp,qo,po = Edge(q,partner), Edge(q,other), Edge(partner,other)
    for n in range(12,29):
        link = csr_matrix(qp.values(n,nq[n],np_[n])>cut)
        from_q = csr_matrix(qo.values(n,nq[n],no[n])>cut)
        from_p = csr_matrix(po.values(n,np_[n],no[n])>cut)
        # A positive sparse matrix entry requires a common third span, including
        # the exact same choice of third bank identity, start and duration.
        paths = from_q @ from_p.T
        ij = link.multiply(paths).nonzero()
        yield n, ij


def supports(data,arm,condition,cut):
    a,b,c,side=SPEC[condition]
    pi,pj=permutation(side),permutation(1-side)
    def stack(label,order):
        return np.stack([data[int(i)+24,label][arm] for i in order])
    q=stack('query',range(24))
    other=stack(c,pj)
    nq,no=lengths(q),lengths(other)
    truth=positions(side)
    sets=np.zeros((2,24,24),dtype=bool)
    mask=np.zeros(24,dtype=bool)
    for bank,label in enumerate((a,b)):
        p=stack(label,pi)
        for n,(x,y) in edges(q,p,other,nq,lengths(p),no,cut):
            i,start=np.divmod(x,41-n)
            j,t=np.divmod(y,41-n)
            partner=pi[j]
            sets[bank,i,partner]=True
            if bank==0:
                q0,t0,d=truth[i].T
                aligned=(partner==i)&(start-q0==t-t0)&(start<q0+d)&(start+n>q0)
                mask[i[~aligned]]=True
    return sets,mask


def bits(x):
    return ''.join(str(int(v)) for v in x)


def table_for(data,arm,condition,cut,picks,old):
    sets,mask=supports(data,arm,condition,cut)
    side=SPEC[condition][3]
    pi=permutation(side)
    truth=positions(side)
    rows=[]
    for h,i in enumerate(TEST):
        key=arm,condition,i
        winner=picks[key]
        a,b=sets[:,h]
        call=int(a.any())
        mate=int(pi[int(winner['jk'[side]])])
        assert call==int(old[key]['call'])==int(int(winner['score'])>cut)
        assert not call or a[mate]
        q0,t0,d=truth[h]
        q,t,n=map(int,(winner['q'],winner['ts'[side]],winner['n']))
        aligned=int(call and h==mate and q-q0==t-t0 and q<q0+d and q+n>q0)
        assert mask[h]<=call and (not call or aligned or mask[h])
        # Replacing one column removes it, leaves the others, then adds its new version.
        count=int(a.sum())
        single=(count-a.astype(int)+b.astype(int))>0
        after=int(single[h])
        nonmates=np.delete(single,h)
        if condition=='Missing':
            assert int(b.any())==int(old[arm,'Null',i]['call'])
        rows.append(dict(arm=arm,condition=condition,draw=i,original_set=bits(a),
                    replacement_set=bits(b),after_mask=int(mask[h]),call=call,
                    winner_aligned=aligned,after_mate=after,lost=call*(1-after),
                    gained=(1-call)*after,after_all=int(b.any()),multiple=int(count>1),
                    placebo_lost=call*int((~nonmates).sum()),
                    placebo_gained=(1-call)*int(nonmates.sum()),single_calls=bits(single)))
    return rows


def aggregate(rows):
    def count(k):
        return sum(r[k] for r in rows)
    return dict(arm=rows[0]['arm'],condition=rows[0]['condition'],calls=count('call'),
                winners=count('winner_aligned'),mask_losses=count('call')-count('after_mask'),
                after_mate=count('after_mate'),lost=count('lost'),gained=count('gained'),
                after_all=count('after_all'),multiple=count('multiple'),
                placebo_lost=count('placebo_lost')/23,placebo_gained=count('placebo_gained')/23)


def read(name):
    with (ROOT/name).open(newline='') as f:
        return {(r['arm'],r['condition'],int(r['draw'])):r for r in csv.DictReader(f)
                if r['method']=='triple'}


def main():
    start=time.process_time()
    qp,sp=ROOT/'s25-queries.csv',ROOT/'s25-summary.csv'
    assert not qp.exists() and not sp.exists()
    for name,expected in HASH.items():
        assert sha(ROOT/name)==expected,name
    data,_=features()
    picks,old=read('s24-picks.csv'),read('s24-table.csv')
    limits=json.loads((ROOT/'s24-limits.json').read_text())
    assert len(picks)==1152 and len(old)==1008
    allrows,summary=[],[]
    for a in ARMS:
        for c in SPEC:
            rows=table_for(data,a,c,limits[a]['triple'],picks,old)
            allrows.extend(rows)
            summary.append(aggregate(rows))
            assert time.process_time()-start<600
    assert (len(allrows),len(summary))==(288,12)
    save_csv(qp,allrows)
    save_csv(sp,summary)
    assert qp.stat().st_size+sp.stat().st_size<10*2**20
    print('Verified original and Missing-to-Null decisions, 6912 interventions, CPU',round(time.process_time()-start,2))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1),np.errstate(invalid='raise',divide='raise',over='raise'):
        main()
