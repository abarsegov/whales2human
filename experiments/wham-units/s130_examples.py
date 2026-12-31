"""Small robustness checks for S130, without reading any archive."""
from pathlib import Path
from fractions import Fraction as F
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s130_lock import cells,match,support
from s130_score import measures,avg,tail,stats,histogram


def main():
    x=np.array([125.,125.,124.,-124.,125.001,250.,250.1,1000.,3000.,5000.])
    assert cells(x).tolist()==[5,5,5,0,6,6,7,7,8,9]
    i,j,t=match(x,0)
    assert list(zip(i,j))==[(0,2),(1,2)] and t==1
    truth=np.array([-2.,-3.,-4.])
    vals=np.array([[[1,2,3],[3,2,1]],[[2,2,3],[2,3,2]],[[2,3,4],[2,3,4]],[[5,5,5],[5,5,5]]])
    grid=histogram(truth,vals,*np.triu_indices(3,1))
    assert grid[0,6]==3 and grid[1,[5,7,6]].tolist()==[1,1,1]
    assert measures(grid[2])==(1,1,1,0) and measures(grid[3])==(0,0,0,0)
    v=measures([0,0,0,0,0,2,0,2,0])
    assert v==(F(1,2),F(1,2),0,0)
    assert stats({d:v for d in range(24)},1)[0]==0
    plus=measures([0]*8+[100])
    minus=measures([1]+[0]*8)
    assert avg([plus,minus])==(0,0,F(1,2),F(1,2))
    assert avg([plus])==plus
    q=np.tile(np.arange(1.,31.),(24,2,1))
    q[:9]=np.arange(301.,331.)
    q[9,0]=np.arange(201.,231.)
    first=support(q)[0]
    assert first['records']==29 and first['draws']==15 and not first['eligible']
    q[6:9]=np.arange(1.,31.)
    assert support(q)[0]['eligible']==1
    assert tail(4,4)==F(1,8) and tail(0,0)==1 and tail(24,24)==F(1,2**23)
    assert tail(24,18)>F(1,100)>tail(24,19)
    assert stats({d:plus for d in range(24)},1)[2]
    assert not stats({d:plus for d in range(24)},-1)[2]
    assert not stats({d:plus for d in range(12)},1)[2]
    assert not stats({},1)[2]
    print('PASS S130 edges, ties, missingness, weighting, controls and sign bounds')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    main()
