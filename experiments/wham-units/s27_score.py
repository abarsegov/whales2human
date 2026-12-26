"""Score the sealed S27 code streams and scalar tracks. No model code is imported."""
import csv
import json
import time
import math
from hashlib import sha256
from pathlib import Path
from statistics import median
import numpy as np

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'s27-data.npz'
SEAL=ROOT/'s27-seal.json'
LEDGER=ROOT/'s27-ledger.json'
NAMES=('collisions','bounds','ranks','summary')
FILES=[ROOT/f's27-{key}.csv' for key in NAMES]
DRAWS=range(24)


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def write_csv(path,header,rows):
    with path.open('x',newline='',encoding='utf8') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(header.split())
        out.writerows(rows)


def concentration(z):
    mu=math.fsum(z)/len(z)
    y=[float(v)-mu for v in z]
    rms=math.sqrt(math.fsum(t*t for t in y)/len(y))
    return math.fsum(map(abs,y))/(len(y)*rms) if rms>1e-12 else 0.


def main():
    start=time.process_time()
    assert not any(p.exists() for p in [*FILES,LEDGER])
    seal=json.loads(SEAL.read_text('utf8'))
    assert sha(DATA)==seal['manifest'] and seal['bytes']==DATA.stat().st_size
    for key in ('source','collect'):
        src=(ROOT/f's27_{key}.py').read_text('utf8')
        assert sha256(src.encode()).hexdigest()==seal['source' if key=='source' else 'code']
    assert seal['seconds']<3600 and seal['energy']<1e-10
    assert len(set(seal['draws']))==24
    with np.load(DATA,allow_pickle=False) as ar:
        data={k:ar[k] for k in ar.files}
    views,cases,arms=(list(data[k]) for k in ('views','cases','arms'))
    codes=data['codes']
    coll,bounds,ranks,summary=[],[],[],[]
    for c,case in enumerate(cases[1:],1):
        same={4:[],14:[]}
        for v,view in enumerate(views):
            delta={}
            for count in (4,14):
                delta[count]=[int(np.sum(codes[i,v,c,:count]!=codes[i,v,0,:count])) for i in DRAWS]
                same[count].append({i for i in DRAWS if delta[count][i]==0})
            four,full=same[4][-1],same[14][-1]
            assert full<=four
            for i in four:
                assert all(data[k][i,v,c]==data[k][i,v,0] for k in ('H','D'))
                assert np.array_equal(data['tracks'][i,v,0,:3],data['tracks'][i,v,c,:3])
            rel=data['relative'][:,v,c]
            assert np.all(rel>0)
            coll.append((case,view,len(four),len(full),len(four-full),median(delta[4]),median(delta[14]),median(rel)))
        any4,any14=[len(set.union(*same[k])) for k in (4,14)]
        all4,all14=[len(set.intersection(*same[k])) for k in (4,14)]
        bounds.append((case,any4,all4,any14,all14,24-any4,24-all4))
    for a,arm in enumerate(arms):
        scores={}
        calls={}
        for c,case in enumerate(cases):
            for v,view in enumerate(views):
                xs=[concentration(data['tracks'][i,v,c,a]) for i in DRAWS]
                assert all(0<=x<=1+1e-12 for x in xs)
                scores[case,view]=xs
                calls[case,view]={i for i in DRAWS if xs[i]>=.97}
        positive=set.intersection(*(calls['binary',v] for v in views))
        noise=max(len(calls['noise',v]) for v in views)
        for case in cases[1:]:
            wins,losses,negative=(set(DRAWS) for _ in range(3))
            for v in views:
                b,z=scores['binary',v],scores[case,v]
                up={i for i in DRAWS if b[i]>z[i]+1e-10}
                down={i for i in DRAWS if z[i]>b[i]+1e-10}
                assert not up&down
                wins&=up
                losses&=down
                negative-=calls[case,v]
                ranks.append((arm,case,v,median(b),median(z),len(calls['binary',v]),len(calls[case,v]),
                              len(up),len(down),24-len(up|down)))
            if case=='noise':
                continue
            worst=max(len(calls[case,v]) for v in views)
            paired=len(positive&negative)
            gate=int(len(positive)>=20 and worst<=3 and noise<=3 and paired>=20)
            summary.append((arm,case,len(positive),len(negative),len(wins),len(losses),
                            paired,noise,worst,int(len(wins)>=20),gate))
    assert list(map(len,[coll,bounds,ranks,summary]))==[21,7,84,24]
    write_csv(FILES[0],'case view equal4 equal14 tail_only median4 median14 median_relative',coll)
    write_csv(FILES[1],'case any4 all4 any14 all14 single_max fusion_max',bounds)
    write_csv(FILES[2],'arm case view median_binary median_other binary_calls other_calls wins losses ties',ranks)
    write_csv(FILES[3],'arm case binary_all reject_all wins_all losses_all paired worst_noise worst_other sensitivity screen',summary)
    stamp={path.name:sha(path) for path in [DATA,SEAL,*FILES]}
    size=sum(p.stat().st_size for p in [DATA,SEAL,*FILES])
    elapsed=time.process_time()-start
    assert elapsed<120 and size<500*2**20
    with LEDGER.open('x') as f:
        json.dump(dict(hashes=stamp,bytes=size,cpu=elapsed),f,indent=2)
    print('S27 sealed code equality and shape reports. CPU seconds',round(elapsed,3))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
