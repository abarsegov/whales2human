"""S131 independent verification of measured scalar projections, ranks and comparisons."""
from pathlib import Path
from bisect import bisect_left,bisect_right
from itertools import combinations
from collections import Counter
import sys,time
import numpy as np
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
import s112_verify as old
from s130_verify import ORDER,EDGES,summarize,accuracy,compare


def array(file):
    return np.load(P/file,allow_pickle=False)


def validate(raw,ticks):
    prior=old.read('s112-lock.json')['fit']['U']
    fit=old.read('s122-fit.json')
    axes=array('s122-axes.npy')
    with array('s112-blind.npz') as p:
        u=p['axisU']
    with array('s131-events.npz') as events:
        worst=0.
        for i in range(288):
            def bank(name):
                return events[str(i)+'_'+name]
            for a,det in enumerate(('wh','ac')):
                t=ticks[i,a]
                assert np.array_equal(t[t>=0],bank(det))
            for j in range(5):
                if j in (0,1,3):
                    family,tag=(4,'D') if j==3 else (0,'H')
                    q=np.hstack([bank(tag+s)/f for s,f in zip(['','S'],fit[family]['scales'])])
                    value=np.einsum('ij,j->i',q,axes[family,int(j!=0),:q.shape[1]])
                elif j==2:
                    value=np.einsum('ij,j->i',bank('U'),u)/prior['scales'][0]
                else:
                    value=bank('T')[:,0]
                n=len(value)
                error=float(np.max(abs(value-raw[j,i,:n]),initial=0.))
                assert error<=1e-7 and np.isnan(raw[j,i,n:]).all()
                worst=max(error,worst)
    return worst


def rebuild(raw,times):
    with array('s112-blind.npz') as ref:
        selection=np.flatnonzero(ref['keep102'])
    tr1=array('s122-raw.npy')
    tr2=array('s121-raw.npy')
    full=array('s131-ranks.npy')
    values={}
    for j,(label,vec) in enumerate(zip('HVUDT',(tr1[0],tr1[1],tr2[3],tr1[5],tr2[4]))):
        ref=sorted(vec[selection].flatten().tolist())
        assert len(ref)==23040
        recovered=np.zeros_like(full[j])
        for i in range(288):
            n=sum(times[i,int(label in 'UT')]>=0)
            assert np.isfinite(raw[j,i,:n]).all() and np.isnan(raw[j,i,n:]).all()
            for k,z in enumerate(raw[j,i,:n]):
                recovered[i,k]=bisect_left(ref,z)+bisect_right(ref,z)-23040
        assert np.array_equal(full[j],recovered)
        values[label]=recovered
    return values


def check_panel(keyname,x,loc,rank,support,record,results):
    decisions=[]
    for k,upper in enumerate(EDGES):
        histories={s:{} for s in ORDER}
        raw=paired=paircount=ties=recordings=0
        used=set()
        for j,values in enumerate(x):
            d,r=divmod(j,2)
            members=sorted((abs(y),i) for i,y in enumerate(values)
                            if bisect_left(EDGES,abs(y))==k)
            raw+=len(members)
            pairs=[]
            for (a,i),(b,l) in combinations(members,2):
                if values[i]*values[l]<0:
                    continue
                if a==b:
                    ties+=1
                else:
                    assert a<b
                    pairs.append((l,i))
            if not pairs:
                continue
            used.add(d)
            recordings+=1
            paired+=len(set(i for ab in pairs for i in ab))
            paircount+=len(pairs)
            for name in ORDER:
                calls=Counter()
                for large,small in pairs:
                    label=''
                    for pl in loc[j]:
                        def get(i):
                            if name=='Q':
                                return (k+1)*int(np.sign(values[i]))
                            if name=='Y':
                                return abs(values[i])
                            if name=='R':
                                return -int(rank['H'][pl,(i+15)%30])
                            value=int(rank[name][pl,i])
                            if name=='H':
                                return -value
                            return value if name=='T' else abs(value)
                        label+=compare(get(large),get(small))
                    calls[label]+=1
                if name in 'YQ':
                    assert calls['cc' if name=='Y' else 'tt']==len(pairs)
                old.verify(next(record),panel=keyname,upper_us=upper,method=name,draw=d,record=r,
                           **{a+b:calls[a+b] for a in 'ctw' for b in 'ctw'})
                histories[name].setdefault(d,[]).append(accuracy(calls))
        pre=len(used&set(range(12)))
        post=len(used)-pre
        eligible=len(used)>=16 and pre>=6 and post>=6
        old.verify(next(support),panel=keyname,upper_us=upper,events=raw,paired=paired,pairs=paircount,excluded=ties,
                   records=recordings,draws=len(used),early=pre,late=post,eligible=int(eligible))
        yes={}
        rev={}
        for name,hist in histories.items():
            win,p,a,fields=summarize(hist,1)
            lose,q,b,_=summarize(hist,-1)
            yes[name]=eligible and a and p<=.005
            rev[name]=eligible and b and q<=.005
            old.verify(next(results),panel=keyname,upper_us=upper,method=name,draws=len(used),wins=win,reverse=lose,
                       p=p,reverse_p=q,forward_rule=int(yes[name]),reverse_rule=int(rev[name]),**fields)
        assert not eligible or yes['Y']
        assert not (yes['Q'] or rev['Q'])
        alarm=any(yes[key] or rev[key] for key in ('R','T'))
        outcome='passed' if yes['H'] else 'failed'
        if alarm:
            outcome='control_stop'
        if not eligible:
            outcome='unsupported'
        decisions.append(dict(upper_us=upper,primary=outcome))
    return decisions


def main(compact):
    seal=old.read('s131-seal.json')
    lock=old.read('s131-lock.json')
    ledger=old.read('s131-ledger.json')
    assert old.sha('s131-seal.json')==lock['seal']
    assert old.sha('s131-truth.json')==seal['truth']
    assert old.sha('s131-lock.json')==ledger['lock']
    assert old.sha('s131-observations.npz')==lock['observations']
    assert old.sha('s131-ranks.npy')==lock['ranks']
    assert all(old.sha(k)==v for k,v in {**ledger['outputs'],**lock['code']}.items())
    with array('s131-observations.npz') as z:
        raw,times=z['raw'],z['times']
    error='compact' if compact else validate(raw,times)
    values=rebuild(raw,times)
    truth=old.read('s131-truth.json')
    ids=np.random.Generator(np.random.PCG64((261231131,24,91))).permutation(288).reshape(24,3,2,2)
    assert ids.tolist()==truth['index']
    rows=old.get('s131-detectors.csv')
    by_key={(int(t['slot']),t['detector']):t for t in rows}
    assert len(rows)==len(by_key)==576
    ok=True
    for draw,group in enumerate(ids):
        for r in [0,1]:
            target=np.array(truth['settings'][draw][r]['samples'])*88200
            for c in range(3):
                pair=group[c,:,r]
                detectors=[list(t[t!=-1]) for i in pair for t in times[i]]
                n=len(detectors[0])
                keep=n>=10 and all(len(q)==n for q in detectors)
                keep=keep and all(max(q)-min(q)<=98784000 for q in zip(*detectors))
                ok=ok and keep==(c!=2)
                for j,t in enumerate(detectors):
                    i=int(pair[j//2])
                    det=['wh','ac'][j%2]
                    gap=int(max(abs(target-t))) if c<2 and len(t)==30 else None
                    if c!=2:
                        ok=ok and gap is not None and gap<=49392000
                    old.verify(by_key[i,det],panel='BIN'[c],draw=draw,record=r,slot=i,detector=det,
                               ms=(j//2)*30,count=len(t),eligible=int(keep),max_error_ticks=gap)
    panels={}
    if ok:
        tables=[iter(old.get('s131-'+name+'.csv')) for name in ('support','records','results')]
        for c,label in enumerate('BI'):
            x=np.array([r['delays'][c] for row in truth['settings'] for r in row])*1000
            places=ids[:,c].swapaxes(1,2).reshape(48,2)
            panels[label]=check_panel(label,x,places,values,*tables)
        assert all(next(t,None) is None for t in tables)
    assert old.read('s131-gates.json')==dict(eligible=ok,panels=panels,unit_claim=False,
        field_claim=False,outer_replication=ok and panels['I'][-1]['primary']=='passed')
    assert old.MAXERR<=1e-7
    print('PASS S131 independent, projections',error,'summary',old.MAXERR)


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    start=time.process_time()
    with threadpool_limits(1):
        main('--check' in sys.argv)
    print('CPU',round(time.process_time()-start,2))
