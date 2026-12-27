"""S54 waveform, clock, spectral and exact-time decision checks after the blind lock."""
import sys,time,csv,json,hashlib
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s54_source import render,CASES,VIEWS,MAP,DEN,sha
from s54_detector import phase_triples


def geometry(d,w,info):
    # Verify independently seeded schedule lengths, phases and carrier energy.
    r=np.random.Generator(np.random.PCG64([26122754,d,0]))
    period=int(r.integers(450,466))
    steps=r.integers(-14,15,14)
    before,after=map(int,r.integers(0,2,2))
    left,right=r.integers(140,321,2)*16
    first=int(r.integers(34400,38401))
    assert info[-1]==dict(samples=[],offset=-1,labels=[])
    pos=np.array([v['samples'] for v in info[:5]])
    assert pos.shape==(5,29+before+after)
    assert np.all(pos[:,0]==first) and pos.min()>32000+192 and pos.max()<160000-192
    g=np.diff(pos,axis=1)
    assert (not before or (g[:,0]==left).all()) and (not after or (g[:,-1]==right).all())
    g=g[:,before:before+28]
    assert np.array_equal(np.sort(g[0]),np.sort(g[4]))
    sums=g[:4,0::2]+g[:4,1::2]
    assert (sums==((period+steps)*16)[None]).all()
    u=g[:4,0::2]/sums-.5
    assert np.max(abs(np.sqrt(np.mean(u*u,1))-.14))<=.5/sums.min()+1e-12
    assert np.array_equal((u[0]>0).astype(int),info[0]['labels']) and sum(info[0]['labels'])==7
    assert all(q['offset']==before for q in info[:4])
    phase=np.random.default_rng([26122754,d,3]).random()
    osc=np.sin(6*np.pi*np.arange(14)/14+2*np.pi*phase)
    for k,x in [(2,osc),(3,np.tanh(4*osc))]:
        assert abs(u[k]-.14*x/np.sqrt(np.mean(x*x))).max()<=.5/sums.min()+1e-12
    assert np.max(abs(np.sum(w[5]**2,axis=1)-np.sum(w[0]**2,axis=1)))<1e-10
    # Recreate background and check clean areas and waveform identity by ordinal.
    p=np.random.default_rng([26122754,d,5])
    amp,sd=p.uniform(.60,.85),p.uniform(.003,.0044)
    from s54_source import TAPS
    for v in (0,1):
        bg=np.convolve(TAPS,np.random.default_rng([26122754,d,6+v]).standard_normal(176000)
                       *sd*(1+.1*v),'same')
        for c in range(5):
            clean=w[c,v]-bg
            snippets=clean[pos[c,:,None]+np.arange(-192,193)]
            assert abs(np.linalg.norm(snippets,axis=1)-amp).max()<1e-12
            assert abs(clean@clean-pos.shape[1]*amp**2)<1e-10
            if c==0:
                ref=snippets
            assert np.max(abs(snippets-ref))<1e-12


def exact_counts(truth):
    with (ROOT/'s54-oracle.csv').open(newline='') as f:
        records={int(v['row']):v for v in csv.DictReader(f)}
    assert len(records)==144
    gate=json.loads((ROOT/'s54-gates.json').read_text())
    flags={}
    for q in truth:
        if q['view']!='A':
            continue
        row=records.pop(q['row'])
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
            if called and located and q['case']=='Binary':
                correct=sum(int(a>=z[i])==b for a,b in zip(x,q['labels']))
        recovered=int(2*correct/(n+14)>=.85)
        assert [int(row[k]) for k in ('n','call','period','located','correct','recovered')]==[
            n,called,period,located,correct,recovered]
        flags[q['draw'],q['case']]=recovered if q['case']=='Binary' else 1-called
    assert not records
    for arm in ('H','A','Exact'):
        fn='s54-draws.csv' if arm!='Exact' else 's54-exact.csv'
        with (ROOT/fn).open(newline='') as f:
            x=[w for w in csv.DictReader(f) if w['arm']==arm]
        assert len(x)==24
        for key,val in gate['totals'][arm].items():
            assert sum(int(w[key]) for w in x)==val
        if arm=='Exact':
            for w in x:
                a=[flags[int(w['draw']),k] for k in CASES]
                assert int(w['strict'])==all(a) and int(w['easy'])==all(a[:3]+a[4:])
    ok=gate['totals']['Exact']['positive']>=20
    assert ok==gate['valid']
    for arm,t in gate['totals'].items():
        assert gate['strict'][arm]==(ok and t['strict']>=20)
        assert gate['restricted'][arm]==(ok and t['easy']>=20)


def main():
    if sys.argv[1:]==['--toy']:
        geometry(24,*render(24))
        print('PASS synthetic schedule, carrier and energy')
        return
    start=time.process_time()
    stamp=json.loads((ROOT/'s54-seal.json').read_text())
    assert sha(ROOT/'s44-acoustic.npz')==MAP
    assert stamp['bank']==sha(ROOT/'s54-bank.npz')
    assert stamp['truth']==sha(ROOT/'s54-truth.json')
    assert all(len({q[k] for q in stamp['inputs']})==576 for k in ('input','codec'))
    with np.load(ROOT/'s44-acoustic.npz',allow_pickle=False) as f:
        axis=f['A'][:,0]
    with np.load(ROOT/'s54-bank.npz',allow_pickle=False) as f:
        ticks,tracks=f['ticks'],f['tracks']
    truth=json.loads((ROOT/'s54-truth.json').read_text())
    exact_counts(truth)
    by={(v['draw'],v['case'],v['view']):v for v in truth}
    assert len(by)==576
    order=np.random.default_rng([26122754,24,54]).permutation(576)
    err=0.
    for d in range(24):
        w,info=render(d)
        geometry(d,w,info)
        for c,v in np.ndindex(6,4):
            q=by[d,CASES[c],VIEWS[v]]
            i=q['row']
            assert i==order[24*d+4*c+v] and all(q[k]==value for k,value in info[c].items())
            origin=(16000,9000)[v//2]
            x=w[c,v%2,origin:origin+160000]
            assert hashlib.sha256(x.tobytes()).hexdigest()==stamp['inputs'][i]['input']
            raw=np.arange(768,575*1536,1536,dtype=np.int64)*16000+origin*DEN
            selected=raw[(raw>=32000*DEN)&(raw<160000*DEN)]
            assert len(selected)==460-v//2 and np.array_equal(ticks[i],selected[-459:])
            centers=np.array([round(int(t)/DEN)-origin for t in ticks[i]])
            spec=abs(np.fft.fft(x[centers[:,None]+np.arange(-256,256)],axis=1)[:,:257])**2
            err=max(err,float(abs(spec@axis-tracks[i,1]).max()))
    assert err<1e-9
    print('PASS 576 native hashes, clocks, signals, exact decisions. Spectral max',err,
          'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
