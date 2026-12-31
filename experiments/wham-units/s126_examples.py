"""S126 deterministic toy checks without accessing study records."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s126_lock import choose,aligned,grouped
from s126_score import cell,test


def main():
    a=np.zeros(160000)
    b=a.copy()
    a[4800:108800]=np.arange(104000)
    b[5280:109280]=np.arange(104000)
    assert aligned(a,b)
    b[330]+=1
    assert not aligned(a,b)
    ids=np.arange(40).reshape(2,5,2,2)
    assert grouped(np.arange(40)[:,None],ids)[:,1,3,1,0].tolist()==[33,35]
    s=np.array([[1,-1,1,1,-1,0],[-1,1,-1,1,-1,-1]])[:,None,:]
    strength=np.array([[3,1,2,1,4,1],[1,2,2,5,4,0]])[:,None,:]
    t=-strength
    u=np.ones((1,6))
    x,z=choose(s,strength,t,u)
    assert x[0,0].tolist()==[1,1,0,1,0,0] and z[0].tolist()==[-1,-1,-1,1,1,0]
    assert x[3,0].tolist()==[-1,0,1,1,-1,0]
    assert np.array_equal(x[4],x[0])
    y,w=choose(s[::-1],strength[::-1],t[::-1],u)
    assert np.array_equal(z,w) and np.array_equal(y[[0,2,1,3,4,5]],x)
    summary,choices,by,n=cell(z,x,np.ones_like(z))
    assert n.tolist()==[3] and summary['agreed_errors']==1 and summary['unavailable']==1
    assert choices[0]['score']==5/6 and by[0,0]==5
    assert summary['new_accuracy']==.75 and summary['new_net']==2/6
    summary,choices,_,_=cell(z*0,np.zeros_like(x),np.ones_like(z))
    assert summary['accuracy'] is None and choices[0]['score'] is None
    base=np.full(12,5)
    large=np.array([7]*10+[5]*2)
    assert test(large,base,60)==dict(wins=10,losses=0,ties=2,gain=1/6,p=79/4096,passed=1)
    assert not test(large,base,59)['passed'] and not test(base,base,60)['passed']
    s=np.vstack([np.ones(30),-np.ones(30)])
    v=np.vstack([np.arange(30),np.full(30,14)])
    shifted=choose(s,v,v,s[0])[0][3]
    assert shifted[0]==1 and shifted[15]==-1 and shifted[29]==0
    print('PASS S126 toys for conflicts, crop symmetry, timing, shifted selection and draws')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    main()
