"""Post-score diagnostic of the actual preprocessing gain, no encoding.
The independent polyphase implementation replays native inputs in the portable
archive. When the pinned local adapter is available, check one case against it.
"""
from pathlib import Path
from hashlib import sha256
import sys,csv,json,time
import numpy as np
from scipy.signal import upfirdn
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s50_source import render,crop,STATES,POLICIES
ADAPTER="68a19e3435a7f3c55bb6e955774ea2c58ee700f0a2bea54c0d4a11a322de9ffc"
taps=np.sinc(np.arange(-28224,28225)/441)*np.kaiser(56449,8.6)
taps*=441/taps.sum()
filt=np.pad(taps,(96,0))
assert (28224+96)==177*160


def convert(x):
    y=upfirdn(filt,x,up=441,down=160)[177:441177]
    assert len(y)==441000
    z=y-y.mean()
    g=.05/np.sqrt(np.mean(z*z))
    limit=min(1.,.99/np.max(np.abs(g*z)))
    return y,g,limit,((z*g)*limit).astype('f')


def main():
    start=time.process_time()
    assert __debug__
    path=ROOT/'reference'/'wham_clock.py'
    if path.exists():
        code=path.read_text(encoding='utf8').split('def smoke():')[0].rstrip()
        assert sha256(code.encode()).hexdigest()==ADAPTER
        ns={'__name__':'check_preproc'}
        exec(compile(code,'wham_clock.py','exec'),ns)
        x=crop(render(24)[0][0,0,0],0)
        y,_,_,out=convert(x)
        a=np.max(abs(y-ns['resample'](x)))
        b=np.max(abs(out-ns['codec_input'](x)))
        assert a<1e-12 and b<1e-7
        print('PASS pinned engineering adapter',a,b,flush=True)
    meta=json.loads((ROOT/'s50-seal.json').read_text())
    ids={(w['draw'],w['c'],w['p'],w['v']):w['input'] for w in meta['ids']}
    assert len(ids)==768
    records=[]
    for d in range(24):
        waves,refs,_=render(d)
        for p,v,e in np.ndindex(2,2,2):
            # -190 through -50 ms around each reference. Each fifth pulse
            # lies inside. Other pulses are outside even the resampler support.
            offsets=refs-(16000-7000*v)
            idx=np.concatenate([np.arange(((int(k)-3040)*441+159)//160,
                                          (int(k)-800)*441//160+1) for k in offsets])
            base=None
            for j,state in enumerate(STATES):
                version=2*j+e
                x=crop(waves[p,version,v],v)
                assert sha256(x.tobytes()).hexdigest()==ids.pop((d,p,version,v))
                y,g,limit,z=convert(x)
                raw=y[idx]
                segment=z[idx].astype(float)
                if base is None:
                    base=raw,segment,g*limit
                assert np.array_equal(raw,base[0])
                gain=g*limit
                shift=gain/base[2]-1
                local_change=np.linalg.norm(segment-base[1])/np.linalg.norm(base[1])
                records.append(dict(draw=d,noise=POLICIES[p],receiver='BE'[v],edit=e,state=state,
                                    rms_gain=g,peak_factor=limit,net_gain=gain,
                                    relative_gain=shift,relative_input_change=local_change))
    assert not ids and len(records)==768
    rows=[]
    for p in POLICIES:
        for state in STATES:
            selected=[r for r in records if r['noise']==p and r['state']==state]
            assert len(selected)==96
            per=[]
            for d in range(24):
                z=[r for r in selected if r['draw']==d]
                assert len(z)==4
                per.append([np.mean([r['relative_gain'] for r in z]),
                            np.mean([abs(r['relative_gain']) for r in z]),
                            np.mean([r['relative_input_change'] for r in z])])
            gain,absolute,local=np.median(per,axis=0)
            rows.append(dict(noise=p,state=state,capped=sum(r['peak_factor']<1 for r in selected),
                             gain=gain,absolute=absolute,change=local,
                             max_change=max(r['relative_input_change'] for r in selected)))
    for name,data in [('levels',records),('level-summary',rows)]:
        file=ROOT/('s50-'+name+'.csv')
        if file.exists():
            with file.open(newline='') as f:
                actual=list(csv.DictReader(f))
            assert len(actual)==len(data)
            for r,q in zip(actual,data):
                for k,v in q.items():
                    assert r[k]==v if isinstance(v,str) else abs(float(r[k])-v)<1e-9
        else:
            with file.open('x',newline='') as f:
                out=csv.DictWriter(f,fieldnames=data[0],lineterminator='\n')
                out.writeheader()
                out.writerows(data)
    print('PASS 768 preprocessing checks and 8 summaries. CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    with threadpool_limits(limits=1):
        main()
