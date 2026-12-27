"""S44. Prespecified temporal diagnostics and mark sensitivity after decision lock.
Use all paired frames. No lag alignment, fitted regression or peak selection.
"""
from pathlib import Path
import sys,json
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s44_repeat import digest,verify_chain,correlation,ARMS
from s44_pairs import read,index,write


def main():
    verify_chain()
    ledger=json.loads((ROOT/'s44-ledger.json').read_text())
    assert digest('s44-truth.csv')==ledger['outputs']['s44-truth.csv']
    truth=index(read('s44-truth.csv'),('draw','case','region'))
    with np.load(ROOT/'s44-tracks.npz',allow_pickle=False) as f:
        rows={(int(d),str(c),str(v)):k for k,(d,c,v) in enumerate(zip(f['draw'],f['case'],f['view']))}
        assert tuple(f['arms'])==ARMS and len(rows)==960
        pred,ticks=f['pred'],f['ticks']
    assert ticks[2,-1]==-1 and np.all(ticks[1,1:]-ticks[2,:-1]==3000000)
    data=[]
    for d in range(24):
        r,u=(truth[str(d),case,'Prefix'] for case in ('Random','Uniform'))
        assert r['samples']==u['samples']
        changed=sum(x!=y for x,y in zip(r['signs'].split(),u['signs'].split()))
        b=pred[rows[d,'Random','B'],:,1:]
        e=pred[rows[d,'Random','E'],:,:-1]
        alt=pred[rows[d,'Uniform','B'],:,1:]
        assert b.shape==e.shape==alt.shape==(4,459,2)
        power=e[2,:,0]
        slope=power[4:-2]-power[2:-4]
        for a,name in enumerate(ARMS):
            y=b[a,:,1]
            # Common central 453 samples for every lag, no wrapping or fitting.
            lag={f'lag{k:+d}':correlation(y[3:-3],power[3+k:456+k]) for k in range(-3,4)}
            delta=alt[a,:,1]-y
            ratio=np.std(delta)/np.std(y)
            assert np.isfinite(ratio)
            data.append(dict(draw=d,arm=name,changed=changed,**lag,
                             slope=correlation(y[3:-3],slope),contrast=correlation(y,e[2,:,1]),
                             intervention=ratio))
    assert len(data)==96
    fields=list(data[0])[3:]
    out=[]
    for arm in ARMS:
        group=[r for r in data if r['arm']==arm]
        assert len(group)==24
        out.append(dict(arm=arm,**{k:float(np.median([r[k] for r in group])) for k in fields}))
    write('s44-profile.csv',data)
    write('s44-profile-summary.csv',out)
    print('PASS fixed temporal profile and contrast intervention on 96 paired records')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
