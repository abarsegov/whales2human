"""S111 serialization repair. Use the registered computations and preserve all partial files."""
from pathlib import Path
import csv,io,math,sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s111_score import (ARMS,pins,output,encode,collect,summarize,factorize,calibration,tab,gates,digest)

FIRST={
 "s111-contrasts.csv": "26cafaacfbb71e87473234a7374379cdc67e12a044d1a4fe51b8f3206661ee74",
 "s111-draws.csv": "7d7bd5cf05a0a53c0efe0524f619ede0d5eb16e60fb68dfb96a91c8ec4b7aac0",
 "s111-lock.json": "abf6ce5cf6db4e48aead8bd7da2938379afab7618a75770f8cf1fc4b289aeeb2",
 "s111-parts.csv": "b1909a8099bb164742a759b9bfaabae460934693b657b22fe5a063c284277c74",
 "s111-paths.csv": "ee0604f7d24c9271cde8063cae4f747f3acf3e090ae678653f7dd66017747b49"
}


def finite(buf):
    for row in csv.DictReader(io.StringIO(buf.decode('utf8'))):
        for key,value in row.items():
            if key not in ('arm','band') and value!='' and not math.isfinite(float(value)):
                return False
    return True


def fixtures():
    assert finite(b'arm,inflation,band,x\nH,1.2,near,0\n')
    for bad in (b'inf',b'-inf',b'NaN',b'1e999'):
        assert not finite(b'arm,inflation\nH,'+bad+b'\n')


def main(check):
    start=time.process_time()
    fixtures()
    ref=pins()
    assert all(digest(n)==v for n,v in FIRST.items())
    output('s111-lock.json',encode(ref),True)
    y,vals=collect()
    rows,draws,parts,paths,summary,shifts=[],[],[],[],[],[]
    for a in ARMS:
        r,d=summarize(a,y,vals[a])
        rows+=r
        draws+=d
        parts.append(dict(arm=a,**factorize(y,vals[a])))
        u,v,w=calibration(a,y,vals[a])
        paths+=u
        summary+=v
        shifts.append(w)
    assert len(paths)==480 and len(rows)==35 and len(draws)==240
    data=dict(contrasts=rows,draws=draws,parts=parts,paths=paths,summary=summary,shifts=shifts)
    files={'s111-'+k+'.csv':tab(v) for k,v in data.items()}
    files['s111-gates.json']=encode(gates(rows,draws))
    assert b',inflation,' in files['s111-summary.csv'].splitlines()[0]
    assert all(finite(buf) for name,buf in files.items() if name.endswith('.csv'))
    for name in FIRST:
        if name.endswith('.csv'):
            output(name,files[name],True)
    for name,buf in files.items():
        if name not in FIRST:
            output(name,buf,check)
    assert all(digest(n)==v for n,v in FIRST.items())
    assert pins()==ref
    output('s111-ledger.json',encode(dict(lock=digest('s111-lock.json'),outputs={n:digest(n) for n in files})),check)
    cpu=time.process_time()-start
    assert cpu<600
    print('PASS S111 matched slots and calibration',digest('s111-ledger.json'),'CPU',round(cpu,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    main('--check' in sys.argv)
