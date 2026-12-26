"""S36. Assess matched schedules and a continuous oscillator after the proposal lock."""
import sys
import json
import math
import time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s36_propose import ARMS,VIEWS,WINDOWS,spans,LOCK,TRACKS,PROP,PROPOSED,conditional,read,save,code,sha
import s36_source as src
DEN=88200
STEP=1536*16000
CASES=src.CASES
SEAL=ROOT/'s36-seal.json'


def table(label):
    return ROOT/('s36-'+label+'.csv')


def recover():
    proposal=json.loads(PROPOSED.read_text())
    lock=json.loads(LOCK.read_text())
    stamp=json.loads(SEAL.read_text())
    ref=ROOT/'s36-ref.json'
    assert sha(PROP)==proposal['proposals'] and sha(LOCK)==proposal['lock']
    assert proposal['counter']==code('s34_propose.py')=='d73ceca4f4d8de6b7b9d8b48051fb6fdc3bd466e75d00ab4ba68d683f1a3c624'
    assert proposal['code']==code('s36_propose.py') and lock['script']==code('s36_select.py')
    assert sha(TRACKS)==lock['predictions'] and sha(SEAL)==lock['seal'] and sha(ref)==stamp['ref']
    assert code('s36_source.py')==json.loads(ref.read_text())['source']
    return stamp['entries'],proposal['cpu']+lock['cpu']


POS=CASES[:4]
NULL=CASES[4:]


def targets():
    truth={}
    rows=[]
    def encode(x):
        return ' '.join(map(str,x))
    for i in range(24):
        times,starts,q,levels=src.latent(i)
        inside=np.flatnonzero((times>=32000)&(times<160000))
        valid=starts[(starts>=inside[0])&(starts+2<=inside[-1])]-inside[0]
        for c in CASES:
            samples=times[inside] if c!='Noise' else np.array([],dtype=int)
            z=levels[c][inside] if c!='Noise' else np.array([],dtype=float)
            signs=np.sign(z).astype(int)
            k=3 if c in POS else 0
            g=valid if k else np.array([],dtype=int)
            orient=q if k else 0
            truth[i,c]=(samples*DEN,signs,g,orient,k,abs(z))
            rows.append(dict(draw=i,case=c,window='Full',k=k,q=orient,samples=encode(samples),
                             signs=encode(signs),starts=encode(g),magnitude=encode(abs(z))))
    save(table('truth'),rows)
    return truth


def errors(t,ss,actual):
    target,signs,_,_,_,m=actual
    match=np.abs(t[:,None]-target[None,:])<=STEP
    assert (match.sum(0)<=1).all() and (match.sum(1)<=1).all()
    i,j=np.where(match)
    low=m[j]<.30
    wrong=ss[i]!=signs[j]
    return dict(events=len(target),peaks=len(t),matched=len(j),missed=len(target)-len(j),extra=len(t)-len(j),
                low_total=int((m<.30).sum()),low_matched=int(low.sum()),low_wrong=int((low&wrong).sum()),
                other_matched=int((~low).sum()),other_wrong=int((~low&wrong).sum()),errors=int(wrong.sum()))


def matching(t,actual,row):
    times,_,g,orient,width,_=actual
    a,k,n=[int(row[x]) for x in ('a','k','n')]
    matches=0
    ceiling=0.
    if width and len(g):
        target=times[g[:,None]+np.arange(width)]
        for offset in range(width):
            count=(len(t)-offset)//width
            if count<6:
                continue
            predicted=t[offset:offset+count*width].reshape(count,width)
            links=np.max(np.abs(predicted[:,None,:]-target[None,:,:]),axis=2)<=STEP
            assert max(links.sum(0))<=1 and max(links.sum(1))<=1
            if k==width and a==offset:
                assert n==count
                matches=int(links.sum())
            ceiling=max(ceiling,2*int(links.sum())/(count+len(g)))
    f=2*matches/(n+len(g)) if matches else 0.
    loc=int(f>=.9 and int(row['q'])==orient)
    assert f<=ceiling
    return dict(**row,matches=matches,f1=f,best=ceiling,timing=int(ceiling>=.9),
                located=loc,detected=loc*int(row['call']))


def measure(truth):
    with np.load(TRACKS,allow_pickle=False) as z:
        ticks=z['ticks']
        lookup={t:n for n,t in enumerate(zip(z['draw'],z['case'],z['view']))}
        masks=z['keep'].astype(bool)
        scores=z['pred'][:,:,:,1]
        seam=z['seam']
    diag=[]
    for a,arm in enumerate(ARMS):
        for j,w in enumerate(WINDOWS[:2]):
            for c in CASES:
                d=np.array([seam[lookup[i,c,v],a,j] for i in range(24) for v in VIEWS])
                diag.append(dict(arm=arm,window=w,case=c,changed=int((d>0).sum()),peaks=d.sum()))
    save(table('seam'),diag)
    result=[]
    for r in read(PROP):
        i,c,v,a=int(r['draw']),r['case'],r['view'],ARMS.index(r['arm'])
        row=lookup[i,c,v]
        w=r['window']
        h=spans(VIEWS.index(v))[WINDOWS.index(w)]
        t=ticks[VIEWS.index(v),h][masks[row,a,h]]
        r['draw']=i
        for key in ('k','a','q','n','e','call','paths'):
            r[key]=int(r[key])
        ss=np.where(scores[row,a,h][masks[row,a,h]]>=0,1,-1)
        result.append(dict(**matching(t,truth[i,c],r),**errors(t,ss,truth[i,c])))
    for (i,c),target in sorted(truth.items(),key=lambda item:len(item[1][1])):
        t,ss=target[:2]
        r=dict(draw=i,case=c,arm='Oracle',view='O',window='Full',**conditional(ss))
        result.append(dict(**matching(t,target,r),**errors(t,ss,target)))
    assert len(result)==4080
    save(table('results'),result)
    return {(r['draw'],r['case'],r['arm'],r['view']):r for r in result}


def summarize(result):
    rows=[]
    gates=[]
    changes=[]
    overall={}
    detail={}
    for arm in (*ARMS,'Oracle'):
        views=VIEWS if arm!='Oracle' else ('O',)
        for c in CASES:
            data=[result[i,c,arm,v] for i in range(24) for v in views]
            def col(k):
                return np.array([r[k] for r in data]).reshape(24,-1)
            calls=col('call')
            hits=col('detected')
            located=col('located')
            timing=col('timing')
            assert np.all(hits<=located) and np.all(located<=timing)
            totals={k:col(k).sum() for k in ('events','peaks','matched','missed','extra','low_total','low_matched',
                                           'low_wrong','other_matched','other_wrong','errors')}
            r=dict(arm=arm,case=c,any_call=calls.any(1).sum(),all_call=calls.all(1).sum(),
                   timing=timing.all(1).sum(),located=located.all(1).sum(),detected=hits.all(1).sum(),
                   view_calls=calls.sum(),view_timing=timing.sum(),view_located=located.sum(),view_hits=hits.sum(),**totals)
            rows.append(r)
            overall[arm,c]=r
            detail[arm,c]=(hits.all(1),col('errors').sum(1))
    refs=all(overall[a,c]['detected']>=20 for a in ('P','Oracle') for c in ('M0','M2'))
    for a in (*ARMS,'Oracle'):
        x,ex=detail[a,'M0']
        y,ey=detail[a,'M2']
        for d in range(24):
            changes.append(dict(arm=a,draw=d,M0=int(x[d]),M2=int(y[d]),errors0=ex[d],errors2=ey[d],
                                lost=int(x[d] and not y[d]),gained=int(y[d] and not x[d]),more=int(ey[d]>ex[d])))
        lost=int((x&~y).sum())
        gained=int((y&~x).sum())
        more=int((ey>ex).sum())
        timing=all(overall[a,c]['timing']>=20 for c in ('M0','M2'))
        effect=more>=20 and lost-gained>=6 and timing and refs
        success=all(overall[a,c]['detected']>=20 for c in POS)
        controls=all(overall[a,c]['any_call']<=3 for c in NULL)
        gates.append(dict(arm=a,more=more,lost=lost,gained=gained,net_loss=lost-gained,
                          timing_ok=int(timing),references_ok=int(refs),magnitude=int(effect),
                          sensitivity=int(success),specificity=int(controls),grouping=int(success and controls)))
    save(table('summary'),rows)
    save(table('changes'),changes)
    save(table('gates'),gates)


def main():
    start=time.process_time()
    entries,cpu=recover()
    truth=targets()
    result=measure(truth)
    summarize(result)
    seen={}
    for i,r in enumerate(entries):
        o=seen.setdefault(r['input'],i)
        assert o==r['origin']
        if o!=i:
            for arm in ARMS:
                def get(t):
                    return result[t['draw'],t['case'],arm,t['view']]
                x,y=get(r),get(entries[o])
                assert all(x[k]==y[k] for k in ('k','a','q','n','e','b','call','paths','counts'))
    outputs={table(k).name:sha(table(k)) for k in ('truth','results','summary','gates','changes','seam')}
    size=sum(p.stat().st_size for p in ROOT.glob('s36-*') if p.is_file())
    cpu+=time.process_time()-start
    assert size<384*2**20 and cpu<1200
    with (ROOT/'s36-ledger.json').open('x') as f:
        json.dump(dict(outputs=outputs,proposal_lock=sha(PROPOSED),code=code('s36_score.py'),cpu=cpu,
                       bytes=size,aliases=len(entries)-len(seen)),f,indent=2)
    print('Sealed S36 comparisons. CPU',round(cpu,3),'bytes',size)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
