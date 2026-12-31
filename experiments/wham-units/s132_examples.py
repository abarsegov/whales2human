"""Hand checks of the subset and triple weights. No real archive opened."""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from itertools import combinations,product
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s132_core import categories,triangles,win,requirement,law,support
from s132_independent import exact
from s132_verify import threshold
from s132_score import grades


def main():
    patterns=[(1,1,1,0),(1,-1,0,0),(-1,1,0,0),(-1,-1,0,1),(1,0,0,0)]
    g=([0,1,2,3],[10,11,12])
    e=[*combinations(g[0],2),*combinations(g[1],2)]
    block=np.array([patterns[j] for j in (0,0,1,2,3,4,0,0,3)],dtype=np.int64)
    brute=lambda ix:tuple(map(int,block[list(ix)].sum(0)))
    a,k=categories(block)
    assert a==Counter(brute(ix) for ix in combinations(range(9),6)) and k==6
    b,k=triangles(g,e,block)
    sums=[]
    for missing in g[0]:
        sums.append(brute([i for i,pair in enumerate(e) if missing not in pair]))
    assert Counter(sums)==b and k==6
    tiny=categories(block[:2])
    assert tiny[1]==2 and win([tiny])==1
    assert win([categories(block[4:5])])==0
    assert win([tiny,categories(block[3:4])])==0
    assert requirement(24)==20 and all(threshold(i)==requirement(i) for i in range(25))
    rec=(g,e,np.repeat(block[:,None],4,axis=1))
    empty=(([],[]),[],np.zeros((0,4,4),dtype=np.int64))
    records={(d,r):empty for d,r in np.ndindex(24,2)}
    records[0,0]=records[5,0]=records[5,1]=records[21,1]=rec
    for design in ('I','P','C','CP','CT'):
        draws,info=support(records,design)
        assert len(draws)==3 and info['eligible']==0 and info['records']==4
        assert law(records,design,0,draws)==exact(records,design,0)
    # A veto must override even a perfect primary score.
    half=np.zeros((2,2,4,4),int)
    half[:,:,0,:3]=1440
    half[1,:,3,:3]=1440
    wins=np.zeros((2,4,2),int)
    wins[:,0,0]=24
    wins[1,3,0]=24
    veto,passed=grades(dict(draws=24,required=20,eligible=1),half,wins)
    assert veto.tolist()==[False,True] and passed[:,0].tolist()==[True,False]
    print('PASS S132 examples subset multiplicities, event triples, ties and veto')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    main()
