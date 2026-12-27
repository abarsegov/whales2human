"""Post-study accounting only. No alternative gate, parameter or new recordings."""
from pathlib import Path
import csv,sys,hashlib,json,io
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s62_order_check import order,veto
from s62_source import parameters,ARMS,VIEWS,sha
from s61_recount import decision


def tie_check():
    # One-dimensional centered features. Each sign has 3 edge events of 15.
    signs=[1]*7+[-1]*7+[1]*8+[-1]*8
    edges={6,7,13,14,21,22}
    assert all(sum(signs[i]==s for i in edges)==3 for s in (-1,1))
    for eps in [F(0),F(1,2),F(1,1000),F(1,10**9)]:
        y=[s*(1-eps if j in edges else F(1)) for j,s in enumerate(signs)]
        assert sum(y)==0 and sum(x*x for x in y)==30*(1-F(2,5)*eps+eps**2/5)
        assert (1-eps/5)**2>=F(3,4)*(1-F(2,5)*eps+eps**2/5)
        num,den=order(y)
        assert F(num,den)==(F(1) if eps else F(1,2))
        call,labels=decision(list(map(float,y)))
        assert call and labels==signs and veto(num,den)==bool(eps)


def main(check):
    tie_check()
    ledger=json.loads((ROOT/'s62-ledger.json').read_text())
    assert all(sha(ROOT/k)==h for k,h in ledger['files'].items())
    lock=ROOT/'s62-locked.json'
    assert sha(lock)==ledger['lock']
    meta=json.loads(lock.read_text())
    assert meta['predictions']==sha(ROOT/'s62-predictions.json')
    assert meta['seal']==sha(ROOT/'s62-seal.json')
    assert json.loads((ROOT/'s62-seal.json').read_text())['truth']==sha(ROOT/'s62-truth.json')
    pred={(p['row'],p['arm']):p for p in json.loads((ROOT/'s62-predictions.json').read_text())}
    truth=json.loads((ROOT/'s62-truth.json').read_text())
    by={(q['draw'],q['case'],q['view']):q['row'] for q in truth}
    def rows(name):
        with (ROOT/('s62-'+name+'.csv')).open(newline='') as f:
            return list(csv.DictReader(f))
    source={(int(x['draw']),x['arm'],x['view'],x['mode']):x for x in rows('orders')}
    scenes={(int(x['draw']),x['arm']):x for x in rows('scenes')}
    results=[]
    for arm in ARMS:
        for mode in ('live','stored'):
            levels=[0]*5
            for d in range(24):
                perm=parameters(d)[-1].tolist()
                cells=[]
                for v in VIEWS:
                    row=source[d,arm,v,mode]
                    full=bool(int(row['complete']))
                    valid=bool(int(row['valid']))
                    first=second=third=False
                    if valid:
                        original=[pred[by[d,k,v],arm]['axis'] for k in ('Sat','Move','Bits','Twin')]
                        if mode=='stored':
                            for i in (0,2):
                                original[i+1]=[original[i][k] for k in perm]
                        s,m,b,t=[F(*order(a)) for a in original]
                        first=s>=F(3,4)
                        second=first and s-m>=F(1,10)
                        third=second and s-m-b+t>=F(1,10)
                    assert third==int(row['passed'])
                    cells.append((full,valid,first,second,third))
                current=[int(all(r)) for r in zip(*cells)]
                assert current==sorted(current,reverse=True)
                for j,k in ((0,'complete'),(1,'valid'),(4,'passed')):
                    assert current[j]==int(scenes[d,arm][mode+'_'+k])
                levels=[a+b for a,b in zip(levels,current)]
            results.append(dict(arm=arm,mode=mode,complete=levels[0],valid=levels[1],
                                sat_at_least_075=levels[2],difference_at_least_010=levels[3],
                                adjusted_at_least_010=levels[4]))
    f=io.StringIO(newline='')
    w=csv.DictWriter(f,list(results[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(results)
    dest=ROOT/'s62-stages.csv'
    if check:
        assert dest.read_bytes()==f.getvalue().encode()
    else:
        with dest.open('xb') as out:
            out.write(f.getvalue().encode())
    print('PASS exact stage counts and rank tie example')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    main(bool(sys.argv[1:]))
