"""Hand-built S114 fixtures. No archived or calibration panels."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s114_score import anchors,detector,classify,normalize,inverse,cdf,wilson


def test():
    ideal=np.broadcast_to(np.repeat([-1.,0.,1.],10)[None,:,None],(48,30,2)).copy()
    row,labels,*_=detector(ideal)
    assert row['fire']==1 and row['agreements']==720 and row['draws']==12
    assert row['L00']==row['R00']==row['L01']==row['R01']==240
    assert np.array_equal(classify(np.array([-.5,.5]),anchors(ideal)),[1,2])
    assert np.array_equal(detector(-ideal)[1],2-labels)
    changed=ideal.copy()
    changed[24:]=0
    assert np.array_equal(anchors(changed),anchors(ideal))
    gate=detector(changed)[0]
    assert gate['agreements']==720 and gate['draws']==0 and gate['fire']==0
    changed[24:]=np.linspace(-1.5,1.5,30)[None,:,None]
    gate=detector(changed)[0]
    assert gate['recurrence']==1 and gate['valleys']==0
    shifted=ideal.copy()
    shifted[24:30,:,1]*=-1
    assert detector(shifted)[0]['draws']==9 and detector(shifted)[0]['fire']==1
    shifted[30,:,1]*=-1
    assert detector(shifted)[0]['draws']==8 and detector(shifted)[0]['fire']==0
    mark=ideal.copy()
    mark[24:,0:5,:]=np.array([-1.,-.875,-.625,-.375,-.125])[None,:,None]
    a=detector(mark)[0]
    assert (a['L00'],a['V00'],a['R00'])==(168,48,264)
    assert (a['L11'],a['V11'],a['R11'])==(240,0,240)
    assert np.allclose(normalize(ideal*3+8),normalize(ideal))
    ps=np.linspace(1.e-6,1-1.e-6,101)
    x=inverse(ps)
    assert np.allclose(x,-x[::-1],atol=1.e-9) and np.all(np.diff(x)>0)
    assert np.max(abs(cdf(x)-ps))<=1.e-12
    assert np.allclose(wilson(0,256),[0.,3.841458820694124/(256+3.841458820694124)])
    print('PASS S114 split, occupancy, recurrence, ties, exact levels, valley endpoints and calibration')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    test()
