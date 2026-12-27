"""S66R transport audit. No truth or measurement access in --sealed mode."""
import sys,json,time,hashlib
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(only_seal):
    start=time.process_time()
    seal=ROOT/'s66-seal.json'
    bank=ROOT/'s66-bank.npz'
    lock=ROOT/'s66-locked.json'
    recover=ROOT/'s66-recover.py'
    stamp=json.loads(seal.read_text())
    assert stamp['recovery']==hashlib.sha256(recover.read_text(encoding='utf8').encode()).hexdigest()
    assert stamp['initial_upper_seconds']==1680 and 0<stamp['seconds']<1920
    assert stamp['bank']==digest(bank)
    assert len(stamp['checkpoints'])==len(set(stamp['checkpoints']))==24
    chunks=sorted(ROOT.glob('s66r-draw-*.npz'))
    assert len(chunks)==24 and [digest(p) for p in chunks]==stamp['checkpoints']
    if only_seal:
        assert not lock.exists() and not (ROOT/'s66-predictions.json').exists()
        print('PASS 24 distinct hashes, recovery and time limit, CPU',round(time.process_time()-start,3))
        return
    assert json.loads(lock.read_text())==dict(seal=digest(seal),predictions=digest(ROOT/'s66-predictions.json'))
    truth_path=ROOT/'s66-truth.json'
    assert digest(truth_path)==stamp['truth']
    truth=json.loads(truth_path.read_text())
    with np.load(bank,allow_pickle=False) as saved:
        data={k:saved[k] for k in saved.files}
    seen=set()
    bound=np.zeros(4)
    elapsed=0.
    clean=0.
    for d,path in enumerate(chunks):
        with np.load(path,allow_pickle=False) as part:
            ids=part['ids'].tolist()
            assert len(set(ids))==len(ids)==72 and not seen.intersection(ids)
            seen.update(ids)
            assert all(truth[i]['draw']==d for i in ids)
            assert json.loads(str(part['truth']))==[truth[i] for i in ids]
            assert json.loads(str(part['inputs']))==[stamp['inputs'][i] for i in ids]
            for field in ['tracks','ticks']:
                assert np.array_equal(part[field],data[field][ids])
            for name in ['times','H','D','native','B','J','K']:
                ptr=part[name+'_ptr']
                full=data[name+'_ptr']
                a=part[name]
                assert len(ptr)==73 and ptr[0]==0 and ptr[72]==len(a)
                for j,i in enumerate(ids):
                    assert np.array_equal(a[ptr[j]:ptr[j+1]],data[name][full[i]:full[i+1]])
            assert elapsed<float(part['seconds'])<stamp['seconds']
            assert np.all(bound<=part['checks']) and clean<=float(part['magnitude'])
            elapsed=float(part['seconds'])
            bound=part['checks']
            clean=float(part['magnitude'])
    assert seen==set(range(1728)) and bound.tolist()==stamp['checks'] and clean==stamp['magnitude']
    print('PASS matched 24 checkpoints to all 1728 rows, CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--sealed']):
        raise ValueError('Require assertions and optional --sealed')
    main(bool(sys.argv[1:]))
