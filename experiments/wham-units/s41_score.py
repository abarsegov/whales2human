"""S41. Post-lock geometric matches, diagnostics and transfer gates."""
import time,sys,math,json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s41_forecast import (TRACKS,POS,NULL,CASES,ARMS,VIEWS,DEN,STEP,table,src,read,save,sha,
                          code,conditional,forecast,recover,FLOCK,CONT,FORE,KNOWN,ALT,PROPOSED,encode,ints)


def truth():
    targets={}
    records=[]
    for d in range(24):
        samples,starts,q,levels=src.latent(d)
        for c in CASES:
            for region,lo,hi in [('Prefix',32000,160000),('Bridge',160000,192000),('Future',192000,320000)]:
                idx=np.flatnonzero((samples>=lo)&(samples<hi)) if c!='Noise' else np.array([],int)
                s=np.sign(levels[c][idx]).astype(int) if c!='Noise' else np.array([],int)
                g=np.array([],int)
                ori=0
                if (c in POS or c=='Flip') and region!='Bridge':
                    g=starts[(starts>=idx[0])&(starts+2<=idx[-1])]-idx[0]
                    ori=-q if c=='Flip' and region=='Future' else q
                    assert len(g)>=6 and np.all(s[g[:,None]+np.arange(3)].prod(1)==ori)
                targets[d,c,region]=(samples[idx]*DEN,s,g,ori)
                records.append(dict(draw=d,case=c,region=region,samples=encode(samples[idx]),signs=encode(s),
                                    starts=encode(g),orientation=ori))
    save(table('truth'),records)
    return targets


def groups(times,tgt,k,a):
    stamps,_,starts,_=tgt
    if k!=3 or not len(starts):
        return 0,0.
    n=(len(times)-a)//k
    if n<=0:
        return 0,0.
    t=times[a:a+n*k].reshape(n,k)
    known=stamps[starts[:,None]+np.arange(k)]
    links=np.max(np.abs(t[:,None,:]-known[None,:,:]),axis=2)<=STEP
    assert (links.sum(0)<=1).all() and (links.sum(1)<=1).all()
    m=int(links.sum())
    return m,2*m/(n+len(starts))


def event_counts(t,s,tgt):
    a,z,_,_=tgt
    links=np.abs(t[:,None]-a[None,:])<=STEP
    assert (links.sum(0)<=1).all() and (links.sum(1)<=1).all()
    j,h=np.where(links)
    return dict(events=len(a),matched=len(j),missed=len(a)-len(j),extra=len(t)-len(j),
                wrong=int((s[j]!=z[h]).sum()))


def assess(prefix,tail,r,targets):
    d,c=int(r['draw']),r['case']
    x,y=targets[d,c,'Prefix'],targets[d,c,'Future']
    k,a,q,L,b=[int(r[key]) for key in ('k','a','q','L','bridge')]
    assert L==len(prefix) and len(tail)==int(r['N'])
    future_a=(a-L-b)%k if k else 0
    pm,pf=groups(prefix,x,k,a)
    fm,ff=groups(tail,y,k,future_a)
    pre=int(pf>=.9 and x[3]==q)
    post=int(ff>=.9 and y[3]==q)
    aligned=pre*post
    transfer=int(r['transfer'])
    assert c!='Flip' or not aligned
    assert not transfer or (k and len(tail)>=48 and float(r['margin'])>=math.log(100))
    return dict(**r,future_a=future_a,prefix_matches=pm,prefix_f1=pf,future_matches=fm,future_f1=ff,
                prefix_fit=pre,future_fit=post,aligned=aligned,detected=aligned*transfer,
                eligible=int(bool(k) and len(tail)>=48))


def measure(targets):
    with np.load(TRACKS,allow_pickle=False) as ar:
        clock,mask=ar['ticks'],ar['keep'].astype(bool)
        tracks={key:n for n,key in enumerate(zip(ar['draw'],ar['case'],ar['view']))}
    both=[[],[]]
    for policy,(path,cont,label) in enumerate(((FORE,CONT,''),(KNOWN,ALT,'known-'))):
        times={}
        quality=[]
        for row in read(cont):
            i,c,v=int(row['draw']),row['case'],row['receiver']
            ts=np.array(ints(row['samples']),np.int64)
            ss=np.array(ints(row['signs']),int)
            assert len(ss)==len(ts)
            bridge=int(sum(ts<192000))
            for region,sl in [('Bridge',slice(0,bridge)),('Future',slice(bridge,None))]:
                quality.append(dict(draw=i,case=c,receiver=v,region=region,
                                    **event_counts(ts[sl]*DEN,ss[sl],targets[i,c,region])))
            times[i,c,v]=bridge,ts[bridge:]*DEN
        save(table(label+'quality'),quality)
        for row in read(path):
            i,c,v=int(row['draw']),row['case'],row['view']
            ix=tracks[i,c,v]
            prefix=clock[VIEWS.index(v)][mask[ix,ARMS.index(row['arm'])]]
            b,t=times[i,c,row['receiver']]
            assert b==int(row['bridge'])+int(row['drop'])
            both[policy].append(assess(prefix,t,row,targets))
    for i,c in sorted(((i,c) for i in range(24) for c in CASES),key=lambda key:len(targets[key+('Prefix',)][0])):
        p,s,_,_=targets[i,c,'Prefix']
        _,history,_,_=targets[i,c,'Bridge']
        t,future,_,_=targets[i,c,'Future']
        cand=conditional(s)
        xs=tuple(map(int,np.concatenate((history,future))))
        pred=forecast(xs,len(history),len(s),cand['k'],cand['a'],cand['q'])
        r=dict(draw=i,case=c,arm='Oracle',view='O',window='Full',L=len(s),**cand,receiver='O',
               bridge=len(history),drop=0,**pred)
        for out in both:
            out.append(assess(p,t,r,targets))
    return both


def summarize(out,label):
    summary=[]
    decisions=[]
    for arm in (*ARMS,'Oracle'):
        views=('O',) if arm=='Oracle' else VIEWS
        metrics={}
        for c in CASES:
            rows=[out[i,c,arm,v] for i in range(24) for v in views]
            fields={}
            for k in ('call','eligible','prefix_fit','future_fit','aligned','transfer','detected'):
                a=np.array([int(r[k]) for r in rows]).reshape(24,-1)
                fields['any_'+k]=int(a.any(1).sum())
                fields['all_'+k]=int(a.all(1).sum())
                fields['views_'+k]=int(a.sum())
            for k in ('vs_fair','vs_shift','vs_wave','vs_partition','margin'):
                vals=[float(r[k]) for r in rows if r[k]!='']
                fields['pass_'+k]=sum(v>=math.log(100) for v in vals)
                fields['median_'+k]=float(np.median(vals)) if vals else ''
            row=dict(arm=arm,case=c,views=len(rows),candidates=sum(int(r['k'])!=0 for r in rows),**fields)
            summary.append(row)
            metrics[c]=row['all_detected'] if c in POS else row['any_transfer']
        positive=all(metrics[c]>=20 for c in POS)
        negative=all(metrics[c]<=3 for c in NULL)
        decisions.append(dict(arm=arm,**metrics,positive=int(positive),negative=int(negative),overall=int(positive and negative)))
    save(table(label+'summary'),summary)
    save(table(label+'gates'),decisions)


def main():
    start=time.process_time()
    entries,_=recover()
    stamp=json.loads(FLOCK.read_text())
    assert code('s41_forecast.py')==stamp['code'] and stamp['proposal_lock']==sha(PROPOSED)
    assert sha(FORE)==stamp['forecasts'] and sha(CONT)==stamp['target']
    assert sha(KNOWN)==stamp['known'] and sha(ALT)==stamp['known_target']
    targets=truth()
    names=['truth','quality','known-quality']
    for label,out in zip(('', 'known-'),measure(targets)):
        assert len(out)==4080
        save(table(label+'results'),out)
        indexed={(int(r['draw']),r['case'],r['arm'],r['view']):r for r in out}
        assert len(indexed)==4080
        summarize(indexed,label)
        names.extend(label+k for k in ('results','summary','gates'))
    outputs={table(k).name:sha(table(k)) for k in names}
    size=sum(p.stat().st_size for p in ROOT.glob('s41-*') if p.is_file())
    cpu=stamp['cpu']+time.process_time()-start
    assert size<448*2**20 and cpu<1200
    with (ROOT/'s41-ledger.json').open('x') as f:
        json.dump(dict(outputs=outputs,forecast_lock=sha(FLOCK),code=code('s41_score.py'),cpu=cpu,bytes=size,
                       aliases=len(entries)-len(set(e['input'] for e in entries))),f,indent=2)
    print('Sealed S41 comparisons. CPU',round(cpu,3),'bytes',size)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1):
        main()
