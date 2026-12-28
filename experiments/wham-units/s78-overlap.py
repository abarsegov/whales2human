"""Exploratory within-recording sign agreement after scoring. No new decisions."""
import csv,itertools,sys,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s78_source import sha,ARMS
CASES=('X','Match','Rank','Smooth','Sharp')
MODES=('K4','V4')


def read():
    ledger=json.loads((ROOT/'s78-ledger.json').read_text())
    for n,h in ledger['files'].items():
        assert sha(ROOT/n)==h
    lock=ROOT/'s78-locked.json'
    archive=ROOT/'s78-predictions.npz'
    seal=ROOT/'s78-seal.json'
    source=ROOT/'s78-truth.json'
    assert sha(lock)==ledger['lock']
    assert json.loads(lock.read_text())==dict(predictions=sha(archive),seal=sha(seal))
    assert json.loads(seal.read_text())['truth']==sha(source)
    meta=json.loads(source.read_text())
    with np.load(archive,allow_pickle=False) as f:
        sign=f['candidate']
        ptr=f['candidate_ptr']
        groups=f['groups']
    table={}
    for i,g in enumerate(groups):
        row=meta[g[0,0]]
        if row['case'] not in CASES:
            continue
        key=row['draw'],row['receiver'],row['case']
        assert key not in table
        table[key]=(i,row['samples'],row['identity'])
    assert len(table)==24*2*len(CASES)
    with (ROOT/'s78-records.csv').open(newline='') as f:
        records={(int(v['draw']),int(v['receiver']),v['case'],v['arm'],v['mode']):v for v in csv.DictReader(f)}
    assert len(records)==6048
    return sign,ptr,table,records


def compute():
    sign,ptr,table,records=read()
    result={}
    for j,a in enumerate(ARMS):
        result[a]={}
        for k,mode in enumerate(MODES):
            pairs={}
            for x,y in itertools.combinations(CASES,2):
                same=[]
                summary=dict(both=0,first_only=0,second_only=0,neither=0)
                for d in range(24):
                    def labels(r,c):
                        index=14*table[d,r,c][0]+2*j+k
                        v=sign[ptr[index]:ptr[index+1]]
                        record=records[d,r,c,a,mode]
                        assert bool(len(v))==bool(int(record['candidate']))
                        return v if int(record['valid']) else []
                    good=[all(int(records[d,r,c,a,mode]['candhit']) for r in (0,1)) for c in (x,y)]
                    summary[['neither','first_only','second_only','both'][int(good[0])+2*int(good[1])]]+=1
                    totals=[]
                    for r in (0,1):
                        assert table[d,r,x][1:]==table[d,r,y][1:]
                        u,v=labels(r,x),labels(r,y)
                        if len(u) and len(v):
                            assert len(u)==len(v)==30
                            hits=int(np.sum(u==v))
                            totals.append(max(hits,30-hits))
                    if len(totals)==2:
                        same.append(totals)
                summary.update(comparable=len(same),identical=sum(min(t)==30 for t in same),
                               at_least_26=sum(min(t)>=26 for t in same),
                               median_mean_count=float(np.median(np.mean(same,axis=1))) if same else None)
                assert sum(summary[z] for z in ('both','first_only','second_only','neither'))==24
                pairs[x+'-'+y]=summary
            result[a][mode]=pairs
    return dict(scope='Descriptive after lock. Paired recordings share nuisance and sign order. No selection.',
                pair_signs=result)


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    values=compute()
    path=ROOT/'s78-overlap.json'
    if sys.argv[1:]:
        assert json.loads(path.read_text())==values
    else:
        with path.open('x') as f:
            json.dump(values,f,indent=2,allow_nan=False)
    print('PASS post-score agreement across ten pairs of signal conditions, seven arms and both pooling methods')
