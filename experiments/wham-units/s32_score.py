"""S32. Score single-record searches and measure exact overlap across laws."""
import sys
import json
import math
import time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s32_propose import ARMS,VIEWS,LOCK,TRACKS,PROP,PROPOSED,choose,read,save,code,sha
import s32_source as src
DEN=88200
STEP=1536*16000
CASES=src.CASES
SEAL=ROOT/'s32-seal.json'


def table(label):
    return ROOT/('s32-'+label+'.csv')


def recover():
    proposal=json.loads(PROPOSED.read_text())
    lock=json.loads(LOCK.read_text())
    stamp=json.loads(SEAL.read_text())
    ref=ROOT/'s32-ref.json'
    assert sha(PROP)==proposal['proposals'] and sha(LOCK)==proposal['lock']
    assert proposal['code']==code('s32_propose.py') and lock['script']==code('s32_select.py')
    assert sha(TRACKS)==lock['predictions'] and sha(SEAL)==lock['seal'] and sha(ref)==stamp['ref']
    assert code('s32_source.py')==json.loads(ref.read_text())['source']
    return stamp['entries'],proposal['cpu']+lock['cpu']


def targets():
    truth={}
    rows=[]
    def encode(x):
        return ' '.join(map(str,x))
    for i in range(24):
        times,starts,q,levels=src.latent(i)
        inside=np.flatnonzero((times>=96000)&(times<160000))
        valid=starts[(starts>=inside[0])&(starts+2<=inside[-1])]-inside[0]
        for c in CASES:
            samples=times[inside] if c!='Noise' else np.array([],dtype=int)
            signs=np.sign(levels[c][inside]).astype(int) if c!='Noise' else np.array([],dtype=int)
            g=valid if c in CASES[:4] else np.array([],dtype=int)
            orient=q if len(g) else 0
            truth[i,c]=(samples*DEN,signs,g,orient)
            rows.append(dict(draw=i,case=c,q=orient,samples=encode(samples),signs=encode(signs),starts=encode(g)))
    save(table('truth'),rows)
    return truth


def matching(t,actual,row):
    times,_,g,orient=actual
    a,k,n=[int(row[x]) for x in ('a','k','n')]
    matches=0
    if k==3 and len(g):
        predicted=t[a:a+n*k].reshape(n,k)
        target=times[g[:,None]+np.arange(3)]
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
        for key in ('k','a','q','n','e','call'):
            r[key]=int(r[key])
        result.append(matching(t,truth[i,c],r))
    for (i,c),target in truth.items():
        t,s,_,_=target
        r=dict(draw=i,case=c,arm='Oracle',view='O',**choose(s))
        result.append(matching(t,target,r))
    assert len(result)==3264
    save(table('results'),result)
    return {(r['draw'],r['case'],r['arm'],r['view']):r for r in result}


def summarize(result):
    summary=[]
    gates=[]
    for arm in (*ARMS,'Oracle'):
        views=VIEWS if arm!='Oracle' else ('O',)
        counts={}
        for c in CASES:
            rows=[result[i,c,arm,v] for i in range(24) for v in views]
            def data(key):
                return np.asarray([r[key] for r in rows]).reshape(24,len(views))
            how={f'k{k}':int(np.sum(data('k')==k)) for k in (0,2,3,4)}
            calls=data('call')
            r=dict(arm=arm,case=c,any_call=calls.any(1).sum(),all_call=calls.all(1).sum(),
                   located=data('located').all(1).sum(),detected=data('detected').all(1).sum(),**how)
            summary.append(r)
            counts[c]=r
        grouping=all(counts[c]['detected']>=20 for c in CASES[:2]) and all(counts[c]['any_call']<=3 for c in CASES[4:])
        strict=grouping and all(counts[c]['any_call']<=3 for c in ('Near','Broad'))
        gates.append(dict(arm=arm,grouping=int(grouping),strict=int(strict)))
    save(table('summary'),summary)
    save(table('gates'),gates)


def overlap(entries,result):
    ix={(r['draw'],r['case'],r['view']):r for r in entries}
    meta=[]
    for r in entries:
        x=entries[r['origin']]
        assert r['input']==x['input'] and r['draw']==x['draw'] and r['view']==x['view']
        for arm in ARMS:
            def item(z):
                return result[z['draw'],z['case'],arm,z['view']]
            for k in ('k','a','q','n','e','b','call'):
                assert item(x)[k]==item(r)[k]
    for i in range(24):
        def same(v,col):
            return int(ix[i,'Exact',v][col]==ix[i,'Near',v][col])
        full=same('A','full')
        bits={v:same(v,'input') for v in VIEWS}
        assert all(same(v,'full')==full for v in VIEWS)
        assert bits['A']==bits['B'] and bits['E']==bits['F'] and min(bits.values())>=full
        meta.append(dict(draw=i,full=full,**bits,any_view=max(bits.values()),all_views=min(bits.values())))
    save(table('overlap'),meta)
    mu=math.log(math.cosh(45))/45
    limit=((1+mu**3)/2)**45
    bound=24-sum(r['any_view'] for r in meta)
    for arm in ARMS:
        true=sum(all(result[i,'Exact',arm,v]['detected'] for v in VIEWS) for i in range(24))
        false=sum(any(result[i,'Near',arm,v]['call'] for v in VIEWS) for i in range(24))
        assert true-false<=bound
    return dict(mu=mu,min_overlap=limit,max_gap=1-limit,empirical_max_gap_count=bound,
                aliases=len(entries)-len(set(r['input'] for r in entries)))


def main():
    start=time.process_time()
    entries,cpu=recover()
    result=measure(targets())
    summarize(result)
    limits=overlap(entries,result)
    outputs={table(label).name:sha(table(label)) for label in ('truth','results','summary','gates','overlap')}
    size=sum(p.stat().st_size for p in ROOT.glob('s32-*') if p.is_file())
    cpu+=time.process_time()-start
    assert size<256*2**20 and cpu<300
    with (ROOT/'s32-ledger.json').open('x') as f:
        json.dump(dict(outputs=outputs,proposal_lock=sha(PROPOSED),code=code('s32_score.py'),cpu=cpu,
                       bytes=size,**limits),f,indent=2)
    print('Sealed S32 tables and overlap. CPU',round(cpu,3),'bytes',size)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
