"""S22. Score independent candidates with the fixed S15 search and a bank gate."""
import csv
import json
import io
import sys
import time
from pathlib import Path
from statistics import median
import numpy as np
from threadpoolctl import threadpool_limits

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s22_fit import AXES,FIT,CACHE,code,sha
from s21_contrast import checked
from s15_score import search,toy

ARMS=('H','D','HR','DR','U','V','P')
SUFFIX={'A':'','B':'_B','E':'_early'}
CAL=range(24)
TEST=range(24,48)
LIMITS=ROOT/'s22-limits.json'
PICKS=ROOT/'s22-picks.csv'
TABLE=ROOT/'s22-table.csv'
SUMMARY=ROOT/'s22-summary.csv'
RESULT=ROOT/'s22-ledger.json'
SEARCH='48eec1369ba8579877a22276900c90b3d2c5ee69296b09c8a15fec885f783172'


def save_csv(path,rows):
    with path.open('x',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def load():
    stamp=json.loads((CACHE/'s22.json').read_text())
    fit=json.loads(FIT.read_text())
    assert code(ROOT/'s15_score.py')==SEARCH
    assert stamp['code']==code(ROOT/'s22_collect.py') and stamp['source']==code(ROOT/'s22_source.py')
    assert sha(FIT)==stamp['fit'] and code(ROOT/'s22_fit.py')==fit['code'] and sha(AXES)==fit['axes']
    data=json.loads(checked(CACHE/'complete.json',stamp['manifest']))
    allowed=('query','null','qnoise','tnoise',*(c+v for c in ('forward','reverse') for v in SUFFIX.values()))
    assert len(data)==len({x['input'] for x in data})==288
    assert {(e['draw'],e['case']) for e in data}=={
        (i,c) for i in range(48) for c in (allowed[:2] if i<24 else allowed)}
    with np.load(AXES,allow_pickle=False) as f:
        axes={a:f[a] for a in ARMS[:4]}
    z,ids={},{}
    for e in data:
        i,c=e['draw'],e['case']
        assert e['code']==stamp['code'] and ids.setdefault(i,e['matched'])==e['matched']
        assert 0<=e['energy']<1e-10 and 0<=e['spectrum']<1e-10
        raw=checked(CACHE/f'{i:02d}-{c}.npz',e['sha'])
        with np.load(io.BytesIO(raw),allow_pickle=False) as f:
            x={a:f[a].astype(np.float64) for a in ('H','D','P')}
        for a,d in zip(('H','D','P'),(1280,32,1)):
            assert x[a].shape==(40,d) and np.isfinite(x[a]).all()
            x[a]-=x[a].mean(0)
        z[i,c]={'U':x['H'],'V':x['D'],'P':x['P']}
        for a in ARMS[:4]:
            z[i,c][a]=(x[a[0]]@axes[a])[:,None]
    assert len(set(ids.values()))==48
    return z,ids,{k:max(e[k] for e in data) for k in ('spectrum','energy')}


def proposals(z,start):
    rows=[]
    def add(a,i,c,j):
        query='qnoise' if c=='tnoise' else 'query'
        r=search(z[i,query][a],z[j,c][a])
        rows.append(dict(arm=a,draw=i,case=c,target=j,**r))
        return r['score']
    limits={}
    for a in ARMS:
        limits[a]=max(add(a,i,'null',j) for i in CAL for j in CAL)
    assert len(rows)==4032
    with LIMITS.open('x') as f:
        json.dump(limits,f,indent=2,allow_nan=False)
    limit_hash=sha(LIMITS)
    print('Calibration sealed',limit_hash,flush=True)
    for a in ARMS:
        for suffix in SUFFIX.values():
            for i in TEST:
                for j in TEST:
                    add(a,i,'forward'+suffix,j)
                add(a,i,'reverse'+suffix,i)
        for i in TEST:
            add(a,i,'null',i)
            for j in TEST:
                add(a,i,'tnoise',j)
        print('Search completed for',a,'CPU',round(time.process_time()-start,1),flush=True)
        assert time.process_time()-start<950
    assert len(rows)==20832 and sha(LIMITS)==limit_hash
    save_csv(PICKS,rows)
    return limit_hash,sha(PICKS)


def evaluate(seal,ids):
    assert seal==(sha(LIMITS),sha(PICKS))
    from s22_source import records
    limits=json.loads(LIMITS.read_text())
    with PICKS.open(newline='') as f:
        p={(r['arm'],int(r['draw']),r['case'],int(r['target'])):r for r in csv.DictReader(f)}
    assert len(p)==20832
    table=[]
    for i in TEST:
        source=records(i)
        assert source['query']['matched']==ids[i]
        q,t,n=source['truth']
        for a in ARMS:
            def val(c,j):
                return float(p[a,i,c,j]['score'])
            def declare(scores):
                first,second=sorted(scores,reverse=True)[:2]
                return int(first>max(limits[a],second))
            for view,suffix in SUFFIX.items():
                c='forward'+suffix
                distractors=[val(c,j) for j in TEST if j!=i]
                own=val(c,i)
                rank=1+sum(s>=own for s in distractors)
                winner=p[a,i,c,i]
                b,e,k=(int(winner[key]) for key in ('q','t','length'))
                local=int(rank==1 and max(abs(b-q),abs(e-t),abs(b+k-q-n),abs(e+k-t-n))<=2)
                declared=declare(distractors+[own])
                reverse=declare(distractors+[val('reverse'+suffix,i)])
                null=noise=''
                if view=='A':
                    null=declare(distractors+[val('null',i)])
                    noise=declare([val('tnoise',j) for j in TEST])
                table.append(dict(arm=a,draw=i,view=view,rank=rank,first=int(rank==1),
                     local=local,declared=declared,declared_local=declared*local,
                     reversed_call=reverse,null_call=null,noise_call=noise))
    save_csv(TABLE,table)
    return table


def reduce_table(table):
    summary={}
    for a in ARMS:
        subset={(r['draw'],r['view']):r for r in table if r['arm']==a}
        assert len(subset)==72
        first=local=opened=0
        for i in TEST:
            views=[subset[i,v] for v in SUFFIX]
            first+=all(r['first'] for r in views)
            local+=all(r['local'] for r in views)
            opened+=all(r['declared_local'] and not r['reversed_call'] for r in views)
        row=dict(arm=a,first_all=first,local_all=local,open_all=opened,
                 retrieval=int(first>=20),localization=int(local>=20),detection=0,pair_advantage='')
        for v in SUFFIX:
            draws=[subset[i,v] for i in TEST]
            row[v+'_rank']=median(r['rank'] for r in draws)
            for key in ('first','local','declared','declared_local','reversed_call'):
                row[v+'_'+key]=sum(r[key] for r in draws)
        row['null']=sum(subset[i,'A']['null_call'] for i in TEST)
        row['noise']=sum(subset[i,'A']['noise_call'] for i in TEST)
        row['detection']=int(opened>=20 and max(row['null'],row['noise'],
                              *(row[v+'_reversed_call'] for v in SUFFIX))<=3)
        summary[a]=row
    for a in ('H','D'):
        summary[a]['pair_advantage']=int(summary[a]['retrieval'] and
                            summary[a]['first_all']-summary[a+'R']['first_all']>=5)
    save_csv(SUMMARY,list(summary.values()))


def main():
    start=time.process_time()
    assert not any(p.exists() for p in (LIMITS,PICKS,TABLE,SUMMARY,RESULT))
    toy()
    z,ids,errors=load()
    seal=proposals(z,start)
    print('Locked all 20832 proposals',seal[1],flush=True)
    table=evaluate(seal,ids)
    reduce_table(table)
    cpu=time.process_time()-start
    size=sum(p.stat().st_size for p in (*CACHE.iterdir(),AXES,FIT,LIMITS,PICKS,TABLE,SUMMARY))
    assert size<510*2**20 and cpu<1000
    with RESULT.open('x') as f:
        json.dump(dict(seal=seal,script=code(Path(__file__)),axes=sha(AXES),errors=errors,
                       table=sha(TABLE),summary=sha(SUMMARY),cpu=cpu,bytes=size),f,indent=2)
    print('Finished',len(table),'bank decisions, CPU',round(cpu,2))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1),np.errstate(invalid='raise',over='raise',divide='raise'):
        main()
