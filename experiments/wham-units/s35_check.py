"""S35 replay. NumPy + standard library, without model inference or SciPy."""
import csv,sys,math,time,json,hashlib
from collections import defaultdict,Counter
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s35_events_check import check_events,ARMS,VIEWS,DEN
from s34_check import select,tables,evaluate,peaks

TESTS='FF VV VF FV Low Other All'.split()
NAMES={'Triple':('Binary','Exact'),'Random':('Coin','IID')}


def read(name):
    with (ROOT/(name+'.csv')).open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))


def verify(row,**expectations):
    for col,y in expectations.items():
        if type(y)==float:
            assert abs(float(row[col])-y)<1e-9,(col,y,row)
        else:
            assert row[col]==str(y),(col,y,row)


def lists(events):
    seq=defaultdict(list)
    for r in events:
        seq[int(r['draw']),r['panel'],r['arm'],r['view'],r['base']].append(r)
    with np.load(ROOT/'s34-tracks.npz',allow_pickle=False) as z:
        ix={key:i for i,key in enumerate(zip(z['draw'],z['case'],z['view']))}
        ticks,score,mask=z['ticks'],z['pred'],z['keep']
        assert list(z['arms'])==list(ARMS) and len(ix)==864
    assert len(seq)==1536
    for (d,p,a,v,b),rows in seq.items():
        here,there=NAMES[p][::1 if b=='F' else -1]
        i,j,h=ix[d,here,v],ix[d,there,v],ARMS.index(a)
        t=ticks[VIEWS.index(v)]
        n=int(sum(t>=0))
        original=peaks(t[:n],score[i,0 if h==1 else h,:n,0])
        assert np.array_equal(mask[i,h,:n],original)
        indices=[int(r['frame']) for r in rows]
        assert indices==list(np.where(original)[0])
        for r,u in zip(rows,indices):
            verify(r,tick=int(t[u]),sign=1 if score[i,h,u,1]>=0 else -1,
                   other=1 if score[j,h,u,1]>=0 else -1)
    return seq


def corrected(rows,test):
    for r in rows:
        if test in ('FV','VF'):
            yield int(r['other'])
        elif int(r['event'])>=0 and (test=='All' or test==('Low' if float(r['magnitude'])<.30 else 'Other')):
            yield int(r['truth'])
        else:
            yield int(r['sign'])


def replay(seq,results):
    truth={(int(r['draw']),r['case']):r for r in read('s34-truth') if r['window']=='Full'}
    old={(int(r['draw']),r['case'],r['arm'],r['view']):r for r in read('s34-results')
         if r['window']=='Full' and r['rule']=='Conditional'}
    counter=tables(max(map(len,seq.values())))
    tested=set()
    for r in results:
        d,p,h,v,x=int(r['draw']),r['panel'],r['arm'],r['view'],r['test']
        assert x in TESTS and (d,p,h,v,x) not in tested
        tested.add((d,p,h,v,x))
        rows=seq[d,p,h,v,'F' if x in ('FF','FV') else 'V']
        times=[int(y['tick']) for y in rows]
        signs=list(corrected(rows,x))
        _,(name,k,a,q,n,e,b,call,paths,nums)=select(signs,counter)
        verify(r,rule=name,k=k,a=a,q=q,n=n,e=e,b=b,call=call,paths=paths,counts=nums)
        t=truth[d,NAMES[p][1]]
        target=([int(y)*DEN for y in t['samples'].split()],list(map(int,t['starts'].split())),int(t['k']))
        orient=int(t['q'])
        m,f1,best=evaluate(times,target,k,a)
        located=int(f1>=.90 and q==orient)
        hit=located*call
        state='control'
        if p=='Triple':
            levels=[0]
            for offset in range(3):
                if evaluate(times,target,3,offset)[1]<.9:
                    continue
                levels.append(1)
                ys=[math.prod(signs[z:z+3]) for z in range(offset,len(signs)-2,3)]
                if (1 if ys.count(1)>=ys.count(-1) else -1)!=orient:
                    continue
                levels.append(2)
                if int(nums.split()[offset+2])<=paths//180:
                    levels.append(3+hit)
            state=['timing','orientation','evidence','competition','hit'][max(levels)]
            assert hit==int(state=='hit')
        verify(r,state=state,matches=m,f1=f1,best=best,timing=int(best>=.90),located=located,detected=hit)
        if x in ('FF','VV'):
            ref=old[d,NAMES[p][int(x=='VV')],h,v]
            for col in ref:
                if col not in ('case','window'):
                    verify(r,**{col:float(ref[col]) if col in ('f1','best','b') else ref[col]})
    assert len(tested)==5376


def totals(results,events,bands,parity):
    def index(rows,cols):
        groups=defaultdict(list)
        for r in rows:
            groups[tuple(r[c] for c in cols.split())].append(r)
        return groups
    def total(records,col):
        return sum(int(x[col]) for x in records)
    by_test=index(results,'arm panel test')
    assert len(by_test)==56
    for r in read('s35-summary'):
        rows=by_test.pop((r['arm'],r['panel'],r['test']))
        assert len(rows)==96
        for col in ['timing','located','detected','call']:
            draws=Counter(y['draw'] for y in rows if int(y[col]))
            n=total(rows,col)
            assert n==int(r['v_'+col])
            if col=='call':
                verify(r,any_call=len(draws))
            else:
                assert int(r[col])==list(draws.values()).count(4)
        for state in ('timing','orientation','evidence','competition','hit'):
            assert int(r['s_'+state])==sum(y['state']==state for y in rows)
    assert not by_test
    bands_by_key=index(bands,'arm panel base')
    extra=Counter((r['arm'],r['panel'],r['base']) for r in events if int(r['event'])==-1)
    seen=set()
    for r in read('s35-errors'):
        key=r['arm'],r['panel'],r['base']
        band=r['band']
        assert (key,band) not in seen and band in ('Low','Mid','High','Total')
        seen.add((key,band))
        rows=[y for y in bands_by_key[key] if band in ('Total',y['band'])]
        assert len(rows)==(288 if band=='Total' else 96)
        v={c:total(rows,c) for c in ('errors','total','matched')}
        more=''
        if band=='Low' and key[-1]=='V':
            agg=[]
            for base in ('F','V'):
                ds=bands_by_key[key[:2]+(base,)]
                agg.append([sum(int(y['errors']) for y in ds if int(y['draw'])==d and y['band']=='Low')
                            for d in range(24)])
            more=sum(b>a for a,b in zip(*agg))
        verify(r,**v,missed=v['total']-v['matched'],more_draws=more,extra=extra[key] if band=='Total' else '')
    assert len(seen)==64
    par=index(parity,'arm')
    for r in read('s35-products'):
        rows=par.pop((r['arm'],))
        verify(r,**{c:total(rows,c) for c in rows[0] if c not in ('arm','draw','view','expected')})
        residuals=[sum(float(y['expected'])-int(y['low_wrong']) for y in ds)
                   for ds in index(rows,'draw').values()]
        assert len(residuals)==24 and all(abs(d)>1e-9 or d==0 for d in residuals)
        verify(r,expected=math.fsum(float(y['expected']) for y in rows),beats=sum(d>0 for d in residuals))
    assert not par


def main():
    if not __debug__:
        raise RuntimeError('Checks need Python assertions')
    start=time.process_time()
    ledger=json.loads((ROOT/'s35-ledger.json').read_text())
    for category in ('inputs','code','outputs'):
        for name,digest in ledger[category].items():
            path=ROOT/name
            data=path.read_text('utf8').encode() if category=='code' else path.read_bytes()
            assert hashlib.sha256(data).hexdigest()==digest,name
    events,parity,bands,results=[read('s35-'+k) for k in ('events','parity','bands','results')]
    assert len(events)==ledger['events'] and len(results)==ledger['decisions']
    assert check_events(events,parity,bands)
    seq=lists(events)
    print('Verified frame picks, signs, band totals and parity on',len(events),'peaks',flush=True)
    replay(seq,results)
    totals(results,events,bands,parity)
    cpu=time.process_time()-start
    assert ledger['cpu']+cpu<1800
    print('PASS 5376 decisions, states, original rows and totals. CPU',round(cpu,3))


if __name__=='__main__':
    main()
