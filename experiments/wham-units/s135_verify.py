"""S135 independent verification of measured scalar projections, ranks and comparisons."""
from pathlib import Path
from bisect import bisect_left,bisect_right
from itertools import combinations
from collections import Counter
import sys,time
import numpy as np
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
import s112_verify as old
from fractions import Fraction as Q
from math import comb


def array(file):
    return np.load(P/file,allow_pickle=False)


def validate(raw,ticks):
    prior=old.read('s112-lock.json')['fit']['U']
    fit=old.read('s122-fit.json')
    axes=array('s122-axes.npy')
    with array('s112-blind.npz') as p:
        u=p['axisU']
    with array('s135-events.npz') as events:
        worst=0.
        for i in range(288):
            def bank(name):
                return events[str(i)+'_'+name]
            for a,det in enumerate(('wh','ac')):
                t=ticks[i,a]
                assert np.array_equal(t[t>=0],bank(det))
            for j in range(5):
                if j in (0,1,3):
                    family,tag=(4,'D') if j==3 else (0,'H')
                    q=np.hstack([bank(tag+s)/f for s,f in zip(['','S'],fit[family]['scales'])])
                    value=np.einsum('ij,j->i',q,axes[family,int(j!=0),:q.shape[1]])
                elif j==2:
                    value=np.einsum('ij,j->i',bank('U'),u)/prior['scales'][0]
                else:
                    value=bank('T')[:,0]
                n=len(value)
                error=float(np.max(abs(value-raw[j,i,:n]),initial=0.))
                assert error<=1e-7 and np.isnan(raw[j,i,n:]).all()
                worst=max(error,worst)
    return worst


def rebuild(raw,times):
    with array('s112-blind.npz') as ref:
        selection=np.flatnonzero(ref['keep102'])
    tr1=array('s122-raw.npy')
    tr2=array('s121-raw.npy')
    full=array('s135-ranks.npy')
    values={}
    for j,(label,vec) in enumerate(zip('HVUDT',(tr1[0],tr1[1],tr2[3],tr1[5],tr2[4]))):
        ref=sorted(vec[selection].flatten().tolist())
        assert len(ref)==23040
        recovered=np.zeros_like(full[j])
        for i in range(288):
            n=sum(times[i,int(label in 'UT')]>=0)
            assert np.isfinite(raw[j,i,:n]).all() and np.isnan(raw[j,i,n:]).all()
            for k,z in enumerate(raw[j,i,:n]):
                recovered[i,k]=bisect_left(ref,z)+bisect_right(ref,z)-23040
        assert np.array_equal(full[j],recovered)
        values[label]=recovered
    return values


def main(compact):
    seal=old.read('s135-seal.json')
    lock=old.read('s135-lock.json')
    ledger=old.read('s135-ledger.json')
    assert old.sha('s135-seal.json')==lock['seal']
    assert old.sha('s135-truth.json')==seal['truth']
    assert old.sha('s135-lock.json')==ledger['lock']
    assert old.sha('s135-observations.npz')==lock['observations']
    assert old.sha('s135-ranks.npy')==lock['ranks']
    assert all(old.sha(k)==v for k,v in {**ledger['outputs'],**lock['code']}.items())
    with array('s135-observations.npz') as z:
        raw,times=z['raw'],z['times']
    error='compact' if compact else validate(raw,times)
    values=rebuild(raw,times)
    truth=old.read('s135-truth.json')
    ids=np.random.Generator(np.random.PCG64((261231135,24,91))).permutation(288).reshape(24,3,2,2)
    assert ids.tolist()==truth['index']
    rows=old.get('s135-detectors.csv')
    by_key={(int(t['slot']),t['detector']):t for t in rows}
    assert len(rows)==len(by_key)==576
    ok=True
    for draw,group in enumerate(ids):
        for r in [0,1]:
            target=np.array(truth['settings'][draw][r]['samples'])*88200
            for c in range(3):
                pair=group[c,:,r]
                detectors=[list(t[t!=-1]) for i in pair for t in times[i]]
                n=len(detectors[0])
                keep=n>=10 and all(len(q)==n for q in detectors)
                keep=keep and all(max(q)-min(q)<=98784000 for q in zip(*detectors))
                ok=ok and keep==(c!=2)
                for j,t in enumerate(detectors):
                    i=int(pair[j//2])
                    det=['wh','ac'][j%2]
                    gap=int(max(abs(target-t))) if c<2 and len(t)==30 else None
                    if c!=2:
                        ok=ok and gap is not None and gap<=49392000
                    old.verify(by_key[i,det],panel='BIN'[c],draw=draw,record=r,slot=i,detector=det,
                               ms=(j//2)*30,count=len(t),eligible=int(keep),max_error_ticks=gap)
    for file,code in ledger['inputs'].items():
        assert old.sha(file)==code
    gates=dict(eligible=ok,primary={},secondary={},unit_claim=False,field_claim=False)
    if ok:
        comparisons(truth,values,gates)
    assert old.read('s135-gates.json')==gates
    print('PASS S135 independent events, decisions and permutations, projections',error,'eligible',ok)


def expect(row,**fields):
    assert row=={k:str(v) for k,v in fields.items()},(row,fields)


def pairs(c):
    idx={'A':[(0,1)],'F':[(2,3)],'AF':[(0,3)],'FA':[(1,2)]}
    idx.update(within=idx['A']+idx['F'],across=idx['AF']+idx['FA'])
    for key,ij in idx.items():
        freq=Counter((z[i],z[j]) for z in c for i,j in ij)
        n=sum(freq.values())
        bad=freq[-1,-1]
        same=bad+freq[1,1]
        opposite=freq[1,-1]+freq[-1,1]
        m=sum((int(i==-1)+int(j==-1))*k for (i,j),k in freq.items())
        yield key,dict(total=n,agreement=same,conflict=opposite,missing=n-same-opposite,both=bad,
                     errors=m,rate=Q(bad,n),wrong_agree=Q(bad,same) if same else '',
                     repeat=Q(2*bad,m) if m else '')


def decision(label,absent,prob,h1,h2,contrast=None):
    if label=='U':
        return 'reference'
    if absent:
        return 'abstention'
    passed=(prob*100<=1 and h1>0 and h2>0 and (contrast is None or contrast*100>1))
    return 'yes' if passed else 'no'


def independently_ordered(new,values,law,label):
    prior=old.read('s131-truth.json')
    table=array('s131-ranks.npy')
    direct=[]
    matching=[]
    for d,group in enumerate(new['settings']):
        row=[]
        aligned=[]
        for r,rec in enumerate(group):
            src=prior['settings'][d][r]
            assert src['samples']!=rec['samples'] and src['delays']==rec['delays']
            batch=[]
            for t,x in enumerate(rec['delays'][law]):
                key=(x>0,sum(abs(x)>v for v in [.125,.25,1.,3.]))
                ids=prior['index'][d][law]
                j=1 if label=='H2' else 2
                axis='V' if label=='H2' else 'U'
                signs=[int(table[j,ids[s][r],t]) for s in range(2)]
                signs.extend(int(values[axis][new['index'][d][law][s][r],t]) for s in range(2))
                polarity=(1 if x>0 else -1)*(1 if label=='H2' else -1)
                result=tuple(polarity*((v>0)-(v<0)) for v in signs)
                row.append(result)
                batch.append((key,t,result))
            if law==0:
                assert sorted(Counter(z[0] for z in batch).values())==[3]*10
                aligned.extend(v for k,t,v in sorted(batch))
        direct.append(row)
        matching.append(aligned)
    return np.array(direct,dtype=np.int8),np.array(matching,dtype=np.int8)


def cross(u,v):
    return np.sum(u[:,:,0]&v[:,:,3],axis=1)+np.sum(u[:,:,1]&v[:,:,2],axis=1)


def excess(w):
    count=len(w)
    actual=Q(int(cross(w,w).sum()),120*count)
    null=Q(sum(int(cross(w,np.roll(w,i,axis=0)).sum()) for i in range(count)),120*count*count)
    return actual,null,actual-null


def comparisons(truth,values,gates):
    rng=np.random.default_rng(261231135)
    maps=np.tile(np.arange(24),(32768,1))
    for row in maps[1:]:
        rng.shuffle(row)
    assert np.all(np.sort(maps)==maps[0])
    total=array('s135-scores.npy')
    assert total.shape==(32768,6)
    ptab,dtab,mtab,rtab=[iter(old.get('s135-'+n+'.csv')) for n in ('pairs','draws','primary','reference')]
    column=0
    for k,panel in [(1,'I'),(0,'B')]:
        for label in ('H2','U'):
            x,match=independently_ordered(truth,values,k,label)
            assert x.shape==(24,60,4)
            tag=dict(panel=panel,method=label)
            for h,r in pairs(x.reshape(-1,4)):
                expect(next(ptab),**tag,pair=h,**r)
            diffs=[]
            for d,b in enumerate(x):
                terms={h:v['both'] for h,v in pairs(b)}
                net=terms['within']-terms['across']
                expect(next(dtab),**tag,draw=d,**terms,net=net,abstain=int((b==0).sum()))
                diffs.append(Q(net,120))
            n=sum(v>Q(1,100) for v in diffs)
            p=1-Q(sum(comb(24,j) for j in range(n)),1<<24)
            first,second=sum(diffs[:12])/12,sum(diffs[12:])/12
            delta=(first+second)/2
            zeros=int((x==0).sum())
            ans=decision(label,zeros,p,first,second,delta)
            expect(next(mtab),**tag,abstain=zeros,delta=delta,first=first,second=second,wins=n,p=p,pass_rule=ans)
            if label=='H2':
                gates['primary'][panel]=ans
            tasks=[(panel,x)]
            if k==0:
                tasks.append(('M',match))
            for code,c in tasks:
                w=c<0
                q,null,change=excess(w)
                u,v=[excess(t)[2] for t in np.split(w,2)]
                totals=[]
                for group in np.split(maps,128):
                    right=w[group]
                    totals.extend(((w[None,:,:,0]&right[:,:,:,3]).sum((1,2))+
                                   (w[None,:,:,1]&right[:,:,:,2]).sum((1,2))).tolist())
                assert np.array_equal(totals,total[:,column]) and Q(totals[0],2880)==q
                hits=sum(z>=totals[0] for z in totals)
                prob=Q(hits,len(totals))
                flag=decision(label,zeros,prob,u,v)
                expect(next(rtab),design=code,method=label,paired=q,center=null,delta=change,
                       first=u,second=v,tail=hits,p=prob,pass_rule=flag)
                if label=='H2':
                    gates['secondary'][code]=flag
                column+=1
    assert column==6 and all(next(q,None) is None for q in [ptab,dtab,mtab,rtab])


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    tic=time.process_time()
    with threadpool_limits(1):
        main('--check' in sys.argv)
    print('CPU',round(time.process_time()-tic,2))
