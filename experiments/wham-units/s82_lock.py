"""S82. Anonymous readout of historical matrices. No truth or score tables."""
import hashlib,json,sys,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s81_distance import choose
from s81_predict import geometry,axis
PINS={
76:(6,'bcda26175916c59a3a0c4645515ee7d9304f3c4049c647dc82ba97262aa612ff','eaaf2c06ef7bc105aa9109b4b889d01705c5fe54f527239b1d14f9e19f322227'),
78:(9,'99b033b0cfb478b9ec8bc396a51366717871c43a6d2031b7c9679a66f20090cb','2e10177e5a5e1052044fe692054ec77f4c8816cd4e9c4f56b84f28e1e4c590da'),
79:(12,'a14d428d1d4af643f14a1849b2844adf89d5cf1adff5d35100676153e85646e1','25c175269eba06309584f9142ed62673f6222c7868cebea4ee46a06fe850d6f9'),
80:(12,'16c4901ae091f535af4119ee79c2db7b115cdff7779db2072093886193baba33','f3a03a3ea13970d9f8ab18c3e7613938d1557593b0b082f8126c30f67a1db28f')}
BIND=ROOT/'s82-bound.json'
DEC=ROOT/'s82-local80.npz'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def path(i,name):
    return ROOT/f's{i}-{name}'


def local(i):
    return ROOT/f's82-local{i}.npz'


def signed(i):
    n,h,b=PINS[i]
    assert sha(path(i,'locked.json'))==h and sha(path(i,'ledger.json'))==b
    ref=json.loads(path(i,'locked.json').read_text())
    assert sha(path(i,'seal.json'))==ref['seal'] and sha(path(i,'predictions.npz'))==ref['predictions']
    assert json.loads(path(i,'ledger.json').read_text())['lock']==h
    return n*48


def binding():
    d={}
    for i in PINS:
        n=signed(i)
        d[str(i)]=dict(archive=PINS[i][1],ledger=PINS[i][2],groups=n,slots=14*n,answers=sha(local(i)))
    scripts=['s81_predict.py','s81_distance.py','s81_score.py','s81_reference.py','s81_reference_middle.py',
             's80_source.py','s82_lock.py','s82_intervention.py','s82_reference.py','s82_panelcheck.py',
             's82_panels.py','s82_verify.py','s82_examples.py']
    hashes={s:hashlib.sha256((ROOT/s).read_bytes().replace(b'\r\n',b'\n')).hexdigest() for s in scripts}
    return dict(panel=d,projection=PINS[80][1],scripts=hashes)


def verify_lock():
    assert json.loads(BIND.read_text())==binding()


def answer(flat,offsets):
    decisions=[]
    coords=[]
    for b,e in zip(offsets[:-1],offsets[1:]):
        n=int(np.sqrt(e-b))
        assert n*n==e-b
        if not n:
            decisions.append(np.empty(0,np.int8))
            coords.append(np.empty(0))
            continue
        assert 10<=n<=127
        g=flat[b:e].reshape(n,n)
        assert abs(np.linalg.norm(g)-1)<1.e-8 and abs(g-g.T).max()<1.e-10
        assert abs(g.sum(0)).max()<1.e-7
        decisions.append(choose(g).astype(np.int8))
        coords.append(axis(g,geometry(g)[2]))
    def ptr(items):
        return np.r_[0,np.cumsum([len(v) for v in items])]
    return dict(ptr=ptr(decisions),values=np.concatenate(decisions),cp=ptr(coords),coord=np.concatenate(coords))


def main(check):
    start=time.process_time()
    if check:
        verify_lock()
    else:
        assert not BIND.exists() and not any(local(i).exists() for i in PINS)
    used=set()
    for i in PINS:
        n=signed(i)
        seal=json.loads(path(i,'seal.json').read_text())
        ids={q['input'] for q in seal['inputs']}
        assert len(ids)==n*12 and ids.isdisjoint(used)
        used.update(ids)
        with np.load(path(i,'predictions.npz'),allow_pickle=False) as z:
            p,g=z['ptr'],z['g']
            assert z['groups'].shape==(n,3,4) and np.array_equal(np.sort(z['groups'].ravel()),np.arange(n*12))
            assert len(p)==n*14+1 and np.all(np.diff(p)>=0) and p[0]==0 and p[-1]==len(g)
            answers=answer(g,p)
            if i==80:
                assert np.array_equal(answers['cp'],z['candidate_ptr'])
                np.testing.assert_allclose(answers['coord'],z['coord'],atol=1.e-10,rtol=0)
        if check:
            with np.load(local(i),allow_pickle=False) as f:
                assert set(f.files)==set(answers)
                for k,v in answers.items():
                    if k=='coord':
                        np.testing.assert_allclose(f[k],v,atol=1.e-10,rtol=0)
                    else:
                        assert np.array_equal(f[k],v)
        else:
            with local(i).open('xb') as f:
                np.savez_compressed(f,**answers)
        print('S',i,'slots',14*n,'CPU',round(time.process_time()-start,3),flush=True)
    assert len(used)==22464
    if not check:
        with BIND.open('x') as f:
            json.dump(binding(),f,indent=2)
    verify_lock()
    print('PASS S82 locked 26208 slots',sha(BIND),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions and optional --check only')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
