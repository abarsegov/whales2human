"""S40 descriptive trace after verification. Read only the original HH fits and masks."""
import csv, sys
from collections import Counter
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s40_lock import POLICIES, check


def load(policy):
    folder=ROOT/('s40-'+policy)
    with (folder/'s40-prefix-views.csv').open(encoding='utf8',newline='') as f:
        rows={(r['case'],int(r['draw']),r['view']):r for r in csv.DictReader(f) if r['path']=='HH'}
    with np.load(folder/'s40-tracks.npz',allow_pickle=False) as data:
        assert data['arms'][0]=='H-G'
        ix={(c,int(d),v):i for i,(c,d,v) in enumerate(zip(data['case'],data['draw'],data['view']))}
        keep=data['keep'][:,0].astype(bool)
        sign=data['pred'][:,0,:,1]>=0
        return rows,ix,keep,sign,data['ticks']


def main():
    check()
    a,b=map(load,POLICIES)
    assert np.array_equal(a[4],b[4]) and set(a[0])==set(b[0]) and len(a[0])==384
    views=('A','B','E','F')
    out=[]
    for c in ('Binary','M0','M2','Uniform'):
        for d in range(24):
            keys=[(c,d,v) for v in views]
            before,after=[all(int(z[0][key]['prefix_fit']) for key in keys) for z in (a,b)]
            for key in keys:
                left,right=a[0][key],b[0][key]
                ma,mb=(z[2][z[1][key]] for z in (a,b))
                sa,sb=(z[3][z[1][key]] for z in (a,b))
                same=np.array_equal(ma,mb)
                flips=int(np.sum((sa!=sb)&ma&mb))
                def choice(r):
                    return '/'.join(r[k] for k in ('k','a','q'))
                fit=(int(left['prefix_fit']),int(right['prefix_fit']))
                if same and not flips:
                    assert choice(left)==choice(right) and fit[0]==fit[1]
                out.append(dict(case=c,draw=d,view=key[2],projected_draw=int(before),intact_draw=int(after),
                                projected_fit=fit[0],intact_fit=fit[1],same_mask=int(same),
                                moved_frames=int(np.sum(ma^mb)),changed_common_signs=flips,
                                projected_choice=choice(left),intact_choice=choice(right)))
    target=ROOT/'s40-trace.csv'
    if not target.exists():
        with target.open('x',encoding='utf8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=tuple(out[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(out)
    with target.open(encoding='utf8',newline='') as f:
        assert list(csv.DictReader(f))==[{k:str(v) for k,v in row.items()} for row in out]
    for c in ('Binary','M0','M2','Uniform'):
        subset=[r for r in out if r['case']==c]
        changes=[r for r in subset if r['projected_fit']!=r['intact_fit']]
        counts=Counter((r['same_mask'],r['changed_common_signs']) for r in changes)
        print(c,'changed masks',sum(1-r['same_mask'] for r in subset),'fit changes',len(changes),dict(counts))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
