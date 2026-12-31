"""S96 portable independent replay from event vectors using direct SVD."""
from pathlib import Path
import hashlib
import json
import csv
import math
from fractions import Fraction
from collections import Counter
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent


def sha(n):
    return hashlib.sha256((ROOT/n).read_bytes()).hexdigest()


def doc(n):
    return json.loads((ROOT/('s96-'+n+'.json')).read_bytes())


def table(n):
    with (ROOT/('s96-'+n+'.csv')).open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def hashes():
    lock=doc('lock')
    seal=doc('seal')
    ledger=doc('ledger')
    assert ledger['lock']==sha('s96-lock.json')
    assert ledger['truth']==seal['truth']==sha('s96-truth.json')
    assert seal['preflight']==lock['preflight']==sha('s96-preflight.json')
    assert lock['seal']==sha('s96-seal.json')
    assert lock['events']==sha('s96-events.npz')
    assert lock['decisions']==sha('s96-blind.json')
    for n,v in {**ledger['files'],**doc('preflight')['scripts']}.items():
        assert sha(n)==v


def length(z):
    m=np.sum(z/len(z),axis=0)
    y=z-m
    size=math.sqrt(np.sum(y*y))
    if not size:
        return None
    return y/size


def matrix(times,x,mode):
    if mode:
        return length(x[mode-1]) if len(x[mode-1])>=10 else None
    if len(times[0])!=len(times[1]) or len(times[0])<10:
        return None
    if any(abs(int(i)-int(j))>98784000 for i,j in zip(*times)):
        return None
    a,b=map(length,x)
    return None if a is None or b is None else length(a+b)


def transfer(x,y):
    if x is None:
        return 0,None
    _,s,vt=np.linalg.svd(x,full_matrices=False)
    if len(s)>1 and s[1]**2>=(1-1e-10)*s[0]**2:
        return 0,None
    scores=np.einsum('ij,j->i',x,vt[0])
    vals=sorted(scores)
    span=vals[-1]-vals[0]
    gaps=[]
    for j in range(1,len(x)):
        if min(j,len(x)-j)*5>=len(x) and 5*(vals[j]-vals[j-1])>=2*span:
            gaps.append((vals[j]+vals[j-1])/2)
    if len(gaps)!=1 or y is None:
        return len(gaps),None
    cut=gaps[0]
    target=[np.dot(v,vt[0])-cut for v in y]
    if any(10*abs(v)<span for v in target):
        return 1,None
    bits=[int(v>0) for v in target]
    if 5*min(bits.count(0),bits.count(1))<len(y):
        return 1,None
    return 1,([int(v>cut) for v in scores],bits)


def solve(matrices):
    data=[]
    n=[]
    for j in range(2):
        k,a=transfer(matrices[j],matrices[1-j])
        n.append(k)
        if a is None:
            data.append(None)
            continue
        joined=a[j]+a[1-j]
        data.append([v^joined[0] for v in joined])
    good=[int(x is not None) for x in data]
    agree=call=0
    if good==[1,1]:
        count=Counter(a^b for a,b in zip(*data))
        agree=max(count.values())
        call=int(agree>=.9*len(data[0]))
    return dict(usable=int(all(x is not None for x in matrices)),candidates=n,
                transfer=good,agree=agree,call=call,labels=data)


def limit(k,n=24):
    def left(w):
        if w==0:
            return 0.
        lo=0.
        hi=1.
        for _ in range(60):
            mid=(lo+hi)/2
            p=sum(math.comb(n,t)*mid**t*(1-mid)**(n-t) for t in range(w,n+1))
            if p<.025:
                lo=mid
            else:
                hi=mid
        return lo
    return [round(left(k),7),round(1-left(n-k),7)]


def bound():
    rows=table('bound')
    assert len(rows)==12
    for row,(i,n) in zip(rows,[(v,t) for v in (1,5,10,20,50,100) for t in (30,60)]):
        p=Fraction(i,1000)
        assert p==Fraction(row['p']) and int(row['n'])==n
        q=(1-p)**n
        for key,v in [('miss',q),('power_max',min(1,Fraction(1,20)/q)),('fp_min_at_80',q*4/5)]:
            assert abs(Fraction(row[key])-v)<=Fraction(1,2*10**10)
        for key,cut in [('necessary_n',Fraction(1,16)),('n_miss_05',Fraction(1,20))]:
            k=int(row[key])
            assert (1-p)**k<=cut<(1-p)**(k-1)
    return Fraction(19,20)**60<=Fraction(1,16)


def draws():
    expected=doc('blind')
    meta=doc('truth')
    idx=np.random.Generator(np.random.PCG64([26123196,24,91])).permutation(384).reshape(24,4,2,2)
    assert np.array_equal(idx,meta['index'])
    rows=table('draws')
    counts=table('noise')
    i=0
    assert len(expected)==len(rows)==1728 and len(counts)==48
    with np.load(ROOT/'s96-events.npz',allow_pickle=False) as ev:
        for d in range(24):
            m=meta['settings'][d]
            truth=[int(x>0) for rec in m for x in rec['delays'][0]]
            b=sum(int(abs(v)<4) for rec in m for v in rec['delays'][1])
            assert b==sum(sum(rec['bridge']) for rec in m)
            for c,panel in enumerate('GRFN'):
                for a in 'HDJKUT':
                    sensor='wh' if a in 'HD' else 'ac'
                    items=[[str(ii)+'_' for ii in ids] for ids in idx[d,c].T]
                    times=[[ev[z+sensor] for z in pair] for pair in items]
                    x=[[ev[z+a] for z in pair] for pair in items]
                    if panel=='N':
                        count=counts[2*d+int(sensor=='ac')]
                        assert count['detector']==sensor and int(count['draw'])==d
                        assert [int(count[k]) for k in ('r0base','r0shift','r1base','r1shift')]==[len(t) for pair in times for t in pair]
                    for mode,name in enumerate(('Pooled','Base','Shift')):
                        z=solve([matrix(times[r],x[r],mode) for r in (0,1)])
                        assert z==expected[i],(d,panel,a,mode)
                        if panel=='R' and b==0:
                            assert expected[i]==expected[i-18]
                        cov=panel!='N'
                        for r in (0,1):
                            for v in ((0,1) if mode==0 else (mode-1,)):
                                ts=times[r][v]
                                cov=cov and len(ts)==30 and all(abs(int(t)-88200*k)<=49392000 for t,k in zip(ts,m[r]['samples']))
                        correct=-1
                        if panel=='G' and cov and z['call']:
                            correct=min(max(Counter(u^v for u,v in zip(labels,truth)).values()) for labels in z['labels'])
                        row=dict(draw=d,arm=a,view=name,panel=panel,bridges=b,covered=int(cov),usable=z['usable'],
                            cand0=z['candidates'][0],cand1=z['candidates'][1],tran0=z['transfer'][0],
                            tran1=z['transfer'][1],agree=z['agree'],call=z['call'],worst_hits=correct,
                            recovery=int(correct>=54))
                        assert {k:str(v) for k,v in row.items()}==rows[i],i
                        i+=1
    return rows

def summaries(rows):
    summaries=table('summary')
    pairs=table('paired')
    assert len(summaries)==72
    arm_counts={}
    u={}
    computed=[]
    pos=0
    for arm in 'HDJKUT':
        for view in ('Pooled','Base','Shift'):
            subset=[r for r in rows if (r['arm'],r['view'])==(arm,view)]
            calls=[]
            for p in 'GRFN':
                col=[v for v in subset if v['panel']==p]
                assert len(col)==24
                def total(k):
                    return sum(int(v[k]) for v in col)
                def eq(k):
                    return sum((v['cand0']=='1')+(v['cand1']=='1')==k for v in col)
                calls.append(total('call'))
                metric='recovery' if p=='G' else 'call'
                if p=='G':
                    recovery=total('recovery')
                if arm=='U' and view=='Pooled':
                    u[p]=[int(v[metric]) for v in col]
                low,high=limit(total(metric))
                ref=dict(arm=arm,view=view,panel=p,covered=total('covered'),usable=total('usable'),
                         candidates=total('cand0')+total('cand1'),one_source=eq(1),two_sources=eq(2),
                         one_direction=sum(v['tran0']!=v['tran1'] for v in col),
                         calls=total('call'),recovery=total('recovery'),lo=low,hi=high)
                assert summaries[pos]=={k:str(v) for k,v in ref.items()},(arm,view,p)
                pos+=1
            if view=='Pooled':
                ok=recovery>=20 and calls[2]<2 and calls[3]<2
                arm_counts[arm]=dict(calls=calls,recovery=recovery,basic=ok,full=ok and calls[1]<2)
            counter=Counter()
            for d in range(24):
                match=[v for v in subset if int(v['draw'])==d]
                assert len(match)==4 and ''.join(v['panel'] for v in match)=='GRFN'
                counter[int(match[0]['bridges']),match[0]['call']+match[1]['call']]+=1
            for b in sorted({key[0] for key in counter}):
                vals=[counter[b,k] for k in ['11','00','10','01']]
                computed.append(dict(arm=arm,view=view,bridges=b,draws=sum(vals),
                                     both=vals[0],neither=vals[1],only_G=vals[2],only_R=vals[3]))
    assert pairs==[{k:str(v) for k,v in row.items()} for row in computed]
    return arm_counts,u


def latent(u):
    refs=table('latent')
    meta=doc('truth')['settings']
    assert len(refs)==72
    summary={}
    for c,p in enumerate('GRF'):
        success=[]
        known=seen=0
        for d,records in enumerate(meta):
            x=[np.array(r['delays'][c])[:,None] for r in records]
            response=solve([length(v) for v in x])
            vals=np.concatenate(x).flatten()
            hit=-1
            if not c and response['call']:
                score=[np.sum((vals>0)==np.array(labels)) for labels in response['labels']]
                hit=int(min(max(s,len(vals)-s) for s in score))
            gap=int(all(abs(v)>=4 for v in vals))
            count=sum(sum(r['bridge']) for r in records)
            if c==1:
                assert gap==int(count==0)
            ref=dict(draw=d,panel=p,bridges=count,call=response['call'],worst_hits=hit,
                     recovery=int(hit>=54),support_gap=gap,
                     cand0=response['candidates'][0],cand1=response['candidates'][1],
                     tran0=response['transfer'][0],tran1=response['transfer'][1],agree=response['agree'])
            assert refs[d*3+c]=={k:str(v) for k,v in ref.items()},(d,c)
            success.append(ref['recovery'] if not c else response['call'])
            known+=gap
            seen+=response['call'] if not gap else 0
        counts=Counter(zip(success,u[p]))
        summary[p]=dict(success=sum(success),both=counts[1,1],neither=counts[0,0],
                        only_latent=counts[1,0],only_U=counts[0,1],support_gap=known,calls_with_middle=seen)
    summary['calibrated']=summary['G']['success']>=20 and summary['R']['success']<2 and summary['F']['success']<2
    return summary


def main():
    hashes()
    allowed=bound()
    results,u=summaries(draws())
    probe=latent(u)
    calibrated=results['U']['basic'] and all(v<2 for v in results['T']['calls'])
    full=calibrated and results['H']['full']
    gates=dict(arms=results,latent=probe,calibrated=calibrated,basic=calibrated and results['H']['basic'],
               full=full,sampling_bound_allows=allowed,supported=full and allowed and probe['calibrated'])
    assert doc('gates')==gates
    print('PASS S96 independent 1728 decisions, 72 summaries, 72 latent controls, noise, paired tables and exact gates')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main()
