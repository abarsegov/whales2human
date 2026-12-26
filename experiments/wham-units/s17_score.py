"""One spectral-transfer pass. No acoustic target is loaded before sealing the tracks."""
from pathlib import Path
from statistics import median
import sys
import json
import csv
import time
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s13_score import maps,pearson,sha,require,normalized_hash
import numpy as np
from threadpoolctl import threadpool_limits

CACHE=ROOT/'s17_cache'
SEALED=ROOT/'s17-tracks.npz'
TABLE=ROOT/'s17-table.csv'
LEDGER=ROOT/'s17-ledger.json'
COLLECTOR='3058dfc9902ac774e19b11b8358c22459f53a102a7c6e316dec23e5b1c7b27ef'
SOURCE='a13a915e7e18e89a1461274220cc5ce98ccf4a82c60db715be44aa3ee3ab507a'
FROZEN='e6ce16e0fb28158101671b45952b88fbf1a6813c9bf8c090bf6e7d49204fd4c4'
TIMES=('grid','free')
BANDS=('old','new')
CELLS=tuple(a+'_'+b for a in TIMES for b in BANDS)
VIEWS=('pos','neg','difference')
PAIR_TESTS=(('grid_old','grid_new'),('free_old','free_new'),
            ('grid_old','free_old'),('grid_new','free_new'))


def validate():
    require(normalized_hash(ROOT/'s17_source.py')==SOURCE and
            normalized_hash(ROOT/'s17_collect.py')==COLLECTOR,'source')
    require(sha(ROOT/'s13-maps.npz')==FROZEN,'changed coefficients')
    ledger=json.loads((CACHE/'complete.json').read_text())
    ids,inputs,paths,inside={},set(),{},set()
    for item in ledger:
        i,c=item['draw'],item['case']
        stamp=(item['matched'],item['energy'],item['empty'])
        require(item['code']==COLLECTOR and 0<=stamp[1]<1e-10 and 0<=stamp[2]<=40,'invariants')
        require(ids.setdefault(i,stamp)==stamp,'draw')
        require(item['input'] not in inputs and item['interior'] not in inside,'duplicate')
        inputs.add(item['input'])
        inside.add(item['interior'])
        path=CACHE/f'{i:02d}-{c}.npz'
        require(sha(path)==item['sha'],'feature digest')
        paths[i,c]=path
    expect=[b+'_'+v for b in CELLS for v in VIEWS[:2]]+[g+'_noise' for g in TIMES]
    require(len(inputs)==240 and len({r[0] for r in ids.values()})==24 and
            set(paths)=={(i,c) for i in range(24) for c in expect},'coverage')
    return paths,ids


def freeze(paths):
    coefs=maps()
    track={}
    for (i,tag),path in paths.items():
        with np.load(path,allow_pickle=False) as rec:
            require(set(rec.files)==set('HDP'),'fields')
            for a,d in [('H',1280),('D',32)]:
                x=rec[a].astype(np.float64)
                require(x.shape==(40,d) and np.isfinite(x).all(),'feature')
                for arm in (a,a+'L'):
                    w,b=coefs[arm,i%4]
                    pred=x@w+b
                    require(pred.shape==(40,) and np.isfinite(pred).all(),'track')
                    track[f'{i}_{tag}_{arm}']=pred
    require(len(track)==960,'track coverage')
    with SEALED.open('xb') as f:
        np.savez(f,**track)
    return sha(SEALED)


def scores(paths,sig):
    require(sha(SEALED)==sig,'tracks changed')
    with np.load(SEALED,allow_pickle=False) as frozen:
        pred=dict(frozen)
    ref={}
    for key,path in paths.items():
        with np.load(path,allow_pickle=False) as data:
            p=data['P'].astype(np.float64)
            require(p.shape==(40,1) and np.isfinite(p).all(),'power fraction')
            ref[key]=p[:,0]
    rows=[]
    for i in range(24):
        for a in 'HD':
            def vector(tag):
                return np.stack([pred[f'{i}_{tag}_{a}'],pred[f'{i}_{tag}_{a}L'],ref[i,tag]])
            def append(tag,v,z):
                g,k=tag.split('_')
                r=pearson(z[0],z[2])
                lag=pearson(z[1],z[2])
                require(np.isfinite([r,lag]).all(),'nonfinite correlation')
                rows.append(dict(draw=i,arm=a,geometry=g,carrier=k,view=v,r=r,lag=lag,gain=r-lag,
                                 hit=int(r>=.50 and r-lag>=.20)))
            for c in CELLS:
                x,y=vector(c+'_pos'),vector(c+'_neg')
                for v,h in zip(VIEWS,(x,y,x-y)):
                    append(c,v,h)
            for g in TIMES:
                append(g+'_noise','noise',vector(g+'_noise'))
    require(len(rows)==672,'row count')
    with TABLE.open('x',encoding='utf8',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)
    return rows


def report(rows):
    out={}
    for arm in 'HD':
        by={(r['draw'],r['geometry']+'_'+r['carrier'],r['view']):r for r in rows if r['arm']==arm}
        require(len(by)==336,'draw coverage')
        target,success,med={},[],{}
        for cell in list(CELLS)+[g+'_noise' for g in TIMES]:
            passed=[]
            med[cell]={}
            for v in (VIEWS if cell in CELLS else ('noise',)):
                group=[by[i,cell,v] for i in range(24)]
                med[cell][v]=[median(row[k] for row in group) for k in ('r','lag','gain')]
                passed.append({r['draw'] for r in group if r['hit']})
            if cell in CELLS:
                joint=set.intersection(*passed)
                success.append(joint)
                target[cell]=dict(zip(VIEWS,map(len,passed)),joint=len(joint))
            else:
                target[cell]=len(passed[0])
        target['stable']=len(set.intersection(*success))
        target['pass']=min(map(len,success))>=20 and target['stable']>=18
        target['median']=med
        target['effects']={}
        for before,after in PAIR_TESTS:
            diff=[by[i,after,'difference']['r']-by[i,before,'difference']['r'] for i in range(24)]
            target['effects'][before+' to '+after]=[median(diff),sum(x<0 for x in diff)]
        out[arm]=target
    return out


def main():
    t=time.monotonic()
    require(not any(p.exists() for p in (SEALED,TABLE,LEDGER)),'existing output')
    paths,ids=validate()
    sig=freeze(paths)
    print('960 scalar tracks frozen',sig,flush=True)
    summary=report(scores(paths,sig))
    empty=[x[2] for x in ids.values()]
    size=sum(p.stat().st_size for p in list(CACHE.iterdir())+[TABLE,SEALED])
    result=dict(summary=summary,seconds=time.monotonic()-t,error=max(x[1] for x in ids.values()),
                empty=[min(empty),median(empty),max(empty)],seal=sig,table=sha(TABLE))
    require(size<511*2**20 and result['seconds']<900,'budget')
    with LEDGER.open('x',encoding='utf8') as output:
        json.dump(result,output,indent=2,allow_nan=False)
    print('S17 done',round(result['seconds'],2),'s')


if __name__=='__main__':
    with threadpool_limits(limits=1), np.errstate(invalid='raise',over='raise',divide='raise'):
        main()
