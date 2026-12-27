"""S46. Rebuild signed decisions and summary rows independently, with toy challenges."""
from pathlib import Path
import sys,csv,json,math,statistics as st
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s46_score import analyze,sha,LEDGER,load,SEAL

CONDITIONS=('Solo','Fast','Base','Slow','Irregular')
PERIOD={'Fast':4,'Base':7,'Slow':10}


def toy():
    rng=np.random.default_rng(45)
    x=rng.normal(0,.02,(24,5,2,6,20))
    x[:,:,:,4:,5]+=5.
    x[:,:,:,0,12]+=5.
    _,y=analyze(x)
    assert y['counts']==dict(localization=24,fixed=24,following=0,stable=24)
    for c,lag in enumerate((4,7,10),1):
        x[:,c,:,0,12]-=5.
        x[:,c,:,0,lag+5]+=5.
    _,y=analyze(x)
    assert y['counts']==dict(localization=24,fixed=0,following=24,stable=0)
    x[:5,3,1,0,3]+=10.
    _,y=analyze(x)
    assert y['counts']['following']==19 and not y['gates']['following']
    x[:5,1,0,5,0]+=11.
    _,y=analyze(x)
    assert y['counts']['localization']==19 and not any(y['gates'].values())
    print('PASS manufactured fixed delay, following, receiver disagreement and control failure')


def read(name):
    with (ROOT/('s46-'+name+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def close(x,y):
    assert math.isclose(float(x),float(y),abs_tol=1e-10,rel_tol=1e-9),(x,y)


def check():
    meta=json.loads(LEDGER.read_text())
    assert sha(SEAL)==meta['seal'] and len(meta['files'])==7
    assert all(sha(ROOT/k)==h for k,h in meta['files'].items())
    load()
    peaks={(int(r['draw']),r['context'],r['view'],r['axis']):r for r in read('peaks')}
    profile={(int(r['draw']),r['context'],r['view'],r['axis'],int(r['lag'])):float(r['delta']) for r in read('profiles')}
    def peak(d,c,v,key):
        return peaks[d,c,v,key]
    def hit(d,c,v,key,k):
        q=peak(d,c,v,key)
        return abs(int(q['peak'])-k)<=1 and float(q['prominence'])>=3.
    decisions={}
    for d in range(24):
        control=all(hit(d,c,v,a,0) for v in 'BE' for a in 'AH' for c in CONDITIONS)
        fixed=all(hit(d,c,v,'C',7) for v in 'BE' for c in CONDITIONS)
        follow=all(hit(d,c,v,'C',k) for v in 'BE' for c,k in PERIOD.items())
        stable=all(float(peak(d,c,v,'C')['difference'])<=.30 for c in CONDITIONS[1:] for v in 'BE')
        decisions[d]=dict(localization=control,fixed=fixed,following=follow,stable=stable)
    test=read('draws')
    assert len(test)==24 and set(int(r['draw']) for r in test)==set(range(24))
    for row in test:
        assert all(int(row[k])==v for k,v in decisions[int(row['draw'])].items())
    result=meta['results']
    totals={k:sum(test[k] for test in decisions.values()) for k in decisions[0]}
    assert result['counts']==totals and result['gates']=={k:n>=20 and totals['localization']>=20 for k,n in totals.items()}
    curves=read('curves')
    assert len(curves)==len(set((r['context'],r['axis'],r['view'],r['lag']) for r in curves))==1200
    for r in curves:
        values=[profile[d,r['context'],r['view'],r['axis'],int(r['lag'])] for d in range(24)]
        close(r['delta'],st.median(values))
    summary=read('summary')
    assert len(set((r['context'],r['axis']) for r in summary))==len(summary)==30
    for row in summary:
        c,a=row['context'],row['axis']
        for v in 'BE':
            close(row[v],st.median(int(peak(d,c,v,a)['peak']) for d in range(24)))
        for name,k in [('zero',0),('seven',7)]+([('interval',PERIOD[c])] if c in PERIOD else []):
            assert int(row[name])==sum(all(hit(d,c,v,a,k) for v in 'BE') for d in range(24))
        diffs=[max(float(peak(d,c,v,a)['difference']) for v in 'BE') for d in range(24)]
        close(row['max_difference'],st.median(diffs))
        assert int(row['stable'])==sum(x<=.30 for x in diffs)
        for k in [0,7]:
            close(row['height'+str(k)],st.median(st.mean(profile[d,c,v,a,k] for v in 'BE') for d in range(24)))
        vals=[]
        for d in range(24):
            x,y=[[profile[d,c,v,a,k] for k in range(-5,15)] for v in 'BE']
            vals.append(st.correlation(x,y))
        close(row['similarity'],st.median(vals))
    for model in ['L3','L12','Q3']:
        passed=[int(r['passed']) for r in read('transfer') if r['model']==model]
        assert len(passed)==5 and bool(min(passed))==result['transfer'][model]
    print('PASS 24 draw gates, 1200 medians, 30 summary rows and three transfer rules')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    toy()
    if sys.argv[1:]!=['--toy']:
        assert not sys.argv[1:]
        check()
