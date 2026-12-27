"""S44. Independently replay sealed choices, their event and group matches, and both gates."""
from pathlib import Path
import sys,time,json
from hashlib import sha256
import numpy as np

if not __debug__:
    raise RuntimeError('Run without optimization')
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s34_check import read,close,select,peaks,tables,evaluate,VIEWS,DEN,TOL
ARMS=('H-C','H-S','A-U','H-Z')
from s44_replay import source
from s44_forecast_check import check_forecast,toy,DIFFERENCES
from threadpoolctl import threadpool_limits
from statistics import median
import math
CASES=('Binary','M0','M2','Uniform','Random','Drift','Wave','Spin','Noise','Flip')


def archive(results,raw,pred,keep,tracks,label):
    def sha(name):
        return sha256((ROOT/name).read_bytes()).hexdigest()
    def meta(name):
        return json.loads((ROOT/('s44-'+name+'.json')).read_text())
    def code(name):
        return sha256((ROOT/name).read_text('utf8').encode()).hexdigest()
    ledger=meta('ledger')
    proposed=meta('proposed')
    stamp=meta('seal')
    lock=meta('lock')
    ref=meta('ref')
    fixed=meta('forecast-lock')
    assert ledger['forecast_lock']==sha('s44-forecast-lock.json')
    assert fixed['proposal_lock']==sha('s44-proposed.json')
    assert fixed['known']==sha('s44-known-forecasts.csv') and fixed['known_target']==sha('s44-known-continuation.csv')
    assert stamp['noise']==ref['noise']=='intact'
    assert ref['calibration']==sha('s44-calibration.json')
    cal=meta('calibration')
    assert cal['weights']==sha('s44-acoustic.npz') and cal['examples']==sha('s43-calibration.npz')
    assert cal['training']==ref['training']
    assert cal['fit']==code('s44_fit.py') and cal['acoustic']==code('s44_acoustic.py')
    with np.load(ROOT/'s44-acoustic.npz',allow_pickle=False) as acoustic:
        assert np.array_equal(acoustic['ref'],ref['ref'])
        assert np.array_equal(acoustic['bias'],ref['bias'])
    assert proposed['cross']==sha('s44-cross.csv')
    assert fixed['forecasts']==sha('s44-forecasts.csv') and fixed['target']==sha('s44-continuation.csv')
    assert fixed['code']==code('s44_forecast.py')
    assert len(ledger['outputs'])==9 and all(sha(k)==v for k,v in ledger['outputs'].items())
    assert proposed['proposals']==sha('s44-proposals.csv') and proposed['lock']==sha('s44-lock.json')
    assert lock['predictions']==sha('s44-tracks.npz') and lock['seal']==sha('s44-seal.json')
    assert stamp['ref']==sha('s44-ref.json')
    pair=json.loads((ROOT/'s43-pairing.json').read_text())
    assert sha('s43-pairing.json')==cal['pairing'] and pair['examples']==cal['examples']
    assert pair['code']==code('s43_pair.py') and pair['training']==cal['training']
    assert len(pair['rows'])==24 and stamp['seconds']<3600
    inputs={r[k] for r in pair['rows'] for k in ('A','F')}
    assert len(inputs)==48 and inputs.isdisjoint(r['input'] for r in stamp['entries'])
    assert stamp['seconds']<3600 and ledger['bytes']<448*2**20
    with np.load(ROOT/'s44-tracks.npz',allow_pickle=False) as f:
        assert np.array_equal(f['ref'],ref['ref']) and np.array_equal(f['bias'],ref['bias'])
    for kind,digest in [('source',ref['source']),('collect',ref['code']),('select',lock['script']),
                        ('propose',proposed['code']),('score',ledger['code'])]:
        assert code(f's44_{kind}.py')==digest
    assert code('s34_propose.py')==proposed['counter']=='d73ceca4f4d8de6b7b9d8b48051fb6fdc3bd466e75d00ab4ba68d683f1a3c624'
    assert code('s34_check.py')=='1f8e1793f4b2b7f4e8554d97e1575b3e2a0750312a9fcebd537f021bf3b25c1b'
    assert code('s34_exact_check.py')=='c8f18bae991944022b32b939ccc3f1b1fab7382aee9d321125b6ab660437689b'
    proposals=read('s44-proposals.csv',('draw','case','arm','view'))
    assert len(proposals)==3840
    assert set(proposals)==set(k for k in results if k[2]!='Oracle')
    locked=read('s44-'+label+'forecasts.csv',('draw','case','arm','view'))
    assert set(locked)==set(proposals)
    for k,row in proposals.items():
        assert all(locked[k][name]==value for name,value in row.items())
        assert all(results[k][name]==value for name,value in locked[k].items())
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
        assert {x['case'],r['case']} in ({'Uniform','Random'},{'Binary','Flip'})
        for data in (raw,pred,keep):
            assert np.array_equal(data[ix],data[o])
        for a in ARMS:
            def pick(v):
                return proposals[str(v['draw']),v['case'],a,v['view']]
            for k in ('k','a','q','n','e','call','counts','paths','b'):
                assert pick(x)[k]==pick(r)[k]
    assert len(items)-len(seen)==ledger['aliases']>=96
    assert all(items[r['origin']]['case']=='Binary' for r in items if r['case']=='Flip')
    return ledger['cpu']


def inspect_frames():
    with np.load(ROOT/'s44-tracks.npz',allow_pickle=False) as z:
        assert tuple(z['arms'])==ARMS
        raw,pred,keep=z['raw'],z['pred'],z['keep']
        ticks,ref,bias=z['ticks'],z['ref'],z['bias']
        draws,cases,views=z['draw'],z['case'],z['view']
        seam=z['seam']
    assert raw.shape==pred.shape==(960,4,460,2)
    assert keep.shape==(960,4,460) and ticks.shape==(4,460)
    assert seam.shape==(960,4,2)
    assert ref.shape==(4,2) and bias.shape==(2,)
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
        assert np.all(raw[i,:,size:]==0) and not keep[i,:,size:].any()
        assert np.array_equal(keep[i,0],keep[i,1]) and np.array_equal(keep[i,0],keep[i,3])
        for a in range(4):
            x=raw[i,a,:size]
            for part in parts:
                tot=raw[i,a,:size,0][part]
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
    return raw,pred,keep,ticks,tracks



def integer_list(text):
    return tuple(int(x) for x in text.split())


def verify(row,**values):
    for name,value in values.items():
        assert str(value)==row[name],(name,value,row[name])


def source_and_targets(truth,continuation,quality):
    all_targets={}
    observed={}
    for d in range(24):
        centers,starts,q,marks=source(d)
        for c in CASES:
            for title,left,right in [('Prefix',2,10),('Bridge',10,12),('Future',12,20)]:
                subset=[i for i,t in enumerate(centers) if left*16000<=t<right*16000 and c!='Noise']
                samples=tuple(int(centers[i]) for i in subset)
                signs=tuple(1 if marks[c][i]>0 else -1 for i in subset)
                orientation=0
                groups=()
                if c in CASES[:4]+('Flip',) and title!='Bridge':
                    groups=tuple(subset.index(j) for j in starts if j in subset and j+2 in subset)
                    orientation=-q if (c,title)==('Flip','Future') else q
                    assert all(math.prod(signs[j:j+3])==orientation for j in groups)
                row=truth[str(d),c,title]
                assert integer_list(row['samples'])==samples and integer_list(row['signs'])==signs
                assert integer_list(row['starts'])==groups and int(row['orientation'])==orientation
                all_targets[d,c,title]=(tuple(t*DEN for t in samples),signs,groups,orientation)
            for rec in ('A','B'):
                r=continuation[str(d),c,rec]
                times=integer_list(r['samples'])
                signs=integer_list(r['signs'])
                assert len(times)==len(signs)
                assert all(160000<=t<320000 and not (t-160000)%256 for t in times)
                assert all(b-a>=1024 for a,b in zip(times,times[1:]))
                offset=sum(t<192000 for t in times)
                observed[d,c,rec]=(tuple(t*DEN for t in times[offset:]),signs,offset,times)
                for title,t,s in [('Bridge',times[:offset],signs[:offset]),('Future',times[offset:],signs[offset:])]:
                    tgt,ref,_,_=all_targets[d,c,title]
                    used=set()
                    errors=0
                    for u,m in zip(t,s):
                        found=[i for i,t0 in enumerate(tgt) if abs(t0-u*DEN)<=1536*16000]
                        assert len(found)<=1
                        if found:
                            i=found[0]
                            assert i not in used
                            used.add(i)
                            errors+=ref[i]!=m
                    verify(quality[str(d),c,rec,title],events=len(tgt),matched=len(used),
                           missed=len(tgt)-len(used),extra=len(s)-len(used),wrong=errors)
    return all_targets,observed


def tasks(data,ticks,pred,keep,tracks,guarded):
    tg,obs=data
    for d in range(24):
        for c in CASES:
            left=tg[d,c,'Prefix']
            right=tg[d,c,'Future']
            for h,arm in enumerate((*ARMS,'Oracle')):
                for v in (VIEWS if h<4 else ('O',)):
                    drop=0
                    if h==4:
                        ts,ss=left[:2]
                        history=tg[d,c,'Bridge'][1]
                        tail,x,b,rec=right[0],history+right[1],len(history),'O'
                    else:
                        i=tracks[d,c,v]
                        t=ticks[VIEWS.index(v)]
                        frames=np.where(keep[i,h])[0]
                        ts=tuple(int(t[j]) for j in frames)
                        ss=tuple(1 if pred[i,h,j,1]>=0 else -1 for j in frames)
                        rec='A' if v in ('A','E') else 'B'
                        tail,x,b,times=obs[d,c,rec]
                        if guarded and ts and b and times[0]*DEN-ts[-1]<=3072*16000:
                            drop=1
                            b-=1
                            x=x[1:]
                    yield (str(d),c,arm,v),ts,ss,left,right,rec,tail,x,b,drop


def score_groups(stamps,target,k,a,offset):
    times,_,starts,_=target
    if k!=3 or len(starts)==0:
        return 0,0.
    found=set()
    n=0
    for i in range(len(stamps)-2):
        if (offset+i)%3!=a:
            continue
        n+=1
        for j in starts:
            if all(abs(stamps[i+s]-times[j+s])<=1536*16000 for s in range(3)):
                assert j not in found
                found.add(j)
                break
    return len(found),2*len(found)/(n+len(starts))


def decisions(results,items):
    counter=tables(max(len(t[2]) for t in items))
    checked=set()
    for key,ts,ss,left,right,rec,tail,x,b,drop in sorted(items,key=lambda t:len(t[2])):
        assert key not in checked
        checked.add(key)
        r=results[key]
        L=len(ss)
        _,(method,k,a,q,n,e,p,call,paths,nums)=select(ss,counter)
        verify(r,L=L,k=k,a=a,q=q,n=n,e=e,rule=method,call=call,counts=nums,paths=paths,
               window='Full',bridge=b,drop=drop,receiver=rec)
        close(r['b'],p)
        assert check_forecast(x,b,L,k,a,q,r)
        pm,pf=score_groups(ts,left,k,a,0)
        fm,ff=score_groups(tail,right,k,a,L+b)
        off=next((i for i in range(k) if (L+b+i)%k==a),0)
        pre=int(pf>=.90 and q==left[3])
        post=int(ff>=.90 and q==right[3])
        close(r['prefix_f1'],pf)
        close(r['future_f1'],ff)
        verify(r,future_a=off,prefix_matches=pm,future_matches=fm,prefix_fit=pre,future_fit=post,
               aligned=pre*post,detected=pre*post*int(r['transfer']),eligible=int(k>0 and len(tail)>=48))
    assert checked==set(results)
    print('All prefix counts, scores and geometric matches verified',flush=True)


def summaries(results,summary,gates):
    for arm in (*ARMS,'Oracle'):
        metrics={}
        vs=VIEWS if arm!='Oracle' else ('O',)
        for c in CASES:
            rows=[results[str(i),c,arm,v] for i in range(24) for v in vs]
            r=summary[arm,c]
            verify(r,views=24*len(vs),candidates=sum(int(z['k'])>0 for z in rows))
            for name in ('call','eligible','prefix_fit','future_fit','aligned','transfer','detected'):
                hits=[z['draw'] for z in rows if z[name]=='1']
                values={'views_'+name:len(hits),'any_'+name:len(set(hits)),
                        'all_'+name:sum(hits.count(str(i))==len(vs) for i in range(24))}
                verify(r,**values)
            for name in ('vs_fair','vs_wave','vs_shift','vs_partition','margin'):
                values=[float(z[name]) for z in rows if int(z['k'])]
                assert int(r['pass_'+name])==sum(x>=math.log(100) for x in values)
                if values:
                    close(r['median_'+name],median(values))
                else:
                    assert r['median_'+name]==''
            metrics[c]=int(r['all_detected'] if c in CASES[:4] else r['any_transfer'])
        good=min(metrics[c] for c in CASES[:4])>=20
        spec=max(metrics[c] for c in CASES[4:])<=3
        verify(gates[arm,],**metrics,positive=int(good),negative=int(spec),overall=int(good and spec))


def main():
    before=time.process_time()
    assert toy()
    raw,pred,keep,ticks,tracks=inspect_frames()
    truth=read('s44-truth.csv',('draw','case','region'))
    for label in ('','known-'):
        continuation=read('s44-'+label+'continuation.csv',('draw','case','receiver'))
        quality=read('s44-'+label+'quality.csv',('draw','case','receiver','region'))
        data=source_and_targets(truth,continuation,quality)
        results=read('s44-'+label+'results.csv',('draw','case','arm','view'))
        summary=read('s44-'+label+'summary.csv',('arm','case'))
        gates=read('s44-'+label+'gates.csv',('arm',))
        assert tuple(map(len,[truth,continuation,quality,results,summary,gates]))==(720,480,960,4080,50,5)
        prior=archive(results,raw,pred,keep,tracks,label)
        decisions(results,list(tasks(data,ticks,pred,keep,tracks,True)))
        summaries(results,summary,gates)
    assert len(DIFFERENCES)==8160 and max(DIFFERENCES)<=1e-8
    print('Largest score discrepancy',max(DIFFERENCES),flush=True)
    elapsed=time.process_time()-before
    assert elapsed+prior<1800
    print('PASS 3840 paired blind and 240 shared oracle choices. All masks, scores, transfer decisions and gates.',
          'CPU',round(elapsed,3))


if __name__=='__main__':
    with threadpool_limits(limits=1):
        main()
