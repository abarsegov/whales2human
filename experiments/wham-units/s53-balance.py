"""Supplementary energy accounting after S53 scoring. No new decisions."""
import csv,json,hashlib
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
NAMES=('EarlyGap','LateGap','CoreOut','CoreWithIn','WideOut','WideWithIn')
MODELS=('Gain','FIR','Drift')


def main():
    def sha(n):
        return hashlib.sha256((ROOT/n).read_bytes()).hexdigest()
    stamp=json.loads((ROOT/'s53-seal.json').read_text())
    ledger=json.loads((ROOT/'s53-ledger.json').read_text())
    assert stamp['fits']==sha('s53-fits.npz') and ledger['seal']==sha('s53-seal.json')
    assert stamp['source']['s52-tracks.npz']==sha('s52-tracks.npz')
    assert ledger['files']['s53-measures.csv']==sha('s53-measures.csv')
    with np.load(ROOT/'s53-fits.npz',allow_pickle=False) as f:
        raw,own,cross=(f[k] for k in ('raw','residual','cross'))
    with np.load(ROOT/'s52-tracks.npz',allow_pickle=False) as f:
        t,refs=f['ticks'].mean(0),f['targets']
    with (ROOT/'s53-measures.csv').open() as f:
        table={(int(w['draw']),w['policy'],w['effect'],w['model'],w['region']):w
               for w in csv.DictReader(f)}
    cells=[]
    for d in range(24):
        use=np.zeros(435,bool)
        for target in refs[d]:
            k=np.argmin(abs(t-88200*target))-12
            use[k:k+15]=True
        assert use.sum()==75
        for p,i,k,v in np.ndindex(2,6,3,2):
            policy=('Matched','Raw')[p]
            key=(d,policy,NAMES[i],MODELS[k])
            view='BE'[v]
            y=raw[d,p,i,v]
            r=own[d,p,i,k,v]
            q=cross[d,p,i,k,v]
            # Energies as sums of squares. Reconcile direct sums and the locked CSVs.
            energies=[]
            for name,mask in [('Full',np.ones(435,bool)),('Tail',use),('Rest',~use)]:
                a,b,c=[float(x[mask]@x[mask]) for x in (y,r,q)]
                assert min(a,b,c)>1e-14
                if name!='Rest':
                    row=table[key+(name,)]
                    assert abs(float(row['rms_'+view])**2*mask.sum()-b)<1e-9
                    assert abs(float(row['retain_'+view])-b/a)<1e-9
                    assert abs(float(row['predict_'+view])-(1-c/a))<1e-9
                energies.append(np.array([a,b,c]))
            full,tail,rest=energies
            assert abs(full-tail-rest).max()<1e-9
            shares=rest/full
            cells.append(dict(effect=NAMES[i],model=MODELS[k],
                              raw_outside=shares[0],residual_outside=shares[1],error_outside=shares[2],
                              predict_outside=1-rest[2]/rest[0],retain_outside=rest[1]/rest[0]))
    assert len(cells)==1728
    out=[]
    for group,members in [('Remote',NAMES[:2]),('Exterior',NAMES[2:])]:
        for model in MODELS:
            subset=[w for w in cells if w['effect'] in members and w['model']==model]
            out.append(dict(group=group,model=model,n=len(subset),**{
                k:float(np.median([w[k] for w in subset])) for k in list(subset[0])[2:]}))
    path=ROOT/'s53-balance.csv'
    if path.exists():
        with path.open() as f:
            saved=list(csv.DictReader(f))
        assert len(saved)==len(out)
        for a,b in zip(saved,out):
            for k,v in b.items():
                assert str(v)==a[k] or (isinstance(v,float) and abs(v-float(a[k]))<1e-10)
    else:
        with path.open('x',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(out[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(out)
    print('PASS 1728 decompositions, 75 short-window and 360 complementary samples')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
