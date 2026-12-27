"""S59 anonymous predictions using pinned S58 peak times and S56 Fractional."""
from pathlib import Path
import json,sys,time,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s58_predict import detect,vertex,sha
from s56_predict import timing
from s59_broadband import peaks,STEP,DEN
BANK=ROOT/'s59-bank.npz'
SEAL=ROOT/'s59-seal.json'
NATIVE=ROOT/'s59-native.json'
PROP=ROOT/'s59-predictions.json'
LOCK=ROOT/'s59-locked.json'


def check_versions():
    for n,h in [('s58_predict.py','11fb54018e03f5cd10a7b3f0d9b45cbe1152f7cd7a14ce7eb7e8a5e234876215'),
                ('s56_predict.py','4b64153f61b75f72c6935df859422de4a33aa78d027646a501be2bb449dd5a37')]:
        assert hashlib.sha256((ROOT/n).read_text('utf8').encode()).hexdigest()==h


def summarize(times):
    t=np.asarray(times,dtype=np.int64)
    assert np.all(np.diff(t)>0)
    w=timing(t)
    return dict(times=t.tolist(),period=w['period'],call=w['fcall'],flat=w['flat'],score=w['fs'])


def infer(x,t,native):
    h=detect(x[0],t)
    indices=peaks(x[1],800*DEN//STEP)
    e=t[indices]
    fine=[int(t[j])+vertex(x[1],j) for j in indices]
    return dict(H0=t[h['peaks']].tolist(),H1=h['fine'],E0=e.tolist(),E1=fine,B=native)


def main():
    check_versions()
    if sys.argv[1:]==['--toy']:
        t=np.arange(459,dtype=np.int64)*STEP
        x=np.zeros((2,459))
        x[:,9:12]=[1,4,3]
        r=infer(x,t,[int(t[10])])
        assert r['E0']==r['H0']==r['B'] and r['E1']==r['H1']==[10*STEP+STEP//4]
        assert not summarize([])['call']
        print('PASS frozen versions, broadband peak and common interpolation')
        return
    check=sys.argv[1:]==['--check']
    assert check or (len(sys.argv)==1 and not (LOCK.exists() or PROP.exists()))
    start=time.process_time()
    pin=json.loads(SEAL.read_text())
    assert sha(BANK)==pin['bank'] and sha(NATIVE)==pin['native']
    for n in ('s59_predict.py','s59_broadband.py'):
        assert hashlib.sha256((ROOT/n).read_text('utf8').encode()).hexdigest()==pin['scripts'][n]
    with np.load(BANK,allow_pickle=False) as bank:
        x,t=bank['tracks'],bank['ticks']
    b=json.loads(NATIVE.read_text())
    assert len(b)==864 and x.shape==(864,2,459) and t.shape==(864,459)
    rows=[dict(row=i,arm=a,**summarize(z)) for i in range(864)
          for a,z in infer(x[i],t[i],b[i]).items()]
    assert len(rows)==4320
    if check:
        lock=json.loads(LOCK.read_text())
        assert lock['seal']==sha(SEAL) and lock['predictions']==sha(PROP)
        assert rows==json.loads(PROP.read_text())
    else:
        with PROP.open('x') as f:
            json.dump(rows,f,separators=(',',':'),allow_nan=False)
        with LOCK.open('x') as f:
            json.dump(dict(seal=sha(SEAL),predictions=sha(PROP)),f,indent=2)
    print('PASS 4320 anonymous predictions',sha(LOCK),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
