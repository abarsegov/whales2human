"""Post-decision check of signed peak offsets. Directly read S56 times and sealed peaks."""
from pathlib import Path
import csv,json,hashlib,sys
import numpy as np
ROOT=Path(__file__).resolve().parent


def main():
    def verify(n,sha):
        assert hashlib.sha256((ROOT/n).read_bytes()).hexdigest()==sha
    def get(n):
        return json.loads((ROOT/n).read_text())
    verify('s56-seal.json','c5ce00515362c90433370c28b3af2e35c672eae0572cb79e519d593f1d5505ec')
    verify('s56-locked.json','65ad5441ef5fae3e9de5205f5c220213046aaf6587fc982d87a52e632b27e68f')
    old=get('s56-seal.json')
    verify('s56-bank.npz',old['bank'])
    verify('s56-truth.json',old['truth'])
    verify('s56-predictions.json',get('s56-locked.json')['predictions'])
    with np.load(ROOT/'s56-bank.npz',allow_pickle=False) as z:
        ticks=z['ticks']
    q=get('s56-truth.json')
    pred=get('s56-predictions.json')
    with (ROOT/'s57-timing.csv').open(newline='') as f:
        ref={w['arm']:w for w in csv.DictReader(f)}
    out={}
    for arm in ('H','A'):
        clocks=[]
        for i,v in enumerate(('A','B','E','F')):
            parts=[]
            for w in pred:
                row=w['row']
                r=q[row]
                if w['arm']!=arm or r['case']=='Noise' or r['view']!=v:
                    continue
                tr=np.array(r['samples'],np.int64)*88200
                grid=ticks[row]
                dist=np.abs(tr[:,None]-grid[None,:])
                ix=dist.argmin(1)
                tie=(dist==dist.min(1)[:,None]).sum(1)>1
                chosen=np.array(w['peaks'],np.int64)
                assert chosen.shape==ix.shape
                difference=chosen-ix
                delta=grid[chosen]-tr
                assert np.all(abs(delta)<=560*88200)
                parts.append(np.column_stack([tie,difference,delta,grid[ix]-tr]))
            assert len(parts)==192
            values=np.vstack(parts)
            t,d,e,b=values.T
            tab=ref[arm+str(i)]
            assert [int(tab[k]) for k in ('n','earlier','later','different','max_steps')]==[
                len(d),int(sum(d<0)),int(sum(d>0)),int(sum(d!=0)),int(max(abs(d)))]
            ms=e/(16*88200)
            for k,val in [('mae_ms',abs(ms).mean()),('bias_ms',ms.mean()),
                          ('median_ms',np.median(abs(ms))),('p95_ms',np.percentile(abs(ms),95))]:
                assert abs(float(tab[k])-val)<1e-12
            clocks.append(values)
        t,d,e,b=np.vstack(clocks).T
        out[arm]=dict(total=len(d),ties=int(t.sum()),different_at_tie=int(sum((t!=0)&(d!=0))),
                      earlier=int(sum(d<0)),later=int(sum(d>0)),same=int(sum(d==0)),
                      later_without_ties=int(sum((t==0)&(d>0))),bias_ms=float(e.mean()/(16*88200)),
                      grid_bias_ms=float(b.mean()/(16*88200)),mae_ms=float(abs(e).mean()/(16*88200)),
                      grid_mae_ms=float(abs(b).mean()/(16*88200)))
    name=ROOT/'s57-direction.json'
    if sys.argv[1:]==['--check']:
        assert out==get(name.name)
    else:
        assert len(sys.argv)==1
        with name.open('x') as f:
            json.dump(out,f,indent=2)
    print('PASS direct S56 offsets',json.dumps(out))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
