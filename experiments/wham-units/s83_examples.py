"""S83 engineering. No archive input."""
import itertools,sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
import s83_score as s
import s83_verify as v
from s83_lock import answers
from s80_source import parameters,polarity


def gram(x):
    f=x-x.mean(0)
    g=f@f.T
    return g/np.linalg.norm(g)


def moments():
    # Exhaust all 5! permutations for weights on one sign group and zero elsewhere.
    p=np.array(list(itertools.permutations(range(5))))
    i,j=np.triu_indices(5,1)
    u=np.arange(1,31)
    design=(i,j,np.sign(p[:,j]-p[:,i]))
    for k in range(9):
        w=np.zeros((30,30),np.int32)
        w[i,j]=np.random.default_rng(k).integers(-15,16,len(i))
        _,ref,q=s.reference(w,design,u)
        expected=np.array([sum(int(w[a,b])*(1 if order[a]<order[b] else -1) for a,b in zip(i,j)) for order in p])
        assert np.array_equal(ref,expected) and expected.sum()==0
        assert q['variance3']*120==3*sum(int(t)**2 for t in expected)


def main():
    moments()
    d=24
    u=parameters(d,0)[1][2]
    r=np.sign(u)-u
    a=np.sign(u)
    b=a*polarity(d,u)
    gen=np.random.default_rng(83)
    idx=gen.permutation(30)
    for y in (u[:,None],a[:,None],gen.normal(size=(30,5)),np.eye(30)):
        g=gram(y)
        x=np.linalg.eigh(g)[1][:,-1]
        z=answers(g,x)
        assert np.array_equal(z,v.independent(g,x))
        reordered=answers(g[np.ix_(idx,idx)],-x[idx])
        assert np.array_equal(z,s.canonical(reordered,idx))
    assert (answers(gram(np.eye(30)),np.empty(0))==-1).all()
    assert answers(np.empty((0,0)),np.empty(0)).shape==(3,0)
    assert answers(gram(np.array([[0.],[1e-12],[1.]])),np.empty(0))[:,0].tolist()==[-1,-1,2]
    y,w=s.middle(u),s.middle(r)
    perm=v.shuffled(d,u)
    design=s.shuffle_design(d,u)
    for number in range(7):
        choices=np.repeat(np.stack([y,w,y,y])[:,None,:],2,axis=1)
        if number in (1,2):
            k=number+1
            choices[[1,k]]=choices[[k,1]]
        elif number==3:
            choices[:]=np.stack([w,y,w,w])[:,None,:]
        elif number==4:
            choices[:]=-1
        elif number==5:
            choices[:,1]=np.stack([w,y,w,w])
        elif number==6:
            choices[:,1,:,] = np.where(gen.random((4,4060))<.25,-1,choices[:,1])
        p,sim=s.linear(choices,u,design)
        other,test=v.linear(choices.transpose(1,0,2),u,r,perm)
        assert np.array_equal(sim,test)
        v.compare(p,other)
        if number==0:
            assert p['actual']==3150 and p['passed'] and p['commonCorrect']==910
        elif number in (1,2):
            assert p[('shamPhase','shamBack')[number-1]]==3150 and not p['passed']
        elif number==3:
            assert p['actual']==-3150 and p['k']==4095 and not p['passed']
        elif number in (4,5):
            assert not p['actualF'] and not p['actualO'] and not p['passed']
    def picks(x):
        return answers(gram(x[:,None]),np.empty(0))[2]
    y,w=picks(a),picks(b)
    mat=np.repeat(np.stack([y,w,y,y])[:,None,:],2,axis=1)
    p=s.binary(mat,a,b)
    assert p['actual']==1680 and p['binaryStable']==742
    v.compare(p,v.binary(mat.transpose(1,0,2),a,b))
    mat=np.repeat(np.stack([y,picks(u),picks(np.tanh(8*np.pi*u))])[:,None,:],2,axis=1)
    v.compare(s.proximity(mat,a),v.prox(mat.transpose(1,0,2),a))
    rows=[]
    close=[]
    for d in range(24):
        for arm in s.ARMS:
            for method in ('full','axis'):
                k=int(arm in ('U','H') and d<20)
                rows.append(dict(draw=d,arm=arm,method=method,complete=1,noise=0,passed=k,tailOK=k,effectOK=k,specific=k))
            close.append(dict(draw=d,arm=arm,noise=0,swapReady=1,compareReady=1))
    result=s.summary(rows,close)
    v.compare(result,v.summaries(rows,close))
    assert result['decision']['full']['H'] and not result['decision']['full']['shared']
    for p in rows:
        if p['arm']=='U' and p['draw']==19:
            p['passed']=0
    result=s.summary(rows,close)
    assert not result['decision']['axis']['control'] and not result['decision']['full']['H']
    print('PASS exhaustive reference variance, shams, ties, identity, all switches and controls')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
