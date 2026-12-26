"""S36. Independently replay sealed choices, their event and group matches, and both gates."""
from pathlib import Path
import sys,time,json
from hashlib import sha256
import numpy as np

if not __debug__:
    raise RuntimeError('Run without optimization')
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s34_check import read,close,select,peaks,tables,evaluate,ARMS,VIEWS,DEN,TOL
from s36_replay import source
CASES=('Binary','M0','M1','M2','R0','R1','R2','Drift','Wave','Noise')


def archive(results,raw,pred,keep,tracks):
    def sha(name):
        return sha256((ROOT/name).read_bytes()).hexdigest()
    def meta(name):
        return json.loads((ROOT/('s36-'+name+'.json')).read_text())
    def code(name):
        return sha256((ROOT/name).read_text('utf8').encode()).hexdigest()
    ledger=meta('ledger')
    proposed=meta('proposed')
    stamp=meta('seal')
    lock=meta('lock')
    ref=meta('ref')
    assert ledger['proposal_lock']==sha('s36-proposed.json')
    assert len(ledger['outputs'])==6 and all(sha(k)==v for k,v in ledger['outputs'].items())
    assert proposed['proposals']==sha('s36-proposals.csv') and proposed['lock']==sha('s36-lock.json')
    assert lock['predictions']==sha('s36-tracks.npz') and lock['seal']==sha('s36-seal.json')
    assert stamp['ref']==sha('s36-ref.json')
    assert stamp['seconds']<3600 and ledger['bytes']<384*2**20
    with np.load(ROOT/'s36-tracks.npz',allow_pickle=False) as f:
        assert np.array_equal(f['ref'],ref['ref']) and np.array_equal(f['bias'],ref['bias'])
    for kind,digest in [('source',ref['source']),('collect',ref['code']),('select',lock['script']),
                        ('propose',proposed['code']),('score',ledger['code'])]:
        assert code(f's36_{kind}.py')==digest
    assert code('s34_propose.py')==proposed['counter']=='d73ceca4f4d8de6b7b9d8b48051fb6fdc3bd466e75d00ab4ba68d683f1a3c624'
    assert code('s34_check.py')=='1f8e1793f4b2b7f4e8554d97e1575b3e2a0750312a9fcebd537f021bf3b25c1b'
    assert code('s34_exact_check.py')=='c8f18bae991944022b32b939ccc3f1b1fab7382aee9d321125b6ab660437689b'
    proposals=read('s36-proposals.csv',('draw','case','arm','view'))
    assert len(proposals)==3840
    assert set(proposals)==set(k for k in results if k[2]!='Oracle')
    for k,row in proposals.items():
        assert all(results[k][name]==value for name,value in row.items())
    seen={}
    items=stamp['entries']
    assert len(items)==960
    for ix,r in enumerate(items):
        assert tracks[r['draw'],r['case'],r['view']]==ix
        o=seen.setdefault(r['input'],ix)
        assert r['origin']==o
        if ix==o:
            continue
        x=items[o]
        assert (r['view'],r['draw'])==(x['view'],x['draw'])
        assert {x['case'][0],r['case'][0]}=={'M','R'} and x['case'][1:]==r['case'][1:]
        for data in (raw,pred,keep):
            assert np.array_equal(data[ix],data[o])
        for a in ARMS:
            def pick(v):
                return proposals[str(v['draw']),v['case'],a,v['view']]
            for k in ('k','a','q','n','e','call','counts','paths','b'):
                assert pick(x)[k]==pick(r)[k]
    assert len(items)-len(seen)==ledger['aliases']
    return ledger['cpu']


def inspect_frames():
    with np.load(ROOT/'s36-tracks.npz',allow_pickle=False) as z:
        raw,pred,keep=z['raw'],z['pred'],z['keep']
        ticks,ref,bias=z['ticks'],z['ref'],z['bias']
        draws,cases,views=z['draw'],z['case'],z['view']
        seam=z['seam']
    assert raw.shape==pred.shape==(960,4,460,2)
    assert keep.shape==(960,4,460) and ticks.shape==(4,460)
    assert seam.shape==(960,4,2)
    assert ref.shape==(3,2) and bias.shape==(2,)
    assert draws.shape==cases.shape==views.shape==(960,)
    assert all(np.isfinite(x).all() for x in (raw,pred,ticks,ref,bias))
    assert np.isin(keep,(0,1)).all()
    for v,name in enumerate(VIEWS):
        start=9000 if name in ('E','F') else 16000
        grid=[start*DEN+(2*f+1)*768*16000 for f in range(575)]
        times=[t for t in grid if 32000*DEN<=t<160000*DEN]
        assert len(times)==460-int(v>=2) and np.array_equal(ticks[v,:len(times)],times)
        assert np.all(ticks[v,len(times):]==-1)
    tracks={}
    entries={}
    for i in range(960):
        c=str(cases[i])
        v=str(views[i])
        key=(int(draws[i]),c,v)
        assert key not in tracks and 0<=key[0]<24 and c in CASES and v in VIEWS
        tracks[key]=i
        t=ticks[VIEWS.index(v)]
        size=int((t>=0).sum())
        t=t[:size]
        parts=(t<96000*DEN,t>=96000*DEN)
        expected=np.zeros((4,460,2))
        expected[3]=raw[i,3]
        assert np.all(raw[i,:,size:]==0) and not keep[i,:,size:].any()
        for a in range(3):
            x=raw[i,a,:size]
            for part in parts:
                tot=raw[i,0 if a==1 else a,:size,0][part]
                expected[a,:size,0][part]=tot-np.mean(tot)+bias[0]
            expected[a,:size,1]=x[:,1]-ref[a,1]+bias[1]
        assert np.allclose(pred[i],expected,rtol=0,atol=TOL)
        for a,arm in enumerate(ARMS):
            power=expected[a,:size,0]
            m=peaks(t,power)
            assert np.array_equal(keep[i,a,:size],m)
            for j,p in enumerate(parts):
                changed=int(np.sum(m[p]!=peaks(t[p],power[p])))
                assert seam[i,a,j]==changed
                entries.setdefault((arm,('Early','Late')[j],c),[]).append(changed)
    checked=read('s36-seam.csv',('arm','window','case'))
    assert len(entries)==len(checked)==80
    for key,d in entries.items():
        assert len(d)==96 and int(checked[key]['changed'])==sum(v>0 for v in d)
        assert int(checked[key]['peaks'])==sum(d)
    return raw,pred,keep,ticks,tracks


FIELDS='events peaks matched missed extra low_total low_matched low_wrong other_matched other_wrong errors'.split()


def verify(row,**values):
    for k,val in values.items():
        assert str(val)==row[k],(k,val,row[k])


def event_counts(samples,z,times,ss):
    # The source events are much farther apart than the two matching radii.
    # Count matches from the reference side and check one-to-one assignment.
    used=set()
    found=[0,0]
    wrong=[0,0]
    for tick,m in zip(samples,z):
        near=[i for i,v in enumerate(times) if abs(tick-v)<=1536*16000]
        assert len(near)<=1
        if near:
            j=near[0]
            assert j not in used
            used.add(j)
            band=int(abs(m)>=.30)
            found[band]+=1
            wrong[band]+=int((m>0)!=(ss[j]>0))
    n=len(used)
    return dict(events=len(samples),peaks=len(times),matched=n,missed=len(samples)-n,extra=len(times)-n,
                low_total=sum(int(abs(x)<.30) for x in z),low_matched=found[0],low_wrong=wrong[0],
                other_matched=found[1],other_wrong=wrong[1],errors=sum(wrong))


def tasks(truth,pred,keep,ticks,tracks):
    for i in range(24):
        centers,groups,q0,levels=source(i)
        inside=[j for j,t in enumerate(centers) if 32000<=t<160000]
        for c in CASES:
            tr=truth[str(i),c]
            planted=c in CASES[:4]
            use=inside if c!='Noise' else []
            samples=[int(centers[j])*DEN for j in use]
            z=[float(levels[c][j]) for j in use]
            signs=[1 if x>0 else -1 for x in z]
            starts=[inside.index(g) for g in groups if g in inside and g+2 in inside] if planted else []
            width=3 if planted else 0
            orient=q0 if planted else 0
            verify(tr,window='Full',q=orient,k=width)
            assert samples==[int(t)*DEN for t in tr['samples'].split()]
            assert signs==list(map(int,tr['signs'].split()))
            assert starts==list(map(int,tr['starts'].split()))
            assert np.allclose(np.abs(z),list(map(float,tr['magnitude'].split())),rtol=0,atol=1e-13)
            target=samples,starts,width
            for a,arm in enumerate((*ARMS,'Oracle')):
                for v in VIEWS if a<4 else ('O',):
                    if a==4:
                        ts,ss=samples,signs
                    else:
                        row=tracks[i,c,v]
                        t=ticks[VIEWS.index(v)]
                        js=[j for j,x in enumerate(keep[row,a]) if x]
                        ts=[int(t[j]) for j in js]
                        ss=[1 if pred[row,a,j,1]>=0 else -1 for j in js]
                    yield (i,c,arm,v),ts,ss,target,orient,z


def inspect_decisions(results,items):
    computed={}
    longest=max(len(t[2]) for t in items)
    counter=tables(longest)
    for key,ts,ss,target,orient,z in sorted(items,key=lambda t:len(t[2])):
        draw,c,arm,v=key
        _,(method,k,a,q,n,e,b,call,paths,nums)=select(ss,counter)
        r=results[str(draw),c,arm,v]
        matches,f1,best=evaluate(ts,target,k,a)
        loc=int(f1>=.90 and q==orient)
        counts=event_counts(target[0],z,ts,ss)
        vals=dict(call=call,timing=int(best>=.90),located=loc,detected=loc*call,**counts)
        verify(r,rule=method,window='Full',k=k,a=a,q=q,n=n,e=e,paths=paths,counts=nums,matches=matches,**vals)
        close(r['b'],b)
        close(r['f1'],f1)
        close(r['best'],best)
        assert key not in computed
        computed[key]=vals
    assert len(computed)==4080
    print('Verified 4080 choices, longest list',longest,flush=True)
    return computed


def check_summaries(data,summary,changes,gates):
    decisions={}
    timing={}
    for a in (*ARMS,'Oracle'):
        vs=('O',) if a=='Oracle' else VIEWS
        for c in CASES:
            per=[[data[i,c,a,v] for v in vs] for i in range(24)]
            calls={i for i,g in enumerate(per) if any(x['call'] for x in g)}
            good={i for i,g in enumerate(per) if all(x['detected'] for x in g)}
            vals={'any_call':len(calls)}
            for col,out,view in [('call','all_call','view_calls'),('timing','timing','view_timing'),
                                 ('located','located','view_located'),('detected','detected','view_hits')]:
                vals[out]=sum(all(x[col] for x in g) for g in per)
                vals[view]=sum(x[col] for g in per for x in g)
            for col in FIELDS:
                vals[col]=sum(x[col] for g in per for x in g)
            verify(summary[a,c],**vals)
            decisions[a,c]=good if c in CASES[:4] else calls
            timing[a,c]=vals['timing']
    refs=min(len(decisions[a,c]) for a in ('Oracle','P') for c in ('M0','M2'))>=20
    for a in (*ARMS,'Oracle'):
        vs=('O',) if a=='Oracle' else VIEWS
        present=decisions[a,'M0']
        after=decisions[a,'M2']
        more=0
        for i in range(24):
            x,y=[sum(data[i,c,a,v]['errors'] for v in vs) for c in ('M0','M2')]
            more+=y>x
            verify(changes[a,str(i)],M0=int(i in present),M2=int(i in after),errors0=x,errors2=y,
                   lost=int(i in present-after),gained=int(i in after-present),more=int(y>x))
        valid=min(timing[a,c] for c in ('M0','M2'))>=20
        net=len(present)-len(after)
        pos=min(len(decisions[a,c]) for c in CASES[:4])>=20
        neg=max(len(decisions[a,c]) for c in CASES[4:])<=3
        verify(gates[a,],more=more,lost=len(present-after),gained=len(after-present),net_loss=net,
               timing_ok=int(valid),references_ok=int(refs),magnitude=int(refs and valid and net>=6 and more>=20),
               sensitivity=int(pos),specificity=int(neg),grouping=int(pos and neg))


def main():
    before=time.process_time()
    raw,pred,keep,ticks,tracks=inspect_frames()
    truth=read('s36-truth.csv',('draw','case'))
    results=read('s36-results.csv',('draw','case','arm','view'))
    summary=read('s36-summary.csv',('arm','case'))
    gates=read('s36-gates.csv',('arm',))
    changes=read('s36-changes.csv',('arm','draw'))
    assert (len(truth),len(results),len(summary),len(gates),len(changes))==(240,4080,50,5,120)
    previous_cpu=archive(results,raw,pred,keep,tracks)
    data=inspect_decisions(results,list(tasks(truth,pred,keep,ticks,tracks)))
    check_summaries(data,summary,changes,gates)
    elapsed=time.process_time()-before
    assert previous_cpu+elapsed<1800
    print('PASS 3840 blind and 240 oracle choices. All masks, tails, matched errors, paired changes and gates.',
          'CPU',round(elapsed,3))


if __name__=='__main__':
    main()
