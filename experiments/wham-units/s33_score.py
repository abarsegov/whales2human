"""S33. Compare fair and transition-conditional partitions on locked candidates."""
import sys
import json
import math
import time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s33_propose import ARMS,VIEWS,LOCK,TRACKS,PROP,PROPOSED,RULES,choose,read,save,code,sha
import s33_source as src
DEN=88200
STEP=1536*16000
CASES=src.CASES
SEAL=ROOT/'s33-seal.json'


def table(label):
    return ROOT/('s33-'+label+'.csv')


def recover():
    proposal=json.loads(PROPOSED.read_text())
    lock=json.loads(LOCK.read_text())
    stamp=json.loads(SEAL.read_text())
    ref=ROOT/'s33-ref.json'
    assert sha(PROP)==proposal['proposals'] and sha(LOCK)==proposal['lock']
    assert proposal['code']==code('s33_propose.py') and lock['script']==code('s33_select.py')
    assert sha(TRACKS)==lock['predictions'] and sha(SEAL)==lock['seal'] and sha(ref)==stamp['ref']
    assert code('s33_source.py')==json.loads(ref.read_text())['source']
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
        inside=np.flatnonzero((times>=96000)&(times<160000))
        for c in CASES:
            samples=times[inside] if c!='Noise' else np.array([],dtype=int)
            signs=np.sign(levels[c][inside]).astype(int) if c!='Noise' else np.array([],dtype=int)
            k=2 if c=='Pair' else 3 if c in ('Binary','Exact','Broad') else 0
            candidates=pairs if k==2 else starts
            valid=candidates[(candidates>=inside[0])&(candidates+k-1<=inside[-1])]-inside[0]
            g=valid if k else np.array([],dtype=int)
            orient=(1 if k==2 else q) if k else 0
            truth[i,c]=(samples*DEN,signs,g,orient,k)
            rows.append(dict(draw=i,case=c,k=k,q=orient,samples=encode(samples),signs=encode(signs),
                             starts=encode(g)))
    save(table('truth'),rows)
    return truth


def matching(t,actual,row):
    times,_,g,orient,width=actual
    a,k,n=[int(row[x]) for x in ('a','k','n')]
    matches=0
    if k==width and len(g):
        predicted=t[a:a+n*k].reshape(n,k)
        target=times[g[:,None]+np.arange(k)]
        links=np.max(np.abs(predicted[:,None,:]-target[None,:,:]),axis=2)<=STEP
        assert max(links.sum(0))<=1 and max(links.sum(1))<=1
        matches=int(links.sum())
    f=2*matches/(n+len(g)) if matches else 0.
    loc=int(f>=.9 and int(row['q'])==orient)
    return dict(**row,matches=matches,f1=f,located=loc,detected=loc*int(row['call']))


def measure(truth):
    with np.load(TRACKS,allow_pickle=False) as z:
        ticks=z['ticks']
        lookup={t:n for n,t in enumerate(zip(z['draw'],z['case'],z['view']))}
        masks=z['keep'].astype(bool)
    result=[]
    for r in read(PROP):
        i,c,v,a=int(r['draw']),r['case'],r['view'],ARMS.index(r['arm'])
        row=lookup[i,c,v]
        t=ticks[VIEWS.index(v),masks[row,a]]
        r['draw']=i
        for key in ('k','a','q','n','e','call','paths'):
            r[key]=int(r[key])
        result.append(matching(t,truth[i,c],r))
    for (i,c),target in truth.items():
        t,s,_,_,_=target
        for option in choose(s):
            r=dict(draw=i,case=c,arm='Oracle',view='O',**option)
            result.append(matching(t,target,r))
    assert len(result)==7344
    save(table('results'),result)
    return {(r['draw'],r['case'],r['arm'],r['view'],r['rule']):r for r in result}


def summarize(result):
    summary=[]
    gates=[]
    changes=[]
    for arm in (*ARMS,'Oracle'):
        views=VIEWS if arm!='Oracle' else ('O',)
        total={}
        decisions={}
        for rule in RULES:
            for c in CASES:
                rows=[result[i,c,arm,v,rule] for i in range(24) for v in views]
                def data(key):
                    return np.asarray([r[key] for r in rows]).reshape(24,len(views))
                how={f'k{k}':int(np.sum(data('k')==k)) for k in (0,2,3,4)}
                calls=data('call')
                hits=data('detected')
                located=data('located')
                r=dict(arm=arm,rule=rule,case=c,any_call=calls.any(1).sum(),all_call=calls.all(1).sum(),
                       located=located.all(1).sum(),detected=hits.all(1).sum(),
                       view_calls=calls.sum(),view_located=located.sum(),view_hits=hits.sum(),**how)
                summary.append(r)
                total[rule,c]=r
                decisions[rule,c]=hits.all(1) if c in POS else calls.any(1)
            ok=all(total[rule,c]['detected']>=20 for c in POS) and all(total[rule,c]['any_call']<=3 for c in NULL)
            gates.append(dict(arm=arm,rule=rule,grouping=int(ok)))
        for c in (*POS,*NULL):
            x,y=[decisions[r,c] for r in RULES]
            before,after=int(x.sum()),int(y.sum())
            gains=int((y&~x).sum())
            losses=int((x&~y).sum())
            assert after-before==gains-losses
            changes.append(dict(arm=arm,case=c,metric='detected' if c in POS else 'any_call',
                                fair=before,conditional=after,added=gains,removed=losses,net=after-before))
        for row in gates[-2:]:
            row['control_check']=''
        after=total['Conditional','Drift']['any_call']
        gates[-1]['control_check']=int(total['Conditional','Pair']['detected']>=20 and after<=3 and
                                      total['Conditional','Reorder']['any_call']<=3 and
                                      total['Fair','Drift']['any_call']-after>=5)
    save(table('summary'),summary)
    save(table('gates'),gates)
    save(table('changes'),changes)


def paired(entries,result,truth):
    ix={(r['draw'],r['case'],r['view']):r for r in entries}
    rows=[]
    for r in entries:
        x=entries[r['origin']]
        assert r['input']==x['input'] and r['draw']==x['draw'] and r['view']==x['view']
        if r==x:
            continue
        for arm in ARMS:
            for rule in RULES:
                def item(z):
                    return result[z['draw'],z['case'],arm,z['view'],rule]
                for k in ('k','a','q','n','e','b','call','paths','counts'):
                    assert item(x)[k]==item(r)[k]
    for i in range(24):
        a,b=[truth[i,c][1] for c in ('Pair','Reorder')]
        def stats(s):
            return [int(s[0]),int(s[-1]),int(np.sum(s>0))]+[
                int(np.sum((s[:-1]==p)&(s[1:]==v))) for p in (-1,1) for v in (-1,1)]
        assert stats(a)==stats(b)
        opts=[result[i,c,'Oracle','O','Conditional']['paths'] for c in ('Pair','Reorder')]
        assert opts[0]==opts[1]
        same=int(np.array_equal(a,b))
        assert all(int(ix[i,'Pair',v]['input']==ix[i,'Reorder',v]['input'])==same for v in VIEWS)
        rows.append(dict(draw=i,length=len(a),changes=int(np.sum(a!=b)),paths=opts[0],identical=same))
    save(table('pairs'),rows)
    return dict(aliases=len(entries)-len(set(r['input'] for r in entries)))


def main():
    start=time.process_time()
    entries,cpu=recover()
    truth=targets()
    result=measure(truth)
    summarize(result)
    limits=paired(entries,result,truth)
    outputs={table(label).name:sha(table(label)) for label in ('truth','results','summary','gates','changes','pairs')}
    size=sum(p.stat().st_size for p in ROOT.glob('s33-*') if p.is_file())
    cpu+=time.process_time()-start
    assert size<256*2**20 and cpu<300
    with (ROOT/'s33-ledger.json').open('x') as f:
        json.dump(dict(outputs=outputs,proposal_lock=sha(PROPOSED),code=code('s33_score.py'),cpu=cpu,
                       bytes=size,**limits),f,indent=2)
    print('Sealed S33 comparisons. CPU',round(cpu,3),'bytes',size)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
