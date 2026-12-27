"""S55 waveform, clock, spectral and exact-time decision checks after the blind lock."""
import sys,time,csv,json,hashlib
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s55_source import render,CASES,VIEWS,MAP,DEN,sha
from s55_detector import phase_triples


def geometry(d,w,info,extra):
    # Verify independently seeded schedule lengths, phases and carrier energy.
    r=np.random.Generator(np.random.PCG64([26122755,d,0]))
    length=int(r.integers(436,480))*16
    before,after=map(int,r.integers(0,2,2))
    left,right=r.integers(140,321,2)*16
    first=int(r.integers(34400,38401))
    assert info[-1]==dict(samples=[],offset=-1,labels=[])
    pos=np.array([v['samples'] for v in info[:7]])
    assert pos.shape==(7,29+before+after)
    assert np.all(pos[:,0]==first) and pos.min()>32000+192 and pos.max()<160000-192
    g=np.diff(pos,axis=1)
    assert (not before or (g[:,0]==left).all()) and (not after or (g[:,-1]==right).all())
    g=g[:,before:before+28]
    assert np.array_equal(np.sort(g[0]),np.sort(g[6]))
    assert np.all(g[:6,0::2]+g[:6,1::2]==length)
    assert all(q['offset']==before for q in info[:6])
    u=g[:6,0::2]/length-.5
    assert np.max(abs(np.sqrt(np.mean(u*u,1))-.14))<=.5/length+1e-12
    assert np.array_equal((u[:2]>=0).astype(int),[info[0]['labels'],info[1]['labels']])
    assert np.all((u[[1,3,4]]>=0)==(u[3]>=0))
    assert np.array_equal(np.sort(u[3]),np.sort(u[4])) and np.any(u[3]!=u[4])
    for sign in (True,False):
        take=(u[3]>=0)==sign
        assert np.array_equal(np.sort(u[3,take]),np.sort(u[4,take]))
    clock=np.random.default_rng([26122755,d,3])
    freq=clock.integers(2,6)
    phase=2*np.pi*clock.random()
    delta=clock.choice([-.37,.37])
    for index,k in ((3,freq),(5,freq+delta)):
        z=np.tanh(4*np.sin(2*np.pi*k*np.arange(14)/14+phase))
        assert abs(u[index]-.14*z/np.sqrt(np.mean(z*z))).max()<=.5/length+1e-12
    assert np.max(abs(np.sum(w[7]**2,axis=1)-np.sum(w[0]**2,axis=1)))<1e-10
    # Recreate background and check clean areas and waveform identity by ordinal.
    p=np.random.default_rng([26122755,d,5])
    amp,sd=p.uniform(.60,.85),p.uniform(.003,.0044)
    from s55_source import TAPS
    for v in (0,1):
        bg=np.convolve(TAPS,np.random.default_rng([26122755,d,6+v]).standard_normal(176000)
                       *sd*(1+.1*v),'same')
        for c in range(7):
            clean=w[c,v]-bg
            snippets=clean[pos[c,:,None]+np.arange(-192,193)]
            assert abs(np.linalg.norm(snippets,axis=1)-amp).max()<1e-12
            assert abs(clean@clean-pos.shape[1]*amp**2)<1e-10
            if c==0:
                ref=snippets
            assert np.max(abs(snippets-ref))<1e-12


def exact_counts(truth):
    from s55_order import order_fields
    props=json.loads((ROOT/'s55-oracle.json').read_text())
    assert len(props)==192 and set(w['row'] for w in props)=={w['row'] for w in truth if w['view']=='A'}
    base={q['row']:q for q in props}
    with (ROOT/'s55-reference.csv').open(newline='') as f:
        records={(int(v['row']),v['rule']):v for v in csv.DictReader(f)}
    assert len(records)==576
    gate=json.loads((ROOT/'s55-gates.json').read_text())
    flags={}
    scores={}
    for q in truth:
        if q['view']!='A':
            continue
        t=np.array(q['samples'],np.int64)*DEN
        a,b=[phase_triples(list(range(len(t))),t,k) for k in range(2)]
        phase=int(b[1]<a[1])
        n,c,x=(a,b)[phase]
        alt=(a,b)[1-phase][1]
        period=int(c<=.08 and alt<99 and alt-c>=.04)
        called=0
        correct=0
        located=14 if period and phase==q['offset'] else 0
        if period:
            z=sorted(x)
            diffs=[z[i]-z[i-1] for i in range(1,len(z))]
            i=diffs.index(max(diffs))+1
            called=int(4<=i<=n-4 and max(diffs)>=max(.12,.45*(z[-1]-z[0])))
            if called and located and q['case'] in CASES[:2]:
                correct=sum(int(v>=z[i])==b for v,b in zip(x,q['labels']))
        original=base[q['row']]
        assert [original[k] for k in ('phase','n','period','call')]==[phase,n,period,called]
        stat=order_fields(np.asarray(x),period,called)
        scores[q['draw'],q['case']]=period,stat['score']
        for rule,call in [('Gap',called),('Signs',stat['signcall']),('Order',stat['guardcall'])]:
            row=records.pop((q['row'],rule))
            recovered=int(2*correct*call/(n+14)>=.85)
            assert [int(row[k]) for k in ('n','call','period','located','correct','recovered')]==[
                n,call,period,located,correct*call,recovered]
            flags[q['draw'],q['case'],rule]=recovered if q['case'] in CASES[:2] else 1-call
    assert not records
    for arm in ('H','A','Exact'):
        fn='s55-draws.csv' if arm!='Exact' else 's55-exact.csv'
        with (ROOT/fn).open(newline='') as f:
            x=[w for w in csv.DictReader(f) if w['arm']==arm]
        assert len(x)==72
        hits={}
        for rule,counts in gate['totals'][arm].items():
            group=[w for w in x if w['rule']==rule]
            assert len(group)==24
            hits[rule]={w['draw'] for w in group if w['strict']=='1'}
            for key,val in counts.items():
                assert sum(int(w[key]) for w in group)==val
            if arm=='Exact':
                for w in group:
                    d=int(w['draw'])
                    for k in CASES:
                        if k!='Permuted':
                            assert int(w[k.lower()])==flags[d,k,rule]
                    assert int(w['strict'])==all(flags[d,k,rule] for k in CASES if k!='Permuted')
                    p,z=scores[d,'Oscillator']
                    p2,z2=scores[d,'Permuted']
                    assert int(w['paired'])==int(p and p2 and z-z2>=.10)
        valid=sum(flags[d,'Binary','Gap']*flags[d,'PhaseBits','Gap'] for d in range(24))
        assert valid==gate['ceiling'] and gate['valid']==(valid>=20)
        assert gate['decisions'][arm]==dict(strict=valid>=20 and len(hits['Order'])>=20,
           order=valid>=20 and gate['totals'][arm]['Order']['paired']>=20,
           gained=len(hits['Order']-hits['Gap']),lost=len(hits['Gap']-hits['Order']))


def main():
    if sys.argv[1:]==['--toy']:
        geometry(24,*render(24))
        print('PASS synthetic schedule, carrier and energy')
        return
    start=time.process_time()
    stamp=json.loads((ROOT/'s55-seal.json').read_text())
    assert sha(ROOT/'s44-acoustic.npz')==MAP
    assert stamp['bank']==sha(ROOT/'s55-bank.npz')
    assert stamp['truth']==sha(ROOT/'s55-truth.json')
    assert all(len({q[k] for q in stamp['inputs']})==768 for k in ('input','codec'))
    with np.load(ROOT/'s44-acoustic.npz',allow_pickle=False) as f:
        axis=f['A'][:,0]
    with np.load(ROOT/'s55-bank.npz',allow_pickle=False) as f:
        ticks,tracks=f['ticks'],f['tracks']
    truth=json.loads((ROOT/'s55-truth.json').read_text())
    exact_counts(truth)
    by={(v['draw'],v['case'],v['view']):v for v in truth}
    assert len(by)==768
    order=np.random.default_rng([26122755,24,55]).permutation(768)
    err=0.
    fall=[]
    for d in range(24):
        w,info,extra=render(d)
        geometry(d,w,info,extra)
        fall.extend([d,k] for k in extra)
        for c,v in np.ndindex(8,4):
            q=by[d,CASES[c],VIEWS[v]]
            i=q['row']
            assert i==order[32*d+4*c+v] and all(q[k]==value for k,value in info[c].items())
            origin=(16000,9000)[v//2]
            x=w[c,v%2,origin:origin+160000]
            assert hashlib.sha256(x.tobytes()).hexdigest()==stamp['inputs'][i]['input']
            raw=np.arange(768,575*1536,1536,dtype=np.int64)*16000+origin*DEN
            selected=raw[(raw>=32000*DEN)&(raw<160000*DEN)]
            assert len(selected)==460-v//2 and np.array_equal(ticks[i],selected[-459:])
            centers=np.array([round(int(t)/DEN)-origin for t in ticks[i]])
            spec=abs(np.fft.fft(x[centers[:,None]+np.arange(-256,256)],axis=1)[:,:257])**2
            err=max(err,float(abs(spec@axis-tracks[i,1]).max()))
    assert fall==stamp['fallback'] and err<1e-9
    print('PASS 768 native hashes, clocks, signals, exact decisions. Spectral max',err,
          'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
