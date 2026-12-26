from pathlib import Path
import csv
import math
import numpy as np

if not __debug__:
    raise RuntimeError('Run without optimization')
ROOT = Path(__file__).resolve().parent
CASES = ('Binary', 'Exact', 'Pair', 'Broad', 'Coin', 'IID', 'Drift', 'Noise', 'Reorder')
STRUCT = CASES[:4]
METHODS=('Fair','Conditional')
import sys,time
from fractions import Fraction
sys.path.insert(0,str(ROOT))
from s33_exact_check import tables
ARMS = ('H-G', 'HR-G', 'D-G', 'P')
VIEWS = ('A', 'B', 'E', 'F')
DEN = 88200
TOL = 1e-10

def read(name, keys):
    with (ROOT / name).open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    out = {}
    for row in rows:
        key = tuple(row[x] for x in keys)
        assert key not in out, (name, key)
        out[key] = row
    return out

def close(a, b):
    assert math.isfinite(float(a)) and abs(float(a) - float(b)) <= TOL, (a, b)


def ways(total,r):
    return math.comb(total-1,r-1) if r else int(total==0)


def select(signs,counter):
    L=len(signs)
    M=sum(x!=signs[0] for x in signs)
    T=sum(f!=g for f,g in zip(signs,signs[1:]))
    paths=ways(L-M,1+T//2)*ways(M,(T+1)//2) if L else 1
    choices=[[],[]]
    nums=[]
    for k in (2,3,4):
        for a in range(k):
            blocks=[math.prod(signs[j:j+k]) for j in range(a,L-k+1,k)]
            n=len(blocks)
            if n<6:
                nums.append('-')
                continue
            q=1 if sum(blocks)>=0 else -1
            e=blocks.count(-q)
            num,den=counter(L,M,T,k,a,e)
            assert 1<=num<=den==paths
            nums.append(str(num))
            fair=sum(math.comb(n,j) for j in range(n+1) if min(j,n-j)<=e)
            for bucket,p in zip(choices,(Fraction(fair,2**n),Fraction(num,den))):
                bucket.append((p,k,a,q,n,e))
    for method,bucket in zip(METHODS,choices):
        p,k,a,q,n,e=min(bucket,default=(Fraction(1),0,0,0,0,0))
        yield method,k,a,q,n,e,float(p),int(p<=Fraction(1,180)),paths,' '.join(nums)


def peaks(t, power):
    # Explicit sorted traversal preserves earliest-index tie-breaking.
    order = sorted(range(len(t)), key=lambda i: (-float(power[i]), i))
    chosen = []
    for i in order:
        if power[i] < 2:
            break
        if all(abs(int(t[i])-int(t[j])) > 800*DEN for j in chosen):
            chosen.append(i)
    mask = np.zeros(len(t), dtype=np.uint8)
    mask[chosen] = 1
    return mask

def source(i):
    def rng(j):
        return np.random.default_rng([26122733,i,j])
    g=rng(0)
    pos=[int(g.integers(640,1920))]
    for d in g.integers(1280,2561,200):
        if pos[-1]+d>=175360:
            break
        pos.append(pos[-1]+int(d))
    assert len(pos)<=137
    m=rng(4)
    fair=np.where(m.integers(2,size=len(pos))==0,-1,1)
    mag=m.random(len(pos))*.9
    f=rng(5)
    start=int(f.integers(3))
    q=(-1,1)[f.integers(2)]
    rule=fair.copy()
    variants={'Broad':fair.copy()}
    u=rng(6)
    full=list(range(start,len(pos)-2,3))
    assert len(full)<=45
    for j in full:
        rule[j+2]=int(q*fair[j]*fair[j+1])
        noise=u.random()
        for case,tau in [('Broad',.30)]:
            prob=(1-math.prod(math.tanh(x/tau) for x in mag[j:j+3]))*.5
            variants[case][j+2]=rule[j+2]*(-1 if noise<prob else 1)
    z=rng(7).normal(size=len(pos))
    for j in range(1,len(pos)):
        z[j]=.85*z[j-1]+math.sqrt(1-.85**2)*z[j]
    C=.9/math.sqrt(3)
    pairs=list(range(int(rng(9).integers(2)),len(pos)-1,2))
    y=fair.copy()
    for j in pairs:
        y[j+1]=y[j]
    inside=[j for j,v in enumerate(pos) if 96000<=v<160000]
    x=list(y[inside])
    pattern=[x[0]]+[b for a,b in zip(x,x[1:]) if b!=a]
    g=rng(10)
    z2=y.copy()
    chunks={}
    for sign in (1,-1):
        n=x.count(sign)
        r=pattern.count(sign)
        if not r:
            continue
        cuts=[0,*sorted(g.choice(n-1,size=r-1,replace=False)+1),n]
        chunks[sign]=[v-u for u,v in zip(cuts,cuts[1:])]
    z2[inside]=[sign for sign in pattern for _ in range(chunks[sign].pop(0))]
    from collections import Counter
    assert Counter(zip(y,y[1:]))==Counter(zip(z2,z2[1:]))
    marks={'Binary':rule*C,'Exact':rule*mag,'Pair':y*C,'Reorder':z2*C,
           'Broad':variants['Broad']*mag,'Coin':fair*C,'IID':fair*mag,
           'Drift':np.array([.9*math.erf(x/math.sqrt(2)) for x in z])}
    return pos,full,pairs,q,marks


def archive(truth,results,raw,pred,keep,tracks):
    from hashlib import sha256
    import json
    def sha(name):
        return sha256((ROOT/name).read_bytes()).hexdigest()
    def meta(name):
        return json.loads((ROOT/('s33-'+name+'.json')).read_text())
    ledger=meta('ledger')
    proposed=meta('proposed')
    stamp=meta('seal')
    lock=meta('lock')
    ref=meta('ref')
    assert ledger['proposal_lock']==sha('s33-proposed.json')
    assert len(ledger['outputs'])==6 and all(sha(k)==v for k,v in ledger['outputs'].items())
    assert proposed['proposals']==sha('s33-proposals.csv') and proposed['lock']==sha('s33-lock.json')
    assert lock['predictions']==sha('s33-tracks.npz') and lock['seal']==sha('s33-seal.json')
    assert stamp['ref']==sha('s33-ref.json')
    with np.load(ROOT/'s33-tracks.npz',allow_pickle=False) as f:
        assert np.array_equal(f['ref'],ref['ref']) and np.array_equal(f['bias'],ref['bias'])
    for kind,digest in [('source',ref['source']),('collect',ref['code']),('select',lock['script']),
                        ('propose',proposed['code']),('score',ledger['code'])]:
        assert sha256((ROOT/f's33_{kind}.py').read_text('utf8').encode()).hexdigest()==digest
    proposals=read('s33-proposals.csv',('draw','case','arm','view','rule'))
    assert len(proposals)==6912
    assert set(proposals)==set(k for k in results if k[2]!='Oracle')
    for k,row in proposals.items():
        assert all(results[k][name]==value for name,value in row.items())
    seen={}
    items=stamp['entries']
    assert len(items)==864
    for ix,r in enumerate(items):
        assert tracks[r['draw'],r['case'],r['view']]==ix
        o=seen.setdefault(r['input'],ix)
        assert r['origin']==o
        if ix==o:
            continue
        x=items[o]
        assert (r['view'],r['draw'])==(x['view'],x['draw'])
        for data in (raw,pred,keep):
            assert np.array_equal(data[ix],data[o])
        for a in ARMS:
            for rule in METHODS:
                def pick(w):
                    return proposals[str(w['draw']),w['case'],a,w['view'],rule]
                for field in ('k','a','q','n','e','b','call','paths','counts'):
                    assert pick(r)[field]==pick(x)[field]
    assert len(items)-len(seen)==ledger['aliases']
    paired=read('s33-pairs.csv',('draw',))
    assert len(paired)==24
    for i in range(24):
        pos,full,pairs,q,marks=source(i)
        idx=[j for j,p in enumerate(pos) if 96000<=p<160000]
        for c,z in marks.items():
            row=truth[str(i),c]
            k=2 if c=='Pair' else 3 if c in STRUCT else 0
            assert int(row['k'])==k and int(row['q'])==(1 if k==2 else q if k==3 else 0)
            assert list(map(int,row['samples'].split()))==[pos[j] for j in idx]
            assert list(map(int,row['signs'].split()))==[1 if z[j]>=0 else -1 for j in idx]
            groups=pairs if k==2 else full
            expected=[j-idx[0] for j in groups if j in idx and j+k-1 in idx] if k else []
            assert list(map(int,row['starts'].split()))==expected
        row=paired[str(i),]
        changed=sum(marks['Pair'][j]!=marks['Reorder'][j] for j in idx)
        assert int(row['length'])==len(idx) and int(row['changes'])==changed
        assert int(row['identical'])==int(changed==0)
        for c in ('Pair','Reorder'):
            assert row['paths']==results[str(i),c,'Oracle','O','Conditional']['paths']
        for v in VIEWS:
            x,y=[items[tracks[i,c,v]] for c in ('Pair','Reorder')]
            assert (x['input']==y['input'])==(changed==0)


def main():
    before=time.process_time()
    counter=tables(80)
    with np.load(ROOT/'s33-tracks.npz', allow_pickle=False) as z:
        raw, pred, keep = z['raw'], z['pred'], z['keep']
        ticks, ref, bias = z['ticks'], z['ref'], z['bias']
        draws, cases, views = z['draw'], z['case'], z['view']
    assert raw.shape == pred.shape == (864,4,230,2)
    assert keep.shape == (864,4,230) and ticks.shape == (4,230)
    assert ref.shape == (3,2) and bias.shape == (2,)
    assert draws.shape == cases.shape == views.shape == (864,)
    assert all(np.isfinite(x).all() for x in (raw,pred,ticks,ref,bias))
    assert np.isin(keep, (0,1)).all()
    for v, name in enumerate(VIEWS):
        origin = (16000 - (7000 if name in ('E','F') else 0))*DEN
        times = origin + (2*np.arange(575, dtype=np.int64)+1)*768*16000
        times = times[(times >= 96000*DEN) & (times < 160000*DEN)]
        assert np.array_equal(ticks[v], times), name
    tracks = {}
    for i in range(864):
        key = (int(draws[i]), str(cases[i]), str(views[i]))
        assert key not in tracks and 0 <= key[0] < 24 and key[1] in CASES and key[2] in VIEWS
        tracks[key] = i
        expected = np.empty((4,230,2))
        for a in (0,2):
            expected[a,:,0] = raw[i,a,:,0] - np.mean(raw[i,a,:,0]) + bias[0]
            expected[a,:,1] = raw[i,a,:,1] - ref[a,1] + bias[1]
        expected[1,:,0] = expected[0,:,0]
        expected[1,:,1] = raw[i,1,:,1] - ref[1,1] + bias[1]
        expected[3] = raw[i,3]
        assert np.allclose(pred[i], expected, rtol=0, atol=TOL), key
        t = ticks[VIEWS.index(key[2])]
        for a in range(4):
            assert np.array_equal(keep[i,a], peaks(t, expected[0 if a == 1 else a,:,0])), (key,a)
    assert len(tracks) == 24*len(CASES)*len(VIEWS)
    truth = read('s33-truth.csv', ('draw','case'))
    results=read('s33-results.csv',('draw','case','arm','view','rule'))
    summary=read('s33-summary.csv',('arm','rule','case'))
    gates=read('s33-gates.csv',('arm','rule'))
    changes=read('s33-changes.csv',('arm','case'))
    assert len(truth)==216 and len(results)==7344 and len(summary)==90 and len(gates)==10 and len(changes)==40
    computed={}
    for draw in range(24):
        for c in CASES:
            tr=truth[str(draw),c]
            width=int(tr['k'])
            orient=int(tr['q'])
            samples=[int(x)*DEN for x in tr['samples'].split()]
            signs=[int(x) for x in tr['signs'].split()]
            starts=[int(x) for x in tr['starts'].split()]
            assert len(samples)==len(signs)
            if c=='Noise':
                assert not samples and not starts and width==orient==0
            for arm in (*ARMS,'Oracle'):
                for v in (('O',) if arm=='Oracle' else VIEWS):
                    if arm=='Oracle':
                        ts,ss=samples,signs
                    else:
                        a=ARMS.index(arm)
                        ix=tracks[draw,c,v]
                        js=np.flatnonzero(keep[ix,a])
                        ts=[int(ticks[VIEWS.index(v),j]) for j in js]
                        ss=[1 if pred[ix,a,j,1]>=0 else -1 for j in js]
                    for method,k,a,q,n,e,b,call,paths,nums in select(ss,counter):
                        r=results[str(draw),c,arm,v,method]
                        matches=0
                        if k and k==width:
                            for j in range(a,len(ts)-k+1,k):
                                hits=[s for s in starts if all(abs(ts[j+h]-samples[s+h])<=2*768*16000 for h in range(k))]
                                assert len(hits)<=1
                                matches+=bool(hits)
                        assert matches<=len(starts)
                        f1=2*matches/(n+len(starts)) if n+len(starts) else 0.
                        loc=int(f1>=.90 and q==orient)
                        for name,val in dict(k=k,a=a,q=q,n=n,e=e,call=call,paths=paths,matches=matches,
                                             located=loc,detected=loc*call).items():
                            assert int(r[name])==val,(draw,c,v,method,arm,name,r[name],val)
                        close(r['b'],b)
                        close(r['f1'],f1)
                        assert r['counts']==nums
                        computed[draw,c,arm,v,method]=(call,loc,loc*call,k)
    for arm in (*ARMS,'Oracle'):
        vs=('O',) if arm=='Oracle' else VIEWS
        decisions={}
        for method in METHODS:
            for c in CASES:
                per=[[computed[i,c,arm,v,method] for v in vs] for i in range(24)]
                called={i for i,group in enumerate(per) if any(x[0] for x in group)}
                hits={i for i,group in enumerate(per) if all(x[2] for x in group)}
                vals={'any_call':len(called),'detected':len(hits),
                      'all_call':sum(all(x[0] for x in g) for g in per),
                      'located':sum(all(x[1] for x in g) for g in per)}
                for j,field in enumerate(('view_calls','view_located','view_hits')):
                    vals[field]=sum(x[j] for g in per for x in g)
                for k in (0,2,3,4):
                    vals['k'+str(k)]=sum(x[3]==k for g in per for x in g)
                for name,value in vals.items():
                    assert int(summary[arm,method,c][name])==value
                decisions[method,c]=hits if c in CASES[:3] else called
            group=int(all(len(decisions[method,c])>=20 for c in CASES[:3]) and
                      all(len(decisions[method,c])<=3 for c in CASES[4:]))
            assert int(gates[arm,method]['grouping'])==group
        for c in (*CASES[:3],*CASES[4:]):
            x=decisions['Fair',c]
            y=decisions['Conditional',c]
            row=changes[arm,c]
            assert row['metric']==('detected' if c in CASES[:3] else 'any_call')
            for key,val in dict(fair=len(x),conditional=len(y),added=len(y-x),removed=len(x-y),net=len(y)-len(x)).items():
                assert int(row[key])==val
        d=len(decisions['Conditional','Drift'])
        check=(len(decisions['Conditional','Pair'])>=20 and d<=3 and
               len(decisions['Conditional','Reorder'])<=3 and len(decisions['Fair','Drift'])-d>=5)
        assert int(gates[arm,'Conditional']['control_check'])==int(check)
        assert gates[arm,'Fair']['control_check']==''
    archive(truth,results,raw,pred,keep,tracks)
    print('PASS masks, exact tails, 6912 blind and 432 oracle results, transitions, controls, paired changes and gates. CPU',
          round(time.process_time()-before,3))


if __name__=='__main__':
    main()
