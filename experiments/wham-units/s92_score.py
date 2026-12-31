"""S92 scoring of the locked contrasts, with all original decisions reproduced."""
import csv, json, math, sys, time, itertools
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s92_lock import ROOT, SEAL, ARR, source, sha, binding, ARMS, CLOCKS, CASES, MODES, entries, matrices

LABELS=('A2','Q8','A0','A1','B0','B1','Ratio','Minus','Plus')
DIRECTIONS=LABELS[2:6]
FILES=('s92-own.csv','s92-common.csv','s92-summary.csv','s92-gates.json')
LEDGER=ROOT/'s92-ledger.json'


def prior():
    assert json.loads(SEAL.read_text())==binding()
    ledger=json.loads((ROOT/'s91-ledger.json').read_text())
    assert ledger['lock']==sha(ROOT/'s91-lock.json')
    assert all(sha(ROOT/n)==v for n,v in ledger['files'].items())
    truth=ROOT/'s91-truth.json'
    assert sha(truth)==ledger['truth']
    data=json.loads(truth.read_text())['settings']
    rows=[]
    for name in ['assignment','query']:
        with (ROOT/f's91-{name}.csv').open(newline='') as f:
            rows.append(list(csv.DictReader(f)))
    assert len(data)==24 and all(len(r)==2016 for r in rows)
    return np.array([x['roles'] for x in data]),rows


def metric(z):
    hit=np.sign(z).reshape(-1,30)
    points=30+hit.sum(1)
    joint=int((hit>0).all(0).sum())
    return dict(points=int(points.sum()),joint=joint,ok=int(points.min()>=45 and joint>=15)),points,int((hit==0).sum())


def check_old(item,stat,credit,ties,key,noise):
    d,a,w,c,m=key
    expected=dict(draw=d,arm=a,clock=w,case=c,mode=m,complete=1,noise=noise,
                  same=stat['joint'],passed=stat['ok'],ties=ties,
                  **{f'q{j}':int(t) for j,t in enumerate(credit)})
    assert item=={k:str(v) for k,v in expected.items()}


def adjust(ratio):
    other=ratio.reshape(2,4,2,15).sum(-1)[:,:,::-1]
    offset=np.repeat(other,15,axis=2)
    return ratio*15-offset,ratio*15+offset


def margins(e,ratio,t,original):
    G,R,C=e
    g=G*t
    q=np.stack([g+t*C,g-t*C,g+t*R,g-t*R],axis=1)
    a,b,c,d=original.reshape(2,30,4).transpose(2,0,1)
    assert np.array_equal(q,2*t*np.stack([b-a,c-d,c-a,b-d],axis=1))
    assert np.array_equal(g,t*(b+c-a-d))
    assert np.array_equal((q>0).all(1),g>np.maximum(abs(C),abs(R)))
    good=(g>0).all(0)
    badC=(abs(C)>=g).any(0)
    badR=(abs(R)>=g).any(0)
    barriers=dict(Conly=int((good&badC&~badR).sum()),Ronly=int((good&badR&~badC).sum()),
                  Both=int((good&badR&badC).sum()))
    orient=np.array([1,-1,1,-1])[None,:,None]*t
    minus,plus=adjust(ratio)
    scores=[g,q,*[q[:,j] for j in range(4)],ratio*orient,minus*orient,plus*orient]
    return scores,barriers


def score():
    q,_,counts=source()
    truth,old=prior()
    with np.load(ARR,allow_pickle=False) as z:
        effects,ratios=z['effects'],z['ratio']
    out=[]
    for idx,key in enumerate(entries()):
        d,arm,clock,case,mode=key
        noise=int(counts[d,int(arm not in 'HDW'),3].min()>=30)
        bits=truth[d]
        assert (bits[0]+bits[1]==1).all() and (bits[2]+bits[3]==1).all()
        t=np.where(bits[0]==bits[2],1,-1)
        assert t.sum()==0
        scores,barriers=margins(effects[idx],ratios[idx],t,matrices(q,key))
        row=dict(draw=d,arm=arm,clock=clock,case=case,mode=mode,noise=noise)
        for i,(tag,v) in enumerate(zip(LABELS,scores)):
            stat,credit,ties=metric(v)
            if i<2:
                check_old(old[i][idx],stat,credit,ties,key,noise)
            row.update({tag+'_'+k:value for k,value in stat.items()})
        assert row['A2_joint']==row['Q8_joint']+sum(barriers.values())
        assert not row['Q8_ok'] or all(row[j+'_ok'] for j in DIRECTIONS)
        row.update(barriers)
        row['changed']=int((np.sign(scores[1])!=np.sign(scores[6])).sum())
        out.append(row)
    return out


def lower(n):
    if not n:
        return 0.
    lo,hi=0.,1.
    for _ in range(60):
        p=(lo+hi)/2
        if sum(math.comb(24,k)*p**k*(1-p)**(24-k) for k in range(n,25))>.05:
            hi=p
        else:
            lo=p
    return (lo+hi)/2


def aggregate(rows):
    groups={}
    for v in rows:
        groups.setdefault(tuple(v[x] for x in ['arm','clock','case','mode']),[]).append(v)
    assert len(groups)==84
    summary=[]
    lookup={}
    for k,g in groups.items():
        assert [x['draw'] for x in g]==list(range(24))
        def total(name):
            return sum(x[name] for x in g)
        item=dict(zip(['arm','clock','case','mode'],k))
        for tag in LABELS:
            n=8 if tag in ('Q8','Ratio','Minus','Plus') else 2
            item[tag+'rate']=total(tag+'_points')/(24*n*60)
            item[tag+'joint']=total(tag+'_joint')/720
            item[tag+'pass']=total(tag+'_ok')
        for col in ['Conly','Ronly','Both','changed','noise']:
            item[col]=total(col)
        for name,start,stop in [('all',0,24),('early',0,20),('fresh',20,24)]:
            block=g[start:stop]
            vals=[sum(x[t+'_ok'] for x in block) for t in ('A2',*DIRECTIONS,'Q8','Minus')]
            pair,mean,full=vals[0],sum(vals[1:5])/4,vals[5]
            item.update({name+'A':pair,name+'M':mean,name+'Q':full,name+'X':vals[-1],
                         name+'gap':pair-mean,name+'cost':mean-full})
        lookup[k]=item
        summary.append(item)
    clean={}
    for a in ARMS:
        clean[a]=all(v['noise']<=1 and all(v[t+'pass']<=1 for t in LABELS)
                     for k,v in lookup.items() if k[0]==a and k[2]=='Burst')
    def qualify(v):
        matched=sum(v[t+'_ok'] for t in DIRECTIONS)<=2
        higher=4*v['A2_points']-v['Q8_points']>=24
        corrected=all(v['Minus_points']-v[k+'_points']>=24 for k in ('Q8','Ratio','Plus'))
        return (bool(v['A2_ok']),matched,higher,bool(v['A2_ok'] and matched and higher),bool(v['Minus_ok'] and corrected))
    def passed(n):
        return n>=20 and lower(n)>.5
    base=extra=0
    for d in range(24):
        z=[v for v in rows if v['arm']=='U' and v['draw']==d and v['case']!='Burst']
        assert len(z)==8
        cal=all(v['Q8_ok'] and v['A2_ok'] for v in z)
        base+=int(cal)
        extra+=int(cal and all(v['Minus_ok'] for v in z))
    gated=clean['U'] and passed(base)
    calibrated=clean['U'] and passed(extra)
    details={}
    for arm in ARMS:
        clocks=CLOCKS[:1 if arm in 'WA' else 2]
        out={}
        for case in CASES[:2]:
            fixed=[]
            for mode in MODES:
                record=[set() for j in range(5)]
                for d in range(24):
                    for j,b in enumerate(zip(*(qualify(groups[arm,w,case,mode][d]) for w in clocks))):
                        if all(b):
                            record[j].add(d)
                a,q,diff,g,r=record
                fixed.append(r)
                out[case+mode]=dict(passA=len(a),fewQ=len(q),gain=len(diff),joint=sorted(g),
                                     lower=lower(len(g)),advantage=gated and clean[arm] and passed(len(g)),
                                     rescueDraws=sorted(r),rescueLower=lower(len(r)),
                                     rescue=calibrated and clean[arm] and passed(len(r)))
            both=fixed[0]&fixed[1]
            out[case+'Both']=dict(count=len(both),robust=calibrated and clean[arm] and passed(len(both)))
        details[arm]=out
    return summary,dict(calibration=base,correctedCalibration=extra,clean=clean,details=details,
                        diagnostic=details['H']['HeldSame']['advantage'])


def process(check):
    start=time.process_time()
    if not check:
        assert not LEDGER.exists() and not any((ROOT/f).exists() for f in FILES)
    rows=score()
    summary,gates=aggregate(rows)
    for n,items in zip(FILES,[[v for v in rows if v['clock']==w] for w in CLOCKS]+[summary]):
        if check:
            with (ROOT/n).open(newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in row.items()} for row in items]
        else:
            with (ROOT/n).open('x',newline='',encoding='utf8') as f:
                writer=csv.DictWriter(f,fieldnames=items[0].keys(),lineterminator='\n')
                writer.writeheader()
                writer.writerows(items)
    for path,obj in [(ROOT/FILES[-1],gates),(LEDGER,None)]:
        if obj is None:
            obj=dict(lock=sha(SEAL),files={n:sha(ROOT/n) for n in FILES})
        if check:
            assert json.loads(path.read_text())==obj
        else:
            with path.open('x',encoding='utf8',newline='') as f:
                json.dump(obj,f,indent=2,allow_nan=False)
    print('PASS S92 2016 matched rows, 84 summaries',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    process(bool(sys.argv[1:]))
