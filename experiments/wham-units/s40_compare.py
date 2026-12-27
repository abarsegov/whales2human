"""Joint post-lock analysis. No fitting, changes to peak masks, or transfer rescue."""
from pathlib import Path
import csv, sys, json, time
import numpy as np
from threadpoolctl import threadpool_limits

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s40_lock import check, POLICIES, sha
DIRS=[ROOT/('s40-'+s) for s in POLICIES]
sys.path.insert(0,str(DIRS[0]))
from s40_source import latent, VIEWS, CASES
POS=CASES[:4]
ARMS=('H-G','HR-G','D-G','P','Oracle')
BANDS=('weak','strong','all')
PATHS=('HH','HP','PH','PP')


def read(folder,name):
    with (folder/('s40-'+name+'.csv')).open('r',encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))


def write(name,rows):
    p=ROOT/('s40-'+name+'.csv')
    if not p.exists():
        with p.open('x',encoding='utf8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=tuple(rows[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    assert read(ROOT,name)==[{k:str(v) for k,v in r.items()} for r in rows]


def paired(a,b):
    return dict(projected=int(a.sum()),intact=int(b.sum()),both=int((a&b).sum()),
                lost=int((a&~b).sum()),gained=int((~a&b).sum()),neither=int((~a&~b).sum()),
                lost_ids=' '.join(map(str,np.flatnonzero(a&~b))),
                gained_ids=' '.join(map(str,np.flatnonzero(~a&b))))


def decisions(path):
    ledger=json.loads((path/'s40-ledger.json').read_text())
    assert ledger['forecast_lock']==sha(path/'s40-forecast-lock.json')
    assert all(sha(path/f)==s for f,s in ledger['outputs'].items())
    results=read(path,'results')
    cross=read(path,'prefix-views')
    assert len(results)==4080 and len(cross)==1536
    scored={}
    for c in CASES:
        for arm in ARMS:
            subset=[r for r in results if r['case']==c and r['arm']==arm]
            subset.sort(key=lambda r:(int(r['draw']),r['view']))
            views=('O',) if arm=='Oracle' else VIEWS
            assert [(int(r['draw']),r['view']) for r in subset]==[(d,v) for d in range(24) for v in views]
            key='detected' if c in POS else 'transfer'
            flags=np.array([int(r[key]) for r in subset],bool).reshape(24,-1)
            scored[c,arm]=flags.all(1) if c in POS else flags.any(1)
    for row in read(path,'gates'):
        for c in CASES:
            assert scored[c,row['arm']].sum()==int(row[c])
    for c in POS:
        for arm in PATHS:
            subset=[r for r in cross if r['case']==c and r['path']==arm]
            subset.sort(key=lambda r:(int(r['draw']),r['view']))
            assert [(int(r['draw']),r['view']) for r in subset]==[(d,v) for d in range(24) for v in VIEWS]
            flags=np.array([int(r['prefix_fit']) for r in subset],bool).reshape(24,-1)
            scored[c,arm]=flags.all(1)
    for row in read(path,'prefix-summary'):
        assert scored[row['case'],row['path']].sum()==int(row['correct_draws'])
    return scored


def panels():
    arrays=[decisions(p) for p in DIRS]
    assert sha(DIRS[0]/'s40-truth.csv')==sha(DIRS[1]/'s40-truth.csv')
    for tab,cases,arms in [('transfers',CASES,ARMS),('prefix',POS,PATHS)]:
        write(tab,[dict(case=c,arm=a,**paired(*(x[c,a] for x in arrays))) for c in cases for a in arms])
    rivals=[]
    for mode,s,path in zip(POLICIES,arrays,DIRS):
        for c in POS:
            for left,right in [('H-G','P'),('PH','HP')]:
                pair=paired(s[c,left],s[c,right])
                rivals.append(dict(policy=mode,case=c,left=left,right=right,left_only=pair['lost'],
                                   right_only=pair['gained'],both=pair['both'],neither=pair['neither']))
        gates={r['arm']:int(r['overall']) for r in read(path,'gates')}
        direct=gates['P'] and all(s[c,'P'].sum()>s[c,'H-G'].sum() for c in POS[1:])
        swap=all(s[c,'HP'].sum()>s[c,'PH'].sum() for c in POS[1:])
        print(mode,'primary',bool(gates['H-G']),'direct advantage',bool(direct),'sign crossover',swap)
    write('rivals',rivals)


def load(path):
    with np.load(path/'s40-tracks.npz',allow_pickle=False) as z:
        assert tuple(z['arms'])==ARMS[:4]
        keys=list(zip(z['draw'],z['case'],z['view']))
        return keys,z['ticks'],z['pred'],z['keep'].astype(bool)


def fixed_frames():
    a,b=map(load,DIRS)
    assert a[0]==b[0] and np.array_equal(a[1],b[1])
    assert len(set(a[0]))==len(a[0])==960
    totals={(case,arm,band):np.zeros((24,4),int) for case in POS for arm in ('H-G','P') for band in BANDS}
    truth=[latent(i) for i in range(24)]
    for i,(d,c,v) in enumerate(a[0]):
        if c not in POS:
            continue
        centers,_,_,contrasts=truth[d]
        valid=(centers>=32000)&(centers<160000)
        ref=centers[valid]*88200
        z=contrasts[c][valid]
        peaks=np.flatnonzero(a[3][i,0])
        times=a[1][VIEWS.index(v),peaks]
        # Nearest center is unique under the fixed minimum spacing.
        dist=np.abs(times[:,None]-ref[None,:])
        cols=np.argmin(dist,axis=1)
        chosen=dist[np.arange(len(peaks)),cols]<=1536*16000
        cols=cols[chosen]
        peaks=peaks[chosen]
        assert len(cols)==len(set(cols))
        for arm in ('H-G','P'):
            err=[(t[2][i,ARMS.index(arm),peaks,1]>=0)!=(z[cols]>=0) for t in (a,b)]
            weak=np.abs(z[cols])<.30
            category=err[0].astype(int)*2+err[1].astype(int)
            for band,filt in zip(BANDS,(weak,~weak,np.ones_like(weak,bool))):
                totals[c,arm,band][d]+=np.bincount(category[filt],minlength=4)
    rows=[]
    for (case,arm,band),n in totals.items():
        correct,new,better,both=n.sum(0)
        delta=n[:,1]-n[:,2]
        rows.append(dict(case=case,arm=arm,band=band,marks=n.sum(),wrong_both=both,
                         new_wrong=new,new_correct=better,correct_both=correct,
                         changed_draws=np.sum((n[:,1]+n[:,2])>0),
                         more_draws=np.sum(delta>0),equal_draws=np.sum(delta==0),fewer_draws=np.sum(delta<0)))
    ref_counts={(r['case'],r['path']):r for r in read(DIRS[0],'prefix-summary')}
    for row in rows:
        c=row['case']
        path='HH' if row['arm']=='H-G' else 'HP'
        prefix='' if row['band']=='all' else row['band']+'_'
        ref=ref_counts[c,path]
        assert int(ref[prefix+'matched'])==row['marks']
        assert int(ref[prefix+'wrong'])==row['wrong_both']+row['new_correct']
    write('fixed',rows)
    background=[]
    for name,t,p in zip(POLICIES,(a,b),DIRS):
        rows=read(p,'results')
        for j,arm in enumerate(ARMS[:4]):
            peaks=[int(t[3][i,j].sum()) for i,k in enumerate(t[0]) if k[1]=='Noise']
            rr=[r for r in rows if r['case']=='Noise' and r['arm']==arm]
            assert len(peaks)==len(rr)==96
            assert sum(peaks)==sum(int(r['L']) for r in rr)
            def calls(key):
                return len({r['draw'] for r in rr if int(r[key])})
            background.append(dict(policy=name,arm=arm,peaks=sum(peaks),nonempty_views=np.count_nonzero(peaks),
                                   prefix_draws=calls('call'),transfer_draws=calls('transfer')))
    write('noise',background)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    start=time.process_time()
    with threadpool_limits(limits=1):
        check()
        panels()
        fixed_frames()
    print('PASS paired counts and fixed-frame sign transitions. CPU',round(time.process_time()-start,3))
