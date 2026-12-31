"""Finite illustration of the all-length causal observer identity."""
from fractions import Fraction as F
import hashlib
from itertools import product
import s133_verify as prev

R=F(4,5)
SIGNS=(-1,1)


def observer(p,q,truth):
    # Conditional probability that the common observer emits plus.
    assert 0<p<1 and 0<q<1
    return min(p,q)/p if truth==1 else max(q-p,0)/(1-p)


def emit(z,token):
    i,j=token
    return F(9 if i==z else 1,10)*F(4 if j==z else 1,5)


def words(initial,states,trans):
    assert sum(initial.values())==1
    partial=[initial]
    h=hashlib.sha256()
    total=0
    for length in range(1,5):
        following=[]
        mass=0
        for row in partial:
            if length>1:
                row={target:sum(v*trans[src,target] for src,v in row.items()) for target in states}
            for pair in product(SIGNS,repeat=2):
                after={key:value*emit(key[1],pair) for key,value in row.items()}
                p=sum(after.values())
                assert p>0
                mass+=p
                total+=1
                h.update((str(p)+'\n').encode('ascii'))
                following.append(after)
        assert mass==1
        partial=following
    assert total==340
    return h.hexdigest()


def physical(row):
    c,L=row['cap'],row['L']
    f=lambda x:max(-c,min(c,L*x))
    w=c/L
    points=[-F(1),-w,-R/L,F(0),R/L,w,F(1)]
    for x,z in product(points,SIGNS):
        p=(1-f(x))/2
        q=(1-R*z)/2
        a=observer(p,q,1)
        b=observer(p,q,-1)
        assert p*a+(1-p)*b==q
        assert p*(1-a)+(1-p)*b==abs(p-q)
    gap=lambda x:abs(abs(f(x))-R)
    diff=sum((v-u)*(gap(u)+gap(v))/4 for u,v in zip(points,points[1:]))
    assert diff==R*R/L
    # The same positive Markov example on a finite Simpson grid.
    x,weights,signs=zip(*prev.nodes(w))
    g=list(map(f,x))
    v=[a-b/(2*R) for a,b in zip(x,g)]
    states=list(product(range(len(x)),SIGNS))
    initial={(i,signs[i]):weights[i] for i in range(len(x))}
    trans={}
    for i,z in states:
        p,q=(1-g[i])/2,(1-R*z)/2
        for j,k in states:
            alpha=observer(p,q,signs[j])
            dens=1-g[i]*g[j]/R+row['coefficient']*v[i]*v[j]
            trans[(i,z),(j,k)]=weights[j]*dens*(alpha if k>0 else 1-alpha)
        assert sum(trans[(i,z),t] for t in states)==1
        assert sum(trans[(i,z),t] for t in states if t[1]>0)==q
    assert min(trans.values())>=0
    return diff/2,words(initial,states,trans)


def calculations():
    states=[(0,z) for z in SIGNS]
    sharp=words({t:F(1,2) for t in states},states,
        {(i,z):F(1 if i[1]==z[1] else 9,10) for i,z in product(states,repeat=2)})
    rows=[]
    for data in prev.read('s133-bound.csv'):
        if data['kernel']=='matched':
            e,h=physical(data)
            assert sharp==h
            rows.append(dict(cap=data['cap'],L=data['L'],true_excess=data['excess'],
                       first_error=e,uniform_upper=e/(1-R),paired_words=340,word_hash=h))
    assert len(rows)==3
    return rows
