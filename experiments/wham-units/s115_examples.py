"""Analytic rank and other-placement fixtures. No simulated panels."""
from pathlib import Path
import sys,itertools
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s115_score import measure,rates,prev


def test():
    y=np.broadcast_to((np.arange(30)-14.5)[None,:,None],(48,30,2)).copy()
    a=abs(y)
    r,d,info=measure(a,y)
    assert np.allclose([r['A'],r['W']],[420/435,120/135])
    assert r['minimum']==135 and r['n']==135*48 and len(d)==12
    assert measure(a,70-3*y,info)[0]==r
    b=measure(-a,y)[0]
    assert b['A']==-r['A'] and b['W']==-r['W']
    assert rates(b,.5)==rates(r,.5)
    assert measure(a,np.ones_like(y))[0]['W']==0
    altered=y.copy()
    altered[24:]=0
    alt=measure(a,altered)[0]
    assert alt['A']==0 and alt['train']==r['train']
    # Change held-out scores at placement one only.
    varied=a.copy()
    varied[24:,:,1]=np.roll(varied[24:,:,1],4,axis=1)
    row,_,(labels,_)=measure(varied,y)
    assert np.array_equal(prev.anchors(varied),prev.anchors(a))
    vals=[]
    for mode in [0,1]:
        means=[]
        for j in range(2):
            pairs=[(u,v) for u,v in itertools.combinations(range(30),2)
                   if labels[24,u,j^mode]==labels[24,v,j^mode]]
            means.append(np.mean([np.sign((varied[24,u,j]-varied[24,v,j])*(a[24,u,j]-a[24,v,j]))
                                  for u,v in pairs]))
        vals.append(np.mean(means))
    assert abs(vals[1]-row['W'])<1.e-12 and abs(vals[0]-row['W'])>.01
    z=np.linspace(-1.25,1.25,30)
    p=prev.cdf(z)
    q=prev.inverse(p)
    assert np.max(abs(z-q))<=2.e-8
    def place(v):
        return prev.normalize(np.broadcast_to(v[None,:,None],y.shape))
    proxy=place(p)
    key=measure(place(z),proxy)
    assert measure(place(q),proxy,key[-1])[0]==key[0]
    print('PASS S115 ranks, ties, split, other-placement groups, affine invariance and coupling')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    test()
