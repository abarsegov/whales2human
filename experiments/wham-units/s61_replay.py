"""S61. Repeat waveform hashes, pulse checks and decisions without model weights."""
from pathlib import Path
import hashlib,json,csv,sys,time
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s61_source import parameters,render,crop,rng,CASES,ARMS,VIEWS,DEN,RATE,TAPS,sha
from s61_features import features
from s61_predict import SEAL,LOCK,PRED,part,load,vectors,infer
from s61_score import TRUTH,LEDGER,score,fraction
from s61_recount import score as recount
from s61_audit import native,audit_axis
from s58_verify import grid


def pulse_check(d,wave):
    samples,z,norm,sigma,phase=parameters(d)
    absolute=np.arange(1024)[None,:]+samples[:,None]-512
    k=np.arange(-128,129)
    worst=0.
    for v in range(2):
        noise=np.convolve(rng(d,8+v).normal(0,sigma*(1+.1*v),11*RATE),TAPS,'same')
        isolated=wave[:6,v,absolute]-noise[absolute]
        assert isolated.shape==(6,30,1024)
        Y=np.fft.fft(np.fft.ifftshift(isolated,axes=-1))[:,:,:513]
        measured=abs(Y)
        worst=max(worst,float(abs(measured-measured[0:1]).max()))
        assert abs(np.sum(isolated**2,axis=2)-norm**2).max()<1.e-11
        amp=(.5+.5*np.cos(np.pi*k/128))*(1+v*k/640)
        amp*=norm*np.sqrt(512)/np.linalg.norm(amp)
        expected=(-1)**v*amp*np.exp(1j*phase[None,:,None])*np.exp(-1j*2.5*np.pi/1024*z[:,:,None]*k**2)
        assert abs(Y[:,:,160:417]-expected).max()<1.e-10
        assert abs(measured[:,:,:160]).max()<1.e-11 and abs(measured[:,:,417:]).max()<1.e-11
    assert worst<1.e-11
    return worst


def replay():
    start=time.process_time()
    pin=json.loads(SEAL.read_text())
    assert sha(TRUTH)==pin['truth'] and pin['prior']==24850
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    assert len({x['input'] for x in pin['inputs']})==len({x['codec'] for x in pin['inputs']})==672
    stamp=json.loads(LEDGER.read_text())
    assert stamp['lock']==sha(LOCK) and all(sha(ROOT/name)==s for name,s in stamp['files'].items())
    data=load()
    truth=json.loads(TRUTH.read_text())
    pred={(p['row'],p['arm']):p for p in json.loads(PRED.read_text())}
    assert len(pred)==2688
    order=rng(24,61).permutation(672).reshape(24,7,4)
    counts={}
    with (ROOT/'s61-diagnostics.csv').open(newline='') as f:
        diag={(int(z['row']),z['arm']):z for z in csv.DictReader(f)}
    assert len(diag)==768
    worst=0.
    peakerr=0.
    for d in range(24):
        wave,info,_=render(d)
        worst=max(worst,pulse_check(d,wave))
        for c,v in np.ndindex(7,4):
            i=int(order[d,c,v])
            q=truth[i]
            assert q==dict(row=i,draw=d,case=CASES[c],view=VIEWS[v],**info[c])
            ticks=grid(VIEWS[v])
            assert np.array_equal(ticks,data['ticks'][i])
            x=crop(wave,c,v)
            assert hashlib.sha256(x.tobytes()).hexdigest()==pin['inputs'][i]['input']
            times,b=native(x,ticks,(16000,9000)[v//2])
            assert list(times)==part(data,'native',i).tolist()
            peakerr=max(peakerr,float(np.max(abs(b-part(data,'B',i)),initial=0)))
            for a,(t,g) in vectors(data,i).items():
                p=pred[i,a]
                assert p['times']==t.tolist() and audit_axis(g,p['axis'])
                if c<2:
                    result=diag[i,a]
                    complete=int(result['complete'])
                    assert complete==score(q,p)['complete']
                    if complete:
                        # Compute the two centroid distances using blocks of the raw Gram.
                        total=np.trace(g)-g.sum()/30
                        def check(y):
                            left=np.flatnonzero(np.array(y)<0)
                            right=np.flatnonzero(np.array(y)>0)
                            def dot(u,v):
                                return g[np.ix_(u,v)].mean()
                            return (7.5*(dot(left,left)+dot(right,right)-2*dot(left,right))/total
                                    if total>1e-16 else 0.)
                        m=check(q['labels'])
                        alt=check(info[1-c]['labels'])
                        assert abs(m-float(result['fraction']))<1.e-7
                        assert abs(alt-float(result['other']))<1.e-7
                        assert abs(m-alt-float(result['margin']))<1.e-7
                    else:
                        assert all(float(result[k])==-1 for k in ('fraction','other','margin'))
                    counts.setdefault((d,a),[]).append(result)
    assert peakerr<1.e-7
    with (ROOT/'s61-sensitivity.csv').open(newline='') as f:
        s=list(csv.DictReader(f))
    assert len(s)==len(counts)==96
    for row in s:
        g=counts.pop((int(row['draw']),row['arm']))
        assert len(g)==8
        complete=all(int(z['complete']) for z in g)
        mn=min(float(z['fraction']) for z in g)
        gap=min(float(z['margin']) for z in g)
        assert float(row['minimum'])==mn and float(row['advantage'])==gap
        assert int(row['complete'])==complete and int(row['sensitive'])==(complete and mn>=.10 and gap>=.05)
    assert not counts
    out=json.loads((ROOT/'s61-results.json').read_text())
    with (ROOT/'s61-scenes.csv').open(newline='') as f:
        tables=list(csv.DictReader(f))
    for a in ARMS:
        for k,num in out['totals'][a].items():
            assert num==sum(int(w[k]) for w in (s if k in ('sensitive','complete') else tables) if w['arm']==a)
    h=out['totals']['H']
    assert out['beyond']==(h['sensitive']>=20 and out['totals']['T']['sensitive']<=1)
    assert out['passed']==(out['beyond'] and min(h['recovery'],h['strict'],h['quiet'])>=20)
    print('PASS 672 waveform hashes, native events and axes, 768 diagnostic rows, DFT error',worst,
          'centroid error',peakerr,'CPU',round(time.process_time()-start,3))


def toy():
    d=24
    wave,info,_=render(d)
    pulse_check(d,wave)
    assert len({crop(wave,c,v).tobytes() for c,v in np.ndindex(7,4)})==28
    u=rng(d,12)
    for v in (0,3):
        ticks=grid(VIEWS[v])
        x=crop(wave,0,v)
        s=info[0]['samples']
        y=info[0]['labels']
        alt=info[1]['labels']
        H=u.normal(0,.05,(459,1280))
        D=u.normal(0,.05,(459,32))
        projection=np.zeros(1280)
        projection[0]=1.
        for label,when in zip(y,s):
            j=np.argmin(abs(ticks-when*DEN))
            H[j,0]=6
            H[j+1,1:]=label
            D[j+1,1:]=label
        _,times,G,bt,b,_=features(x,H,D,projection,ticks,(16000,9000)[v//2])
        assert len(times)==30
        for name,g in zip(('H','D'),G):
            p=infer(0,name,np.asarray(times),g)
            q=dict(row=0,draw=d,view=VIEWS[v],case='X',**info[0])
            assert score(q,p)==recount(q,p)
            assert fraction(g,y)>fraction(g,alt)
        assert len(bt)==len(b)
    print('PASS engineering draw 24, DFT, fabricated latent features and decisions')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        if sys.argv[1:]==['--toy']:
            toy()
        else:
            replay()
