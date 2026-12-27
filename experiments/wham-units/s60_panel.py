"""Peleng S60. Exact synthetic clocks only. No model, audio or held-out data."""
from pathlib import Path
import json,sys,hashlib,io,csv,math,time
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s60_support import support

BASE=('Binary','PhaseBits','Uniform','Oscillator','Permuted','OnGrid','Ambiguous','Shuffle','Noise')
MORE=('Osc8','Grid8','Osc16','Grid16')
CASES=BASE+MORE
SMOOTH=('Oscillator','OnGrid')+MORE
RADII=(0,16,48,96)
DEN=88200


def dump(o):
    return json.dumps(o,separators=(',',':'),allow_nan=False,sort_keys=True)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def code(p):
    return digest(p.read_text(encoding='utf8').encode())


def path(name):
    return ROOT/('s60-'+name)


def reader(name):
    return json.loads(path(name).read_bytes())


def rows(name):
    return [json.loads(line) for line in path(name+'.jsonl').read_bytes().splitlines()]


def filehash(name):
    return digest(path(name).read_bytes())


def write(name,data,check):
    if name.endswith('.jsonl'):
        raw=''.join(dump(z)+'\n' for z in data)
    elif name.endswith('.csv'):
        f=io.StringIO(newline='')
        writer=csv.DictWriter(f,list(data[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)
        raw=f.getvalue()
    else:
        raw=json.dumps(data,indent=2,allow_nan=False,sort_keys=True)+'\n'
    content=raw.encode()
    if check:
        assert path(name).read_bytes()==content,name
    else:
        with path(name).open('xb') as fd:
            fd.write(content)
    return digest(content)


def scripts():
    return {p.name:code(p) for p in sorted(ROOT.glob('s60_*.py')) if p.name!='s60_package.py'}


def seed(d,k):
    return np.random.default_rng([26122760,d,k])


def signature(times):
    return digest(np.asarray(times,dtype='<i8').tobytes())


def panel(d):
    from s59_source import schedule
    from types import FunctionType
    # Reuse the exact source body with one local replacement of the seed factory.
    source=FunctionType(schedule.__code__,dict(schedule.__globals__,rng=seed))
    times,offset,labels,fallback=source(d)
    L=int(times[0,offset+2]-times[0,offset])
    results={c:row.tolist() for c,row in zip(BASE[:8],times)}
    results['Noise']=[]
    g=seed(d,3)
    h=int(g.integers(2,6))
    phase=float(g.random())
    off=h+float(g.choice([-1,1]))*float(g.uniform(.10,.49))
    for c,freq,gain in zip(SMOOTH,(off,h)*3,(4,4,8,8,16,16)):
        y=np.tanh(gain*np.sin(2*np.pi*(freq*np.arange(14)/14+phase)))
        p=np.rint(L*(.5+y*(.14/np.sqrt(np.mean(y*y))))).astype(np.int64)
        a=times[0].copy()
        a[offset+1:offset+29:2]=a[offset:offset+28:2]+p
        if c in results:
            assert a.tolist()==results[c]
        results[c]=a.tolist()
    entries=[]
    for i,c in enumerate(CASES):
        s=results[c]
        assert all(x<y for x,y in zip(s,s[1:]))
        t=dict(draw=d,case=c,offset=(-1 if c in ('Shuffle','Noise') else offset),
               labels=(labels[i] if i<2 else []))
        entries.append((s,t))
    same=[u+'='+v for i,u in enumerate(SMOOTH) for v in SMOOTH[i+1:] if results[u]==results[v]]
    return entries,signature(times),same,fallback


def prior():
    import s56_source,s57_events,s59_source
    seen=set()
    for source,n in ((s56_source,24),(s57_events,384),(s59_source,24)):
        seen.update(signature(source.schedule(i)[0]) for i in range(n))
    assert len(seen)==432
    return seen


def generate(check):
    assert code(ROOT/'s59_source.py')=='dccb3bfafc10e0ba274e14d71f7258a2d82c3e1fe33ca09815dc4112d90d0c95'
    seen=prior()
    order=seed(512,60).permutation(6656).reshape(512,13).tolist()
    events=[None]*6656
    truth=[None]*6656
    same=[]
    fall=[]
    for d in range(512):
        entries,fp,within,extra=panel(d)
        assert fp not in seen
        seen.add(fp)
        same.extend([d,x] for x in within)
        fall.extend([d,x] for x in extra)
        for row,(s,t) in zip(order[d],entries):
            assert events[row] is None
            events[row]=dict(row=row,samples=s)
            truth[row]=dict(row=row,**t)
    assert None not in events and len(seen)==944
    # Equality counts and truth stay separate from anonymous event inputs.
    meta=write('source.json',dict(coincident=same,fallback=fall),check)
    he=write('events.jsonl',events,check)
    ht=write('truth.jsonl',truth,check)
    seal=dict(events=he,truth=ht,meta=meta,prior=432,code=scripts())
    print('PASS 512 draws, 6656 clocks',write('seal.json',seal,check))


def call(s):
    from s56_predict import timing
    w=timing(np.asarray(s,dtype=np.int64)*DEN)
    phase,n=int(w['phase']),int(w['n'])
    gate=0
    if w['fcall']:
        gaps=np.diff(s)[phase:phase+2*n].reshape(n,2)
        totals=gaps.sum(axis=1)
        if np.all(totals==totals[0]) and totals[0]%2==0:
            gate=int(support(totals[0],gaps[:,0],0)[0]=='yes')
    return dict(phase=phase,n=n,labels=w['labels'],period=int(w['period']),call=int(w['fcall']),
                flat=int(w['flat']),score=float(w['fs']),gate=gate)


def predict(check):
    assert code(ROOT/'s56_predict.py')=='4b64153f61b75f72c6935df859422de4a33aa78d027646a501be2bb449dd5a37'
    seal=reader('seal.json')
    assert seal['events']==filehash('events.jsonl') and seal['code']==scripts()
    data=rows('events')
    assert len(data)==6656 and all(set(z)=={'row','samples'} and z['row']==i for i,z in enumerate(data))
    p=[dict(row=i,**call(e['samples'])) for i,e in enumerate(data)]
    lock=dict(seal=filehash('seal.json'),predictions=write('predictions.jsonl',p,check))
    print('PASS 6656 blind predictions',write('locked.json',lock,check))

def evaluate(e,t,p):
    s=e['samples']
    c=t['case']
    ok=-1 if c=='Permuted' else 1-p['call']
    if c in CASES[:2]:
        ok=0
        if p['call']:
            n=p['n']
            correct=0
            seen=set()
            for i in range(n):
                h=p['phase']+2*i
                for j in range(14):
                    k=t['offset']+2*j
                    if all(abs(s[h+u]-s[k+u])<=560 for u in range(3)):
                        assert j not in seen
                        seen.add(j)
                        correct+=int(p['labels'][i]==t['labels'][j])
            ok=int(40*correct>=17*(14+n))
    gok=(ok*p['gate'] if c in CASES[:2] else -1 if c=='Permuted' else 1-p['gate'])
    record=dict(row=e['row'],draw=t['draw'],case=c,call=p['call'],gate=p['gate'],ok=ok,gok=gok,
                period=p['period'],flat=p['flat'],score=p['score'])
    offset=t['offset']
    outcomes=[]
    if offset>=0:
        q=np.diff(s)[offset:offset+28].reshape(14,2)
        L=int(q[0].sum())
        assert np.all(q.sum(axis=1)==L)
        for r in RADII:
            result,raw=support(L,q[:,0],r)
            assert (raw is not None)==(result=='yes')
            outcomes.append(result)
        assert outcomes==sorted(outcomes,key=('no','edge','yes').index)
        if c in ('Binary','PhaseBits','Ambiguous'):
            assert outcomes[0]=='yes'
    else:
        outcomes=['na']*4
    record.update({'r'+str(r):val for r,val in zip(RADII,outcomes)})
    return record


def aggregate(table):
    by={(q['draw'],q['case']):q for q in table}
    assert len(table)==len(by)==6656
    all_cases={}
    for c in CASES:
        data=[by[d,c] for d in range(512)]
        basic={k:sum(q[k] for q in data) for k in ('call','gate','ok','gok') if k not in ('ok','gok') or c!='Permuted'}
        if c not in ('Shuffle','Noise'):
            for r in RADII:
                basic['r'+str(r)]={v:sum(q['r'+str(r)]==v for q in data) for v in ('yes','edge','no')}
        if c in SMOOTH:
            for key in ('call','gate'):
                basic[key+'_support']={v:sum(q[key] for q in data if q['r0']==v) for v in ('yes','edge','no')}
        all_cases[c]=basic
    scores=[]
    base=('Binary','PhaseBits','Uniform','Oscillator','OnGrid','Shuffle','Noise')
    for d in range(512):
        g={k:by[d,k] for k in CASES}
        rec={'draw':d}
        for name,k in [('raw','ok'),('restricted','gok')]:
            rec[name+'_base']=int(all(g[c][k] for c in base))
            rec[name+'_stress']=int(all(g[c][k] for c in base+MORE))
            rec[name+'_safe']=g['Ambiguous'][k]
        x,y=g['Oscillator'],g['Permuted']
        rec['paired']=int(x['period'] and y['period'] and x['score']-y['score']>=.10)
        rec['lost']=sum(g[c]['ok']>g[c]['gok'] for c in CASES[:2])
        scores.append(rec)
    totals={k:sum(p[k] for p in scores) for k in scores[0] if k!='draw'}
    limits=dict(base=totals['restricted_base']>=427,stress=totals['restricted_stress']>=427,
                paired=totals['paired']>=427,safe=totals['restricted_safe']==512,
                preserved=totals['lost']==0,control=all(all_cases[c]['gate']<=25 for c in SMOOTH))
    return scores,dict(totals=totals,limits=limits,advance=all(limits.values()),cases=all_cases)


def score(check):
    pin=reader('locked.json')
    assert pin['predictions']==filehash('predictions.jsonl') and pin['seal']==filehash('seal.json')
    seal=reader('seal.json')
    assert seal['code']==scripts() and seal['meta']==filehash('source.json')
    assert seal['events']==filehash('events.jsonl') and seal['truth']==filehash('truth.jsonl')
    e,t,p=map(rows,('events','truth','predictions'))
    assert len(e)==len(t)==len(p)==6656
    data=[]
    for i,(x,y,z) in enumerate(zip(e,t,p)):
        assert i==x['row']==y['row']==z['row']
        data.append(evaluate(x,y,z))
    scores,out=aggregate(data)
    meta=reader('source.json')
    out['equal_pairs']=len(meta['coincident'])
    out['draws_with_equal_pairs']=len(set(d for d,_ in meta['coincident']))
    out['fallback']=meta['fallback']
    out['witnesses']=sum(q['r'+str(r)]=='yes' for q in data for r in RADII)
    summary=[]
    for c in CASES:
        u=out['cases'][c]
        summary.append(dict(case=c,**{k:u.get(k,'na') for k in ('call','gate','ok','gok')},
                         **{k+'_'+w:u[k][w] if k in u else 'na'
                            for k in ('r0','r16','r48','r96','call_support','gate_support')
                            for w in ('yes','edge','no')}))
    files={n:write(n,v,check) for n,v in [('records.csv',data),('draws.csv',scores),
           ('summary.csv',summary),('results.json',out)]}
    ledger=dict(files=files,lock=filehash('locked.json'))
    print('PASS S60 decisions',write('ledger.json',ledger,check))


def toy():
    from s57_clock import decision,recovery
    from s60_box import classify
    from s60_recount import trajectory
    assert code(ROOT/'s59_source.py')=='dccb3bfafc10e0ba274e14d71f7258a2d82c3e1fe33ca09815dc4112d90d0c95'
    assert code(ROOT/'s56_predict.py')=='4b64153f61b75f72c6935df859422de4a33aa78d027646a501be2bb449dd5a37'
    z,fp,_,_=panel(512)
    assert fp not in prior()
    for i,(s,t) in enumerate(z):
        e=dict(row=i,samples=s)
        p=call(s)
        rec=evaluate(e,t,p)
        tick=tuple(x*DEN for x in s)
        phase,n,labels,per,fc,flat,fs=decision(tick)
        assert (phase,n,list(labels),per,fc,flat)==tuple(p[k] for k in ('phase','n','labels','period','call','flat'))
        assert abs(p['score']-fs)<1.e-8
        if i<2:
            assert recovery(dict(**e,**t),tick,phase,n,labels,fc)==rec['ok']
        offset=t['offset']
        c=t['case']
        if offset>=0:
            L=s[offset+2]-s[offset]
            q=[s[k+1]-s[k] for k in range(offset,offset+28,2)]
            if c in SMOOTH:
                assert q==trajectory(512,L,4 if i<9 else 8 if i<11 else 16,c in ('OnGrid','Grid8','Grid16'))
            for r in RADII:
                assert classify(L,q,r)==rec['r'+str(r)]
    print('PASS engineering draw 512, clocks, geometry, position witnesses and decisions')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions are required')
    from threadpoolctl import threadpool_limits
    start=time.process_time()
    assert sys.argv[1:] in (['--toy'],['--check'],['generate'],['predict'],['score'])
    with threadpool_limits(limits=1):
        if sys.argv[1]=='--toy':
            toy()
        elif sys.argv[1]=='--check':
            for action in (generate,predict,score):
                action(True)
        else:
            dict(generate=generate,predict=predict,score=score)[sys.argv[1]](False)
    print('CPU seconds',round(time.process_time()-start,3))
