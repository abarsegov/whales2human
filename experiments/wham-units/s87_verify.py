"""CPU audit from S86 compact contrasts, explicit unordered edges and identity sets."""
from pathlib import Path
import json,sys,csv,itertools,statistics,time,math,hashlib
import numpy as np
from scipy.special import betaincinv
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
SIGNALS='HDJKUBT'
TAGS=('Pair','Cross','Scramble','Shift','Single','OneBinary','OneBurst')
M=10**8


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load(n):
    return json.loads((ROOT/n).read_text())


def rows(n):
    with (ROOT/n).open(newline='') as f:
        return list(csv.DictReader(f))


def close(x,y):
    assert math.isclose(float(x),float(y),rel_tol=1e-12,abs_tol=1e-15),(x,y)


def verify_inputs():
    ledger=load('s87-ledger.json')
    assert ledger['lock']==sha(ROOT/'s87-lock.json') and ledger['truth']==sha(ROOT/'s86-truth.json')
    lock=load('s87-lock.json')
    assert lock['scores']==sha(ROOT/'s87-scores.npz')
    assert lock['prior']==sha(ROOT/'s86-ledger.json')=='92c5a2c0a42afc1538064373eeb0396e9b2221a96654cd036214163dfc361ee9'
    assert lock['seal']==sha(ROOT/'s86-seal.json')==load('s86-ledger.json')['seal']
    seal=load('s86-seal.json')
    assert seal['truth']==ledger['truth']
    for catalog in [seal['files'],ledger['files'],lock['scripts']]:
        assert all(sha(ROOT/n)==v for n,v in catalog.items())


def original(d,r):
    def gen(s):
        return np.random.Generator(np.random.PCG64([26122986,d,s]))
    u=[k*x for k in (-1,1) for x in [1/1024]*7+[i/30 for i in range(1,16,2)]]
    u=gen(1).permutation(u)
    ids=gen(2).permutation(np.arange(30)) if r else np.arange(30)
    g=gen(r*100+3)
    t=[int(g.integers(35000,36501))]
    for step in g.integers(2850,3251,29):
        t.append(t[-1]+int(step))
    return dict(u=u.tolist(),ids=ids.tolist(),samples=t)


def matrix(x):
    raw=x[None,:,:]-x[:,None,:]
    return np.sqrt(np.einsum('ijk,ijk->ij',raw,raw))


def reconstruction(x,y=None):
    scale=np.max(x) if y is None else max(np.max(x),np.max(y))
    if y is None:
        q=-np.sum(x*x,axis=0)/(29*(scale*scale if scale else 1.))
        return np.round(M*q).astype(int),None
    g=abs(x-y)
    score=np.sort(g,axis=0)[15]  # zero diagonal adds one entry to 29 comparisons
    divisor=scale if scale else 1.
    return np.rint(score/divisor*M).astype(int),np.rint(g/divisor*M).astype(int)


def compare(v,role):
    win=set()
    ties=0
    total=0
    for i,j in itertools.permutations(range(30),2):
        if abs(role[i])==1/1024 and abs(role[j])>1/1024 and role[i]*role[j]>0:
            total+=1
            if v[i]>v[j]:
                win.add((i,j))
            elif v[i]==v[j]:
                ties+=1
    assert total==112
    return win,ties


def audit_draw(d,settings,idx,scores,draws,edges):
    raw={}
    with np.load(ROOT/f's86-chunk-{d:02d}.npz',allow_pickle=False) as z:
        for r in (0,1):
            assert original(d,r)==settings[r]
            t=settings[r]['samples']
            for c,k in np.ndindex(3,2):
                pre=str(idx[d,c,k,r])+'_'
                for a,f in (('W','wh'),('A','ac')):
                    times=z[pre+f]
                    assert len(times)==len(t) and np.all(np.diff(times)>0)
                    assert all(abs(x*88200-int(y))<=49392000 for x,y in zip(t,times))
                    raw[a,c,k,r]=times
                for a in SIGNALS:
                    distances=matrix(z[pre+'x'+a])
                    assert distances.shape==(30,30)
                    raw[a,c,k,r]=distances
    role=settings[0]['u']
    assert role==settings[1]['u']
    for a in SIGNALS+'WA':
        for tag in TAGS[:4] if a in 'WA' else TAGS:
            views=[]
            groups=[[],[],[]]
            for k,r in np.ndindex(1 if tag=='Shift' else 2,2):
                j=2*k+r
                ids=settings[r]['ids']
                if tag in TAGS[4:]:
                    score,_=reconstruction(raw[a,TAGS.index(tag)-4,k,r])
                else:
                    first=2 if tag=='Scramble' else 1 if tag=='Shift' else 0
                    second=1-k if tag in ('Cross','Shift') else k
                    x,y=raw[a,first,k,r],raw[a,1,second,r]
                    if a in 'WA':
                        score=np.array([abs(int(v)-int(w)) for v,w in zip(x,y)])
                    else:
                        score,e=reconstruction(x,y)
                        if tag=='Pair':
                            assert np.array_equal(e,scores['edges'][d,SIGNALS.index(a),j])
                            for b,c in itertools.combinations(range(30),2):
                                count=int(abs(role[ids[b]])==1/1024)+int(abs(role[ids[c]])==1/1024)
                                groups[count].append(int(e[b,c]))
                expected=scores[tag+'_'+a][d,j]
                assert np.array_equal(score,expected),(d,a,tag,j)
                views.append(compare(dict(zip(ids,score)),role))
            if tag=='Pair' and a in SIGNALS:
                entry=edges[d,a]
                for key,g in zip(('anchor','between','changed'),groups):
                    close(entry[key],statistics.median(g)/M)
            row=draws[d,tag,a]
            q=[2*len(w)+ties for w,ties in views]
            same=len(set.intersection(*(w for w,t in views)))
            assert int(row['views'])==len(q) and int(row['same'])==same
            assert [int(row['q'+str(i)]) for i in range(4)]==q+[-1]*(4-len(q))
            assert int(row['minQ'])==min(q) and int(row['ties'])==sum(t for w,t in views)
            assert int(row['passed'])==int(min(q)/224>=.75 and same/112>=.5)


def audit_summary(draws,edges):
    summary=rows('s87-summary.csv')
    assert len(summary)==57
    by={}
    raw={}
    for z in summary:
        tag,a=z['method'],z['arm']
        n=2 if tag=='Shift' else 4
        assert int(z['views'])==n and int(z['draws'])==24 and (tag,a) not in by
        group=[draws[d,tag,a] for d in range(24)]
        by[tag,a]={d for d,v in enumerate(group) if v['passed']=='1'}
        hits=len(by[tag,a])
        assert int(z['hits'])==hits
        close(z['mean'],sum(int(v['q'+str(j)]) for j in range(n) for v in group)/(24*n*224))
        close(z['minimum'],sum(int(v['minQ']) for v in group)/(24*224))
        close(z['tieRate'],sum(int(v['ties']) for v in group)/(24*n*112))
        close(z['joint'],sum(int(v['same']) for v in group)/(24*112))
        bound=betaincinv(hits,25-hits,.05) if hits else 0.
        close(z['lower'],bound)
        raw[tag,a]=bool(hits>=20 and bound>.5)
        assert int(z['raw'])==int(raw[tag,a])
    result=load('s87-decisions.json')
    for a in SIGNALS+'WA':
        part=result['arms'][a]
        ctrl=max(len(by['Shift',a]),len(by['Scramble',a]))<20
        overlap=len(by['Pair',a]&by['Cross',a])
        assert part['pairedControls']==ctrl and part['overlap']==overlap
        assert all(part[k]==(ctrl and raw[k,a]) for k in ('Pair','Cross'))
        assert part['robust']==(ctrl and overlap>=20 and raw['Pair',a] and raw['Cross',a])
        if a in SIGNALS:
            one=max(len(by['OneBinary',a]),len(by['OneBurst',a]))<20
            assert part['singleControls']==one and part['Single']==(one and raw['Single',a])
            better=0
            for d in by['Pair',a]:
                gap=min(int(draws[d,'Pair',a]['q'+str(j)])-max(int(draws[d,'Pair',b]['q'+str(j)]) for b in 'WA')
                        for j in range(4))
                better+=int(gap/224>=.05)
            assert (part['incrementalDraws'],part['incremental'])==(better,better>=20 and part['Pair'])
            for k in ('anchor','between','changed'):
                close(part['edgeMedians'][k],statistics.median(float(edges[d,a][k]) for d in range(24)))
    cal=all(result['arms']['U'][k] for k in ('Pair','Cross','Single'))
    shared=len(by['Pair','H']&by['Pair','D'])
    assert cal==result['calibration'] and shared==result['sharedDraws']
    assert result['primary']==(cal and result['arms']['H']['Pair'])
    assert result['shared']==(cal and shared>=20 and all(result['arms'][a]['Pair'] for a in 'HD'))


def main():
    start=time.process_time()
    verify_inputs()
    meta=load('s86-truth.json')
    idx=np.random.Generator(np.random.PCG64([26122986,24,91])).permutation(np.arange(384)).reshape(24,4,2,2)
    assert np.array_equal(idx,meta['index'])
    with np.load(ROOT/'s87-scores.npz',allow_pickle=False) as data:
        scores={n:data[n] for n in data.files}
    assert len(scores)==58
    dr=rows('s87-draws.csv')
    ed=rows('s87-edges.csv')
    draws={(int(v['draw']),v['method'],v['arm']):v for v in dr}
    edges={(int(v['draw']),v['arm']):v for v in ed}
    assert len(dr)==len(draws)==1368 and len(edges)==len(ed)==168
    for d in range(24):
        audit_draw(d,meta['settings'][d],idx,scores,draws,edges)
    audit_summary(draws,edges)
    print('PASS 57 scores, 672 edge matrices, draws and gates CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
