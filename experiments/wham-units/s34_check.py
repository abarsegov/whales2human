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
from s34_exact_check import tables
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
        return np.random.default_rng([26122734,i,j])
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
    inside=[j for j,v in enumerate(pos) if 32000<=v<160000]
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
        return json.loads((ROOT/('s34-'+name+'.json')).read_text())
    ledger=meta('ledger')
    proposed=meta('proposed')
    stamp=meta('seal')
    lock=meta('lock')
    ref=meta('ref')
    assert ledger['proposal_lock']==sha('s34-proposed.json')
    assert len(ledger['outputs'])==7 and all(sha(k)==v for k,v in ledger['outputs'].items())
    assert proposed['proposals']==sha('s34-proposals.csv') and proposed['lock']==sha('s34-lock.json')
    assert lock['predictions']==sha('s34-tracks.npz') and lock['seal']==sha('s34-seal.json')
    assert stamp['ref']==sha('s34-ref.json')
    with np.load(ROOT/'s34-tracks.npz',allow_pickle=False) as f:
        assert np.array_equal(f['ref'],ref['ref']) and np.array_equal(f['bias'],ref['bias'])
    for kind,digest in [('source',ref['source']),('collect',ref['code']),('select',lock['script']),
                        ('propose',proposed['code']),('score',ledger['code'])]:
        assert sha256((ROOT/f's34_{kind}.py').read_text('utf8').encode()).hexdigest()==digest
    proposals=read('s34-proposals.csv',('draw','case','arm','view','window','rule'))
    assert len(proposals)==20736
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
                for w in WINDOWS:
                    def pick(v):
                        return proposals[str(v['draw']),v['case'],a,v['view'],w,rule]
                    for k in ('k','a','q','n','e','call','counts','paths','b'):
                        assert pick(x)[k]==pick(r)[k]
    assert len(items)-len(seen)==ledger['aliases']
    boundaries=read('s34-boundaries.csv',('draw','case'))
    assert len(boundaries)==96
    for i in range(24):
        pos,full,pairs,q,marks=source(i)
        for w,(lo,hi) in WINDOWS.items():
            use=[j for j,p in enumerate(pos) if lo<=p<hi]
            for c,z in marks.items():
                row=truth[str(i),c,w]
                k=2 if c=='Pair' else 3 if c in STRUCT else 0
                assert int(row['k'])==k and int(row['q'])==(1 if k==2 else q if k==3 else 0)
                assert list(map(int,row['samples'].split()))==[pos[j] for j in use]
                assert list(map(int,row['signs'].split()))==[1 if z[j]>=0 else -1 for j in use]
                groups=pairs if k==2 else full
                expected=[j-use[0] for j in groups if j in use and j+k-1 in use] if k else []
                assert list(map(int,row['starts'].split()))==expected
                if k:
                    r=boundaries[str(i),c]
                    assert int(r[w.lower()])==len(expected)
                    if w=='Full':
                        crossing=sum(pos[j]<96000<=pos[j+k-1] for j in groups)
                        assert int(r['cross'])==crossing
                        assert int(r['full'])==int(r['late'])+int(r['early'])+crossing


WINDOWS={'Early':(32000,96000),'Late':(96000,160000),'Full':(32000,160000)}


def inspect_frames():
    with np.load(ROOT/'s34-tracks.npz',allow_pickle=False) as z:
        raw,pred,keep=z['raw'],z['pred'],z['keep']
        ticks,ref,bias=z['ticks'],z['ref'],z['bias']
        draws,cases,views=z['draw'],z['case'],z['view']
        seam=z['seam']
    assert raw.shape==pred.shape==(864,4,460,2)
    assert keep.shape==(864,4,460) and ticks.shape==(4,460)
    assert seam.shape==(864,4,2)
    assert ref.shape==(3,2) and bias.shape==(2,)
    assert draws.shape==cases.shape==views.shape==(864,)
    assert all(np.isfinite(x).all() for x in (raw,pred,ticks,ref,bias))
    assert np.isin(keep,(0,1)).all()
    for v,name in enumerate(VIEWS):
        start=9000 if name in ('E','F') else 16000
        grid=[start*DEN+(2*f+1)*768*16000 for f in range(575)]
        times=[t for t in grid if 32000*DEN<=t<160000*DEN]
        assert len(times)==460-int(v>=2) and np.array_equal(ticks[v,:len(times)],times)
        assert np.all(ticks[v,len(times):]==-1)
    tracks={}
    entries={}
    for i in range(864):
        c=str(cases[i])
        v=str(views[i])
        key=(int(draws[i]),c,v)
        assert key not in tracks and 0<=key[0]<24 and c in CASES and v in VIEWS
        tracks[key]=i
        t=ticks[VIEWS.index(v)]
        size=int((t>=0).sum())
        t=t[:size]
        parts=(t<96000*DEN,t>=96000*DEN)
        expected=np.zeros((4,460,2))
        expected[3]=raw[i,3]
        assert np.all(raw[i,:,size:]==0) and not keep[i,:,size:].any()
        for a in range(3):
            x=raw[i,a,:size]
            for part in parts:
                tot=raw[i,0 if a==1 else a,:size,0][part]
                expected[a,:size,0][part]=tot-np.mean(tot)+bias[0]
            expected[a,:size,1]=x[:,1]-ref[a,1]+bias[1]
        assert np.allclose(pred[i],expected,rtol=0,atol=TOL)
        for a,arm in enumerate(ARMS):
            power=expected[a,:size,0]
            m=peaks(t,power)
            assert np.array_equal(keep[i,a,:size],m)
            for j,p in enumerate(parts):
                changed=int(np.sum(m[p]!=peaks(t[p],power[p])))
                assert seam[i,a,j]==changed
                entries.setdefault((arm,('Early','Late')[j],c),[]).append(changed)
    checked=read('s34-seam.csv',('arm','window','case'))
    assert len(entries)==len(checked)==72
    for key,d in entries.items():
        assert len(d)==96 and int(checked[key]['changed'])==sum(v>0 for v in d)
        assert int(checked[key]['peaks'])==sum(d)
    return raw,pred,keep,ticks,tracks


def evaluate(ts,target,selected_k,selected_a):
    source_times,starts,width=target
    if not width:
        return 0,0.,0.
    step=2*768*16000
    best=0.
    chosen=0
    score=0.
    # A valid matching maps a start event to the start of one true group.
    groups=[[source_times[p+x] for x in range(width)] for p in starts]
    for offset in range(width):
        proposed=[ts[b:b+width] for b in range(offset,len(ts)-width+1,width)]
        if len(proposed)<6:
            continue
        matched=set()
        for block in proposed:
            for j,g in enumerate(groups):
                if abs(block[0]-g[0])<=step and all(abs(x-y)<=step for x,y in zip(block,g)):
                    assert j not in matched
                    matched.add(j)
                    break
        f1=2*len(matched)/(len(groups)+len(proposed))
        if selected_k==width and selected_a==offset:
            chosen,score=len(matched),f1
        best=max(best,f1)
    return chosen,score,best


def main():
    before=time.process_time()
    raw,pred,keep,ticks,tracks=inspect_frames()
    truth=read('s34-truth.csv',('draw','case','window'))
    results=read('s34-results.csv',('draw','case','arm','view','window','rule'))
    summary=read('s34-summary.csv',('arm','rule','window','case'))
    gates=read('s34-gates.csv',('arm','rule'))
    changes=read('s34-changes.csv',('arm','rule','case'))
    assert len(truth)==648 and len(results)==22032 and len(summary)==270 and len(gates)==10 and len(changes)==80
    archive(truth,results,raw,pred,keep,tracks)
    tasks=[]
    for draw in range(24):
        for c in CASES:
            for w,(lo,hi) in WINDOWS.items():
                tr=truth[str(draw),c,w]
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
                            clock=ticks[VIEWS.index(v)]
                            js=np.flatnonzero(keep[ix,a] & (clock>=lo*DEN) & (clock<hi*DEN))
                            ts=[int(clock[j]) for j in js]
                            ss=[1 if pred[ix,a,j,1]>=0 else -1 for j in js]
                        tasks.append(((draw,c,arm,v,w),ts,ss,(samples,starts,width),orient))
    computed={}
    longest=max(len(t[2]) for t in tasks)
    counter=tables(longest)
    for (draw,c,arm,v,w),ts,ss,target,orient in sorted(tasks,key=lambda t:len(t[2])):
        for method,k,a,q,n,e,b,call,paths,nums in select(ss,counter):
            r=results[str(draw),c,arm,v,w,method]
            matches,f1,best=evaluate(ts,target,k,a)
            loc=int(f1>=.90 and q==orient)
            for name,val in dict(k=k,a=a,q=q,n=n,e=e,call=call,paths=paths,matches=matches,
                                 timing=int(best>=.9),located=loc,detected=loc*call).items():
                assert int(r[name])==val,(draw,c,arm,v,w,method,name,val,r[name])
            close(r['b'],b)
            close(r['f1'],f1)
            close(r['best'],best)
            assert r['counts']==nums
            computed[draw,c,arm,v,w,method]=(call,int(best>=.9),loc,loc*call)
    for arm in (*ARMS,'Oracle'):
        vs=('O',) if arm=='Oracle' else VIEWS
        for method in METHODS:
            decisions={}
            for w in WINDOWS:
                for c in CASES:
                    per=[[computed[i,c,arm,v,w,method] for v in vs] for i in range(24)]
                    called={i for i,g in enumerate(per) if any(x[0] for x in g)}
                    hits={i for i,g in enumerate(per) if all(x[3] for x in g)}
                    vals={'any_call':len(called),'detected':len(hits)}
                    for j,(f,p) in enumerate(zip(('all_call','timing','located','detected'),
                                                  ('view_calls','view_timing','view_located','view_hits'))):
                        vals[f]=sum(all(x[j] for x in g) for g in per)
                        vals[p]=sum(x[j] for g in per for x in g)
                    for name,value in vals.items():
                        assert int(summary[arm,method,w,c][name])==value,(arm,method,w,c,name)
                    decisions[w,c]=hits if c in CASES[:3] else called
            group=int(all(len(decisions['Full',c])>=20 for c in CASES[:3]) and
                      all(len(decisions['Full',c])<=3 for c in CASES[4:]))
            assert int(gates[arm,method]['grouping'])==group
            for c in (*CASES[:3],*CASES[4:]):
                x=decisions['Late',c]
                y=decisions['Full',c]
                row=changes[arm,method,c]
                assert row['metric']==('detected' if c in CASES[:3] else 'any_call')
                for key,val in dict(late=len(x),full=len(y),added=len(y-x),removed=len(x-y),net=len(y)-len(x)).items():
                    assert int(row[key])==val
            if method=='Conditional':
                n=len(decisions['Full','Pair'])
                narrow=n>=20 and n-len(decisions['Late','Pair'])>=5 and all(
                    len(decisions['Full',c])<=3 for c in ('Reorder','Drift'))
                assert int(gates[arm,method]['pair_effect'])==int(narrow)
            else:
                assert gates[arm,method]['pair_effect']==''
    print('PASS 20736 blind and 1296 oracle choices. All masks, tails, timing ceilings, nested decisions and gates.',
          'Max length',longest,'CPU',round(time.process_time()-before,3))


if __name__=='__main__':
    main()
