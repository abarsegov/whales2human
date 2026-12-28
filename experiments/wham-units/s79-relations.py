"""S79. Descriptive, label-invariant accounting of changed and stable event relations."""
from pathlib import Path
import sys,json,csv
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s79_source import sha,parameters,polarity,ARMS


def summarize():
    ledger=json.loads((ROOT/'s79-ledger.json').read_text())
    assert sha(ROOT/'s79-locked.json')==ledger['lock']
    assert all(sha(ROOT/n)==h for n,h in ledger['files'].items())
    with (ROOT/'s79-records.csv').open(newline='') as f:
        data={(v['arm'],v['mode'],v['case'],int(v['draw']),int(v['receiver'])):v for v in csv.DictReader(f)}
    assert len(data)==8064
    out={}
    first,second=np.triu_indices(30,1)
    for a in ARMS:
        out[a]={}
        for m in ('V4','K4'):
            out[a][m]={}
            for base,alt in [('Match','Swap'),('Sharp','Switch')]:
                draws=[]
                for d in range(24):
                    both=[]
                    for r in range(2):
                        i,j=[data[a,m,c,d,r] for c in (base,alt)]
                        if not i['bits'] or not j['bits']:
                            continue
                        rank=parameters(d,r)[1][2]
                        f=polarity(d,rank)
                        x,y=[np.array(list(v['bits'])) for v in (i,j)]
                        assert len(x)==len(y)==30 and int(i['valid']) and int(j['valid'])
                        changed=f[first]!=f[second]
                        observed=(x[first]==x[second])!=(y[first]==y[second])
                        assert changed.sum()==224 and len(changed)==435
                        hit=int(np.sum(observed&changed))
                        kept=int(np.sum(~observed&~changed))
                        # A second count using the numbers of differing events in each subset.
                        n=int(np.sum((x!=y)&(f==-1)))
                        k=int(np.sum((x!=y)&(f==1)))
                        assert hit==n*(16-k)+(14-n)*k and kept==211-n*(14-n)-k*(16-k)
                        both.append([hit,kept])
                    if len(both)==2:
                        draws.append(np.mean(both,axis=0))
                out[a][m][base]=dict(complete=len(draws),median_changed=float(np.median(np.array(draws)[:,0])) if draws else None,
                                      median_stable=float(np.median(np.array(draws)[:,1])) if draws else None)
    return dict(scope='Descriptive only. Counts of unordered event pairs within recording, averaged by draw. No new decisions.',
                changed=224,stable=211,counts=out)


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    values=summarize()
    path=ROOT/'s79-relations.json'
    if sys.argv[1:]:
        assert values==json.loads(path.read_text())
    else:
        with path.open('x') as f:
            json.dump(values,f,indent=2,allow_nan=False)
    print('PASS S79 changed and stable event relations')
