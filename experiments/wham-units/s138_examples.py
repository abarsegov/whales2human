"""Artificial arrays only. No study signals, positions, parameters or random streams."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s138_common import CODE,ROOT,support,pins
from s138_blind import distances,decide
from s138_score import tail,classify,summarize
from s138_verify import verdict,distances as direct


def main():
    for n in CODE:
        if n.endswith('.py'):
            compile((ROOT/n).read_bytes(),n,'exec')
    pins()
    x=np.array([-9,-3,-1,1,3,9],float)/16
    maps=[x,x+.75*x/np.sqrt(x*x+(3/16)**2),x+.75*np.sign(x),
          x+.75*x/np.sqrt(x*x+.001**2)]
    for values,label in zip(maps,[1,1,2,2]):
        z=np.zeros((6,30,2))
        z[:,9,0]=values
        v=distances(z)
        assert np.array_equal(v,direct(z,'H'))
        assert decide(v)==verdict(v.tolist())==(9,1,label)
        v[8]=v[9]
        assert decide(v)==(-1,0,0)
        v[:]=v[9]
        v[9]*=2
        assert decide(v)==(9,0,0)
        v.fill(0)
        v[9]=[6,10,15,1,1,1,1]
        assert decide(v)==(9,1,0)
        v[9]=[6,9,15,1,1,1,1]
        assert decide(v)==(9,1,0)
    assert tail(12)==2517 and tail(13)==697 and tail(0)==65536 and tail(16)==1
    a=np.zeros(2048)
    b=a.copy()
    b[512]=b[1535]=1.
    support(a,b,1024)
    for i in (511,1536):
        c=b.copy()
        c[i]=-0.
        try:
            support(a,c,1024)
        except AssertionError:
            continue
        raise AssertionError('corrupt support')
    dist=np.zeros((5,16,3,2,30,7),int)
    calls=np.ones((5,16,3,2,3),int)
    calls[...,0]=4
    calls[:,:,2,:,2]=2
    mapping=[list(range(3))]*16
    for errors in (0,3,4):
        calls[1,:errors,1,1,0]=5
        rows,good=classify(dist,calls,[4]*16,mapping)
        summ,trials,gate=summarize(good,rows)
        assert len(summ)==45 and len(trials)==16 and gate['joint']==16-errors
        assert gate['passed']==(errors<=3)
    print('PASS S138 graded, switch, steep smooth mimic, ties, ambiguity, diffuse response, site errors, tail and support')


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    main()
