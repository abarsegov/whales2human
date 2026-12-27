"""Check S64 inputs and recount locked decisions from the stored features."""
import sys,csv,json,time,hashlib
from pathlib import Path
from collections import Counter
from itertools import combinations
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s64_source import render,parameters,crop,sha,CASES,SHIFTS,INDEX,ARMS,PRIMARY
from s64_predict import load,SEAL,LOCK,PRED
from s64_pair_check import verify
from s64_clocks import derive_clock,verify_clock,verify_crops
from s61_recount import decision
from s61_audit import audit_axis,native
from s56_detector import retained_peaks
from s58_verify import matches_fine
TRUTH=ROOT/'s64-truth.json'
LEDGER=ROOT/'s64-ledger.json'


def table(name,n):
    with (ROOT/('s64-'+name+'.csv')).open(newline='') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==n
    return rows


def part(data,name,row):
    ptr=data[name+'_ptr']
    return data[name][ptr[row]:ptr[row+1]]


def readout(data,row,name):
    if name in ('B','J','K'):
        t=part(data,'native',row)
    else:
        t=part(data,'times',row)
    if name=='B':
        v=part(data,'B',row)
        g=np.multiply.outer(v,v)
    elif name=='T':
        v=np.asarray([(int(y)-int(x))/88200 for x,y in zip(t,t[1:])])
        g=np.multiply.outer(np.insert(v,0,v[0]),np.insert(v,0,v[0])) if len(v) else np.zeros((len(t),len(t)))
    else:
        g=part(data,name,row).reshape((len(t),len(t)))
    return t,g


def record(t,p,r,ticks,g):
    assert t['row']==p['row']==int(r['row'])
    assert (r['case'],r['arm'],int(r['draw']),int(r['receiver']),int(r['shift']))==(
        t['case'],p['arm'],t['draw'],t['receiver'],t['shift'])
    assert ticks.tolist()==p['times'] and audit_axis(g,p['axis'])
    call,labels=decision(p['axis'])
    assert (call,labels)==(p['call'],p['labels'])
    samples=t['samples']
    full=len(samples)==len(ticks) and all(abs(x*88200-int(y))<=49392000 for x,y in zip(samples,ticks))
    n=-1
    if t['labels']:
        if full and len(labels)==30:
            n=sum(x==y for x,y in zip(t['labels'],labels))
            n=max(n,30-n)
        good=call and n>=26
    else:
        good=not call
    for k,v in dict(call=call,correct=n,complete=full,ok=good,peaks=len(ticks)).items():
        assert int(r[k])==v,(k,r)
    return full


def norm(g):
    size=len(g)
    if not size:
        return None
    p=np.eye(size)-np.full((size,size),1/size)
    f=p@g@p
    r=np.sqrt(np.sum(f**2))
    return f/r if r>1e-10 else None


def pattern(calls):
    # Reduce by label exchange. There are eight essentially different squares.
    a,b,c,d=[int(k!=calls[0]) for k in calls]
    code=b*4+c*2+d
    out=dict(short_only=int(code==5),long_only=int(code==3),
             checker=int(code==6),constant=int(code==0),isolated=int(code in (1,2,4,7)))
    assert sum(out.values())==1
    out['short']=2*(out['short_only']+out['checker'])+out['isolated']
    out['long']=2*(out['long_only']+out['checker'])+out['isolated']
    out.update(diagonal=d,other=int(b!=c))
    assert out['short']-out['long']==2*(out['short_only']-out['long_only'])
    if d:
        assert ((a!=b) or (b!=d)) and ((a!=c) or (c!=d))
    return out


def check_group(record,tracks,g,primary):
    calls=[int(r['call']) for r in tracks]
    assert record['code']==''.join(map(str,calls))
    expected=pattern(calls)
    for k,x in expected.items():
        assert int(record[k])==x
    ok=all(int(t['complete']) for t in tracks)
    valid=ok and primary and all(a is not None for a in g)
    assert int(record['complete'])==ok and int(record['valid'])==valid
    drift={}
    for i,j in combinations(range(4),2):
        x=-1. if not valid else float(np.linalg.norm(g[i]-g[j])**2/2)
        assert abs(float(record[f'd{i}{j}'])-x)<1e-9
        drift[i,j]=x
    return expected,drift,valid


def check_scene(s,items,cells):
    summary={}
    for case in CASES:
        summary[case.lower()]=int(all(int(x['ok']) for x in items[case]))
    summary['recovery']=min(summary['x'],summary['bits'])
    summary['strict']=min(summary[x.lower()] for x in CASES)
    summary['quiet']=int(sum(int(x['peaks']) for x in items['Noise'])==0)
    for prefix,cases in [('all_',CASES),('',PRIMARY)]:
        selected=[cells[k,r] for k in cases for r in (0,1)]
        counts=Counter()
        for x,_,_ in selected:
            counts.update(x)
        summary.update({prefix+k:y for k,y in counts.items()})
        summary[prefix+'any']=int(counts['constant']<len(selected))
        summary[prefix+'rep']=int(counts['diagonal']>0)
        summary[prefix+'more_short']=int(counts['short_only']>counts['long_only'])
        summary[prefix+'more_long']=int(counts['long_only']>counts['short_only'])
    summary['valid']=int(all(row[2] for row in selected))
    l,h=-1.,-1.
    if summary['valid']:
        l=float(np.mean([x[0,1]+x[2,3] for _,x,_ in selected])/2)
        h=float(np.mean([x[0,2]+x[1,3] for _,x,_ in selected])/2)
    assert abs(l-float(s['drift_short']))<1e-9 and abs(h-float(s['drift_long']))<1e-9
    summary['stable']=int(summary['valid'] and l<=.02 and h<=.02)
    summary['geom_short']=int(l>=2*h and l-h>=.02)
    summary['geom_long']=int(h>=2*l and h-l>=.02)
    assert set(s)=={'draw','arm','drift_short','drift_long',*summary}
    assert all(int(s[k])==v for k,v in summary.items())
    return summary


def main():
    start=time.process_time()
    seal=json.loads(SEAL.read_text())
    assert seal['prior']==27154 and sha(TRUTH)==seal['truth']
    assert len({v['input'] for v in seal['inputs']})==len({v['codec'] for v in seal['inputs']})==1152
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    ledger=json.loads(LEDGER.read_text())
    assert sha(LOCK)==ledger['lock'] and all(sha(ROOT/k)==v for k,v in ledger['files'].items())
    data=load()
    truth=json.loads(TRUTH.read_text())
    pred={(p['row'],p['arm']):p for p in json.loads(PRED.read_text())}
    rec={(int(t['row']),t['arm']):t for t in table('records',6912)}
    groups={(int(t['draw']),t['arm'],t['case'],int(t['receiver'])):t for t in table('groups',1728)}
    scenes={(int(t['draw']),t['arm']):t for t in table('scenes',144)}
    assert len(rec)==len(pred)==6912 and len(groups)==1728 and len(scenes)==144 and len(truth)==1152
    order=np.random.default_rng([26122764,24,64]).permutation(1152).reshape(24,6,4,2)
    totals={a:Counter() for a in ARMS}
    by={}
    high=peak=0.
    pairs=0
    for d in range(24):
        wave,info,_=render(d)
        perm=parameters(d)[-1]
        high=max(high,verify(d,wave,info,perm.tolist()))
        shapes={}
        for c,r in np.ndindex(6,2):
            audio=np.stack([crop(wave,c,r,s) for s in SHIFTS])
            pairs+=verify_crops(audio)
            for k,s in enumerate(SHIFTS):
                i=int(order[d,c,k,r])
                t=truth[i]
                assert t==dict(row=i,draw=d,case=CASES[c],receiver=r,shift=s,**info[INDEX[c]])
                ticks=data['ticks'][i]
                assert verify_clock(s,ticks)
                x=audio[k]
                assert hashlib.sha256(x.tobytes()).hexdigest()==seal['inputs'][i]['input']
                times,b=native(x,ticks,16000-s)
                assert list(times)==part(data,'native',i).tolist()
                peak=max(peak,float(np.max(abs(b-part(data,'B',i)),initial=0)))
                raw=data['tracks'][i]
                p=retained_peaks(raw,ticks)
                found=part(data,'times',i)
                assert len(p)==len(found)
                assert all(matches_fine(raw,ticks,j,int(u))[0] for j,u in zip(p,found))
                for a in ARMS:
                    v,g=readout(data,i,a)
                    ok=record(t,pred[i,a],rec[i,a],v,g)
                    shapes[i,a]=norm(g) if ok and CASES[c] in PRIMARY else None
        for a in ARMS:
            cases={name:[] for name in CASES}
            cells={}
            for c,r in np.ndindex(6,2):
                ids=order[d,c,:,r].tolist()
                tracks=[rec[i,a] for i in ids]
                cases[CASES[c]].extend(tracks)
                cell=groups[d,a,CASES[c],r]
                cells[CASES[c],r]=check_group(cell,tracks,[shapes[i,a] for i in ids],CASES[c] in PRIMARY)
            value=check_scene(scenes[d,a],cases,cells)
            by[d,a]=value
            totals[a].update(value)
    report=json.loads((ROOT/'s64-results.json').read_text())
    assert report['totals']=={a:dict(x) for a,x in totals.items()}
    for k in ('recovery','strict'):
        diff=[by[d,'J'][k]-by[d,'H'][k] for d in range(24)]
        assert report['changes'][k+'_gain']==diff.count(1)
        assert report['changes'][k+'_loss']==diff.count(-1)
    gates={}
    h,b,j=(totals[k] for k in 'HBJ')
    for name in ('long','short'):
        gates['calls_'+name]=min(h['rep'],h['more_'+name])>=20 and b['any']<2
        gates['drift_'+name]=min(h['geom_'+name],b['stable'])>=20
        gates['persists_'+name]=gates['drift_'+name] and j['geom_'+name]>=20
    gates['candidate']=min(j['quiet'],j['recovery'],j['strict'])>=20 and not report['changes']['recovery_loss']
    assert report['gates']==gates and peak<1e-7 and pairs==1728
    print('PASS 1152 input hashes, 1728 overlaps, 6912 decisions, 1728 squares, 144 summaries,',
          'magnitude',high,'centroid',peak,'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
