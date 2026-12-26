"""S34. Compare fair and transition-conditional partitions on locked candidates."""
import sys
import json
import math
import time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s34_propose import ARMS,VIEWS,WINDOWS,spans,LOCK,TRACKS,PROP,PROPOSED,RULES,choose,read,save,code,sha
import s34_source as src
DEN=88200
STEP=1536*16000
CASES=src.CASES
SEAL=ROOT/'s34-seal.json'


def table(label):
    return ROOT/('s34-'+label+'.csv')


def recover():
    proposal=json.loads(PROPOSED.read_text())
    lock=json.loads(LOCK.read_text())
    stamp=json.loads(SEAL.read_text())
    ref=ROOT/'s34-ref.json'
    assert sha(PROP)==proposal['proposals'] and sha(LOCK)==proposal['lock']
    assert proposal['code']==code('s34_propose.py') and lock['script']==code('s34_select.py')
    assert sha(TRACKS)==lock['predictions'] and sha(SEAL)==lock['seal'] and sha(ref)==stamp['ref']
    assert code('s34_source.py')==json.loads(ref.read_text())['source']
    return stamp['entries'],proposal['cpu']+lock['cpu']


POS=('Binary','Exact','Pair')
NULL=('Coin','IID','Drift','Noise','Reorder')


def targets():
    truth={}
    rows=[]
    def encode(x):
        return ' '.join(map(str,x))
    for i in range(24):
        times,starts,pairs,q,levels=src.latent(i)
        for w,lo,hi in [('Early',32000,96000),('Late',96000,160000),('Full',32000,160000)]:
            inside=np.flatnonzero((times>=lo)&(times<hi))
            for c in CASES:
                samples=times[inside] if c!='Noise' else np.array([],dtype=int)
                signs=np.sign(levels[c][inside]).astype(int) if c!='Noise' else np.array([],dtype=int)
                k=2 if c=='Pair' else 3 if c in ('Binary','Exact','Broad') else 0
                candidates=pairs if k==2 else starts
                valid=candidates[(candidates>=inside[0])&(candidates+k-1<=inside[-1])]-inside[0]
                g=valid if k else np.array([],dtype=int)
                orient=(1 if k==2 else q) if k else 0
                truth[i,c,w]=(samples*DEN,signs,g,orient,k)
                rows.append(dict(draw=i,case=c,window=w,k=k,q=orient,samples=encode(samples),signs=encode(signs),
                                 starts=encode(g)))
    save(table('truth'),rows)
    return truth


def matching(t,actual,row):
    times,_,g,orient,width=actual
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
        result.append(matching(t,truth[i,c,w],r))
    for (i,c,w),target in sorted(truth.items(),key=lambda item:len(item[1][1])):
        t,ss,_,_,_=target
        for option in choose(ss):
            r=dict(draw=i,case=c,arm='Oracle',view='O',window=w,**option)
            result.append(matching(t,target,r))
    assert len(result)==22032
    save(table('results'),result)
    return {(r['draw'],r['case'],r['arm'],r['view'],r['window'],r['rule']):r for r in result}


def summarize(result):
    summary=[]
    gates=[]
    changes=[]
    for arm in (*ARMS,'Oracle'):
        views=VIEWS if arm!='Oracle' else ('O',)
        total={}
        decisions={}
        for rule in RULES:
            for window in WINDOWS:
                for c in CASES:
                    rows=[result[i,c,arm,v,window,rule] for i in range(24) for v in views]
                    def data(key):
                        return np.asarray([r[key] for r in rows]).reshape(24,len(views))
                    calls=data('call')
                    hits=data('detected')
                    located=data('located')
                    timing=data('timing')
                    assert np.all(hits<=located) and np.all(located<=timing)
                    r=dict(arm=arm,rule=rule,window=window,case=c,any_call=calls.any(1).sum(),
                           all_call=calls.all(1).sum(),timing=timing.all(1).sum(),located=located.all(1).sum(),
                           detected=hits.all(1).sum(),view_calls=calls.sum(),view_timing=timing.sum(),
                           view_located=located.sum(),view_hits=hits.sum())
                    summary.append(r)
                    total[window,c]=r
                    decisions[window,c]=hits.all(1) if c in POS else calls.any(1)
            ok=all(total['Full',c]['detected']>=20 for c in POS) and all(total['Full',c]['any_call']<=3 for c in NULL)
            pairs=total['Full','Pair']['detected']
            gain=pairs-total['Late','Pair']['detected']
            narrow=int(pairs>=20 and gain>=5 and all(total['Full',c]['any_call']<=3 for c in ('Reorder','Drift')))
            gates.append(dict(arm=arm,rule=rule,grouping=int(ok),pair_effect=narrow if rule=='Conditional' else ''))
            for c in (*POS,*NULL):
                x,y=decisions['Late',c],decisions['Full',c]
                before,after=int(x.sum()),int(y.sum())
                gains=int((y&~x).sum())
                losses=int((x&~y).sum())
                assert after-before==gains-losses
                changes.append(dict(arm=arm,rule=rule,case=c,metric='detected' if c in POS else 'any_call',
                                    late=before,full=after,added=gains,removed=losses,net=after-before))
    save(table('summary'),summary)
    save(table('gates'),gates)
    save(table('changes'),changes)


def pairing(entries,result,truth):
    rows=[]
    for r in entries:
        x=entries[r['origin']]
        assert r['input']==x['input'] and r['draw']==x['draw'] and r['view']==x['view']
        if r==x:
            continue
        for arm in ARMS:
            for rule in RULES:
                for w in WINDOWS:
                    def item(z):
                        return result[z['draw'],z['case'],arm,z['view'],w,rule]
                    assert item(x)['counts']==item(r)['counts'] and item(x)['call']==item(r)['call']
    for i in range(24):
        for c in CASES:
            e,l,f=[truth[i,c,w] for w in WINDOWS]
            for j in (0,1):
                assert np.array_equal(np.r_[e[j],l[j]],f[j])
            if c in CASES[:4]:
                cross=sum(j<len(e[0])<=j+f[4]-1 for j in f[2])
                assert len(f[2])==len(e[2])+len(l[2])+cross and cross<=1
                rows.append(dict(draw=i,case=c,early=len(e[2]),late=len(l[2]),full=len(f[2]),cross=cross))
        a,b=[truth[i,c,'Full'][1] for c in ('Pair','Reorder')]
        assert a[0]==b[0] and a[-1]==b[-1]
        for x in (-1,1):
            for y in (-1,1):
                assert np.sum((a[:-1]==x)&(a[1:]==y))==np.sum((b[:-1]==x)&(b[1:]==y))
    save(table('boundaries'),rows)
    return dict(aliases=len(entries)-len(set(r['input'] for r in entries)))


def main():
    start=time.process_time()
    entries,cpu=recover()
    truth=targets()
    result=measure(truth)
    summarize(result)
    limits=pairing(entries,result,truth)
    outputs={table(label).name:sha(table(label)) for label in ('truth','results','summary','gates','changes','boundaries','seam')}
    size=sum(p.stat().st_size for p in ROOT.glob('s34-*') if p.is_file())
    cpu+=time.process_time()-start
    assert size<384*2**20 and cpu<1200
    with (ROOT/'s34-ledger.json').open('x') as f:
        json.dump(dict(outputs=outputs,proposal_lock=sha(PROPOSED),code=code('s34_score.py'),cpu=cpu,
                       bytes=size,**limits),f,indent=2)
    print('Sealed S34 comparisons. CPU',round(cpu,3),'bytes',size)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
