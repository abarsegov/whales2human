"""Frozen two-placement selections on S99, with regeneration of the aligned native inputs."""
from pathlib import Path
import hashlib,sys,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,read,digest,index,encode,output
from s125_lock import pins as previous,grouped,vote,array
from s99_source import panel,order,SHIFTS

PRIOR='5fef19e0425f348b45bdad253abbd815a805f8e842e5ba5998c537573f734450'
SOURCES={'s89_checks.py':'1183889d2d4ca9dd4e4c5ab17b0a8f967ef7ba0ff6852fb91b3d7ae80a8fc9db',
         'reference/wham_clock.py':'e8f6c8257c93cb5aef06f763e23f6f363bc493111acd40d109a36d51047be69e',
         's99-preflight.json':'96870c678f0f30425282fb05f38ae6127a6782ce7f673a439f216218ceed0d7c',
         's99_source.py':'1cd4ca30e831de6cdcfeb9c2a48b011a63d0d4bfe392ce0d8f200d32350a5e57',
         's80_source.py':'51ef75e806556eea926d500ff01d1562ee13e3fe3bcaf7c8501e556f8784e5da',
         's59_source.py':'dccb3bfafc10e0ba274e14d71f7258a2d82c3e1fe33ca09815dc4112d90d0c95',
         's99-truth.json':'abca5873a65208ec51c44b4a26be45f0329520602efcf5ea5eb32e32f19bc28c'}
CODE=['s126-correction.md','s126-plan.md','s126_lock.py','s126_score.py','s126_examples.py']
FILES=['s126-strength.npy','s126-choices.npy','s126-status.npy']
METHODS='HABRTU'


def pins():
    assert PRIOR==digest('s125-ledger.json')
    prev=read('s125-ledger.json')
    assert prev['lock']==digest('s125-lock.json')
    lock=read('s125-lock.json')
    assert previous()=={k:lock[k] for k in ['prior','code']}
    for n,h in {**lock['files'],**prev['outputs'],**SOURCES}.items():
        assert digest(n)==h,n
    assert not read('s125-gates.json')['primary']
    return dict(prior=PRIOR,sources=SOURCES,code={n:digest(n) for n in CODE})


def aligned(a,b):
    return (np.array_equal(a[4800:108800],b[5280:109280]) and
            np.array_equal(a[:4800],b[:4800]) and np.array_equal(a[109280:],b[109280:])
            and not np.any(a[108800:109280]) and not np.any(b[4800:5280]))


def inputs():
    manifest=read('s99-preflight.json')
    truth=read('s99-truth.json')
    assert manifest['scripts']['s99_source.py']==SOURCES['s99_source.py']
    from s89_checks import verify_layout
    from reference.wham_clock import codec_input
    assert manifest['pins']['s89_checks.py']==SOURCES['s89_checks.py']
    assert len(manifest['layouts'])==240
    converted=set()
    layout=[]
    table=order()
    assert np.array_equal(table,index(99)) and np.array_equal(table.ravel(),np.ravel(truth['index']))
    assert SHIFTS==(0,3) and len(manifest['pairs'])==480
    seen=set()
    for d in range(24):
        data,meta,_=panel(d)
        assert meta==truth['settings'][d] and data.shape==(5,2,2,160000)
        for law in range(5):
            for r in range(2):
                a,b=data[law,:,r]
                assert aligned(a,b)
                assert verify_layout(data[law,:,r],SHIFTS)==dict(different=0,worst=0.)
                buffers=np.stack([codec_input(a),codec_input(b)])
                layout.append(verify_layout(buffers,SHIFTS,converted=True))
                assert layout[-1]==manifest['layouts'][10*d+2*law+r]
                for j,x in enumerate((a,b)):
                    n=table[d,law,j,r]
                    h=hashlib.sha256(x.tobytes()).hexdigest()
                    assert manifest['pairs'][n][0]==h and h not in seen
                    seen.add(h)
                    g=hashlib.sha256(buffers[j].tobytes()).hexdigest()
                    assert g==manifest['pairs'][n][1] and g not in converted
                    converted.add(g)
    assert len(seen)==len(converted)==480 and layout==manifest['layouts']
    return dict(native=len(seen),central=240,noise_pairs=48,aligned_samples=104000,
                shift_samples=480,rate=16000,archived_layouts=240,converted=len(converted),
                changed=sum(r['different'] for r in layout),maximum=max(r['worst'] for r in layout))


def choose(signs,strength,timing,acoustic):
    def selector(x):
        return np.where(x[0]>x[1],signs[0],np.where(x[1]>x[0],signs[1],0))
    out=np.stack([selector(strength),signs[0],signs[1],selector(np.roll(strength,15,axis=-1)),
                  selector(abs(timing)),acoustic])
    return out.astype(np.int8),(signs[0]*signs[1]).astype(np.int8)


def selections():
    ids=index(99)
    with np.load(ROOT/'s112-blind.npz',allow_pickle=False) as p:
        assert p['keep99'][ids[:,:4]].all() and not p['keep99'][ids[:,4]].any()
        assert (p['counts99'][ids[:,:4]]==30).all()
    record=read('s125-lock.json')['splits']
    def polarity(k):
        return np.array([record[1-i//12][k] for i in range(24)]).reshape(24,1,1,1)
    x=np.load(ROOT/'s122-ranks.npy',allow_pickle=False)
    z=np.load(ROOT/'s121-ranks.npy',allow_pickle=False)
    h=np.stack([grouped(x[k],ids)*mult for k,mult in [(1,11521),(2,23041),(3,23041)]])
    t=grouped(z[4,0],ids)
    u=vote(grouped(z[3,0],ids))*polarity('u')
    raw=np.stack([np.sign(h[0]),vote(h)])*polarity('h')
    strength=np.stack([abs(h[0]),np.min(abs(h),axis=0)])
    values=[choose(s,r,t,u) for s,r in zip(raw,strength)]
    calls=np.stack([q[0] for q in values])
    status=np.stack([q[1] for q in values])
    assert np.array_equal(np.where(status[1]==1,calls[1,1],0),np.load(ROOT/'s125-call.npy',allow_pickle=False))
    assert np.array_equal(calls[0,0][status[0]<0],(np.sign(h[0].sum(0))*polarity('h'))[status[0]<0])
    return strength,calls,status


def main(check):
    tic=time.process_time()
    log=pins()
    log['alignment']=inputs()
    for k,v in zip(FILES,selections()):
        output(k,array(v),check)
    log['files']={n:digest(n) for n in FILES}
    output('s126-lock.json',encode(log),check)
    print('PASS S126 aligned inputs and lock',digest('s126-lock.json'),'CPU',round(time.process_time()-tic,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
