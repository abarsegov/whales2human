"""Frozen S10 decisions. Calibration and proposals are sealed before truth replay."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[key]='1'
import sys
from pathlib import Path
import time
import json
import csv
import hashlib
from statistics import median
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import numpy as np
from threadpoolctl import threadpool_limits
from s10_search import search

CACHE=ROOT/'s10_cache'
PICKS=ROOT/'s10-choices.json'
TABLE=ROOT/'s10-table.csv'
LEDGER=ROOT/'s10-ledger.json'
ARMS=('H','D','E')
POSITIVE=('repeat','receiver','earlier')
NEGATIVE=('shuffle','regular','smooth','noise')
CASES=POSITIVE+NEGATIVE
COLLECTOR='957e004db042841fa0bd22c24d446a75f011711450c29faf343c7cc7037ac0de'
SOURCE='a2aad83834725999c7d1bf18c222d5ce58d66deb4d231233497fa572cd1969ef'


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


def sha(x):
    return hashlib.sha256(x).hexdigest()


def verify():
    for name,token in [('s10_source.py',SOURCE),('s10_collect.py',COLLECTOR)]:
        require(sha((ROOT/name).read_text(encoding='utf8').encode())==token,name)
    entries=json.loads((CACHE/'complete.json').read_text())
    ids,raw,interiors={},set(),{}
    expected=[(i,c) for i in range(35) for c in (('shuffle',) if i<19 else CASES)]
    results={}
    for item in entries:
        i,tag,v=item['i'],item['name'],item['view']
        path=CACHE/f'{i:02d}-{tag}-{v}.npz'
        require(item['code']==COLLECTOR and item==json.loads(path.with_suffix('.json').read_text()),
                'stamp mismatch')
        require(sha(path.read_bytes())==item['features'],'feature digest')
        require(ids.setdefault(i,item['matched'])==item['matched'],'unmatched draws')
        require(item['input'] not in raw,'duplicate input')
        raw.add(item['input'])
        require(v=='clean' or (tag=='repeat' and v in POSITIVE[1:]),'view')
        key=i,tag if v=='clean' else v
        if key[1] in ('repeat','earlier'):
            require(interiors.setdefault(i,item['interior'])==item['interior'],'crop shift')
        results[key]=(path,item)
    require(len(raw)==len(results)==131 and set(results)==set(expected)
            and len(set(ids.values()))==35 and len(interiors)==16,'coverage')
    return results,ids


def propose(inputs,start):
    predictions=[]
    cutoff={a:-np.inf for a in ARMS}
    for i in range(35):
        for case in (('shuffle',) if i<19 else CASES):
            path,entry=inputs[i,case]
            with np.load(path,allow_pickle=False) as data:
                require(set(data.files)==set(ARMS),'unexpected fields')
                for arm,d in zip(ARMS,(1280,32,1)):
                    x=data[arm]
                    require(x.shape==(4,40,d) and np.isfinite(x).all(),'input shape')
                    # The search sees just a feature tensor. All candidates use the same code.
                    p=search(x)
                    if i<19:
                        cutoff[arm]=max(cutoff[arm],p['prominence'])
                    row=dict(draw=i,case=case,arm=arm,starts=p['starts'],length=p['length'],
                             peak=p['score'],baseline=p['baseline'],prominence=p['prominence'])
                    predictions.append(row)
        require(time.monotonic()-start<1800,'search budget exceeded')
    for row in predictions:
        row['threshold']=cutoff[row['arm']]
        row['called']=int(row['prominence']>row['threshold'])
    with PICKS.open('x',encoding='utf8') as stream:
        json.dump(predictions,stream,allow_nan=False,indent=2)
    return sha(PICKS.read_bytes())


def score(frozen,ids):
    require(sha(PICKS.read_bytes())==frozen,'choices changed')
    proposals=json.loads(PICKS.read_text())
    from s10_source import record
    truth={}
    for i in range(19,35):
        sample=record(i,'repeat')
        require(sample['matched_digest']==ids[i],'draw mismatch')
        t=sample['truth']
        require(t.shape==(4,2) and np.all(t[:,1]>t[:,0]) and np.all(t>=0) and np.all(t<=40),
                'invalid reference intervals')
        truth[i]=t.tolist()
    for row in proposals:
        row.update(truth='',accurate='',iou='')
        if row['case'] in POSITIVE:
            t=truth[row['draw']]
            row['truth']=' '.join(str(x) for pair in t for x in pair)
            n=0
            overlap=[]
            for first,(a,b) in zip(row['starts'],t):
                end=first+row['length']
                n+=int(abs(first-a)<=2 and abs(end-b)<=2)
                overlap.append(max(0,min(end,b)-max(first,a))/(max(end,b)-min(first,a)))
            row['accurate']=n if row['called'] else 0
            row['iou']=median(overlap) if row['called'] else 0.
        row['starts']=' '.join(map(str,row['starts']))
    return proposals

def summarize(rows):
    out={}
    for arm in ARMS:
        by_case={c:[r for r in rows if r['draw']>=19 and r['arm']==arm and r['case']==c]
                 for c in CASES}
        for g in by_case.values():
            require([r['draw'] for r in g]==list(range(19,35)),'test coverage')
        counts={c:sum(r['called'] for r in by_case[c]) for c in CASES}
        joint=sum(int(a['called'] and not b['called']) for a,b in
                  zip(by_case['repeat'],by_case['shuffle']))
        loc={c:sum(r['accurate']>=3 for r in by_case[c]) for c in POSITIVE}
        iou={c:median(r['iou'] for r in by_case[c]) for c in POSITIVE}
        tests={'matched':joint>=13}
        tests.update({c:counts[c]<=2 for c in NEGATIVE})
        for c in POSITIVE:
            tests[c+'_declared']=counts[c]>=13
            tests[c+'_boundaries']=loc[c]>=12
            tests[c+'_overlap']=iou[c]>=.70
        out[arm]=dict(threshold=by_case['repeat'][0]['threshold'],counts=counts,joint=joint,
                      localized=loc,median_iou=iou,passed=all(tests.values()),
                      failed=[key for key,value in tests.items() if not value])
    return out


def main():
    start=time.monotonic()
    require(not any(p.exists() for p in (TABLE,LEDGER,PICKS)),'existing results')
    inputs,ids=verify()
    sealed=propose(inputs,start)
    print('393 proposals sealed',sealed,flush=True)
    rows=score(sealed,ids)
    require(len(rows)==393,'record count')
    with TABLE.open('x',encoding='utf8',newline='') as stream:
        names=('draw','case','arm','peak','baseline','prominence','threshold',
               'called','length','starts','truth','accurate','iou')
        w=csv.DictWriter(stream,fieldnames=names,lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    result=dict(summary=summarize(rows),choices_sha256=sealed,
                table_sha256=sha(TABLE.read_bytes()),seconds=time.monotonic()-start)
    require(result['seconds']<1800,'time budget exceeded')
    with LEDGER.open('x',encoding='utf8') as stream:
        json.dump(result,stream,indent=2,allow_nan=False)
    print('S10 decisions ready',round(result['seconds'],1),'seconds')


if __name__=='__main__':
    with threadpool_limits(limits=1), np.errstate(over='raise',invalid='raise',divide='raise'):
        main()
