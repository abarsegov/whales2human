"""Independent post-stop checks. Exact cubic integration and integer gate calculations."""
from pathlib import Path
from fractions import Fraction as F
from decimal import Decimal,localcontext
import hashlib,sys,csv,struct,time,json
import numpy as np
P=Path(__file__).resolve().parent


def read(n):
    return json.loads((P/n).read_bytes())


def rows(label):
    with (P/f's138-{label}.csv').open(encoding='ascii',newline='') as f:
        return list(csv.DictReader(f))


def check_trace(data):
    rec=read('s138-layout-preflight.json')
    obs=rec['comparisons'][0]['first_step']
    co=rec['coefficients']
    def rounded(i,j):
        raw=obs['resampled'][i]
        val=(raw-co[j]['mean'])*co[i]['gain']*co[i]['cap']
        return struct.unpack('<f',struct.pack('<f',val))[0]
    left,right=obs['float32']
    assert rounded(0,0)==rounded(1,0)==left
    assert rounded(1,1)==rounded(0,1)==right
    v=np.float32(left)
    steps=0
    while v!=right and steps<1000:
        v=np.nextafter(v,np.float32(right))
        steps+=1
    assert v==right and steps==data['steps']==31
    assert float(abs(F(left)-F(right)))==data['absolute']
    assert co[1]['mean']-co[0]['mean']==data['mean_change']
    n=0
    for d in range(8):
        for p in 'LSJN':
            for level in ([0] if p=='N' else [-9,-3,-1,1,3,9]):
                for r in range(2):
                    if n==rec['ordinal']:
                        assert (d,p,level,r)==tuple(data[k] for k in ('batch','sweep','level','slot'))
                    n+=1
    assert n==304
    for k,ix in zip([0,3],obs['original']):
        block,sample=divmod(ix,441)
        order=[*range(29+k,681+k),*range(1,18),*range(981,998)]
        assert 441*order.index(block)+sample==obs['aligned']==data['aligned']


def curve(x,l,h):
    # Simpson quadrature is exact on each cubic piece.
    def slope(t):
        u=min(F(1),max(F(0),(t-l)/(h-l)))
        return 1+4*(1-u)**2*(1+2*u)
    knots=sorted({F(0),abs(x),min(l,abs(x)),min(h,abs(x))})
    y=sum((b-a)*(slope(a)+4*slope((a+b)/2)+slope(b))/6 for a,b in zip(knots,knots[1:]))
    return -y if x<0 else y


def exact():
    a=F(1,16)
    x=[i*a for i in (-9,-3,-1,1,3,9)]
    f=[curve(z,3*a/4,a) for z in x]
    near=[curve(z,a,5*a) for z in x]
    j=[v+(F(3,4) if v>0 else -F(3,4)) for v in x]
    u=[abs(f[3+i]-f[2-i]) for i in range(3)]
    v=[f[4]-f[3],f[5]-f[4]]
    assert (u[0],u[1],*v)==(9*a,13*a,2*a,6*a)
    assert 3*u[0]>2*u[1] and u[0]>2*v[0] and 2*u[1]>3*v[1]
    assert 3*(8*a)==2*(8*a+4*a)
    lower=(j[3]-j[2]-5*2*a)/2
    assert max(abs(s-t) for s,t in zip(near,j))==lower==F(1,2)
    middle=[(s+t)/2 for s,t in zip(near,j)]
    for values in [near,j]:
        assert max(abs(s-t) for s,t in zip(middle,values))==lower/2
    cut=(j[3]-j[2]+10*a)/2
    assert j[3]-j[2]-lower==cut==10*a+lower
    with localcontext() as ctx:
        ctx.prec=65
        smooth=[Decimal(i)/16+Decimal(3*i)/(4*Decimal(i*i+9).sqrt()) for i in (-9,-3,-1,1,3,9)]
        scale=10**7
        for rec in rows('scalar'):
            k=rec['curve']
            values=dict(L=x,S=smooth,J=j,F=f,B=near)[k]
            pts=[s for s in rows('points') if s['curve']==k]
            assert len(pts)==6
            for row,ref,y in zip(pts,x,values):
                assert F(row['x'])==ref and abs(float(row['delay'])-float(y))<1.e-14
            def dist(i,b):
                return F(round(abs(values[b]-values[i])*scale),scale)
            p,q,r=(dist(i,5-i) for i in [2,1,0])
            m=(dist(1,2)+dist(3,4))/2
            w=(dist(0,1)+dist(4,5))/2
            assert [F(rec[label]) for label in ('c1','c3','c9','s1','s3')]==[p,q,r,m,w]
            choice='A'
            if p>2*q/3 and p>2*m and q>3*w/2:
                choice='J'
            if p<q/2 and p<2*m:
                choice='G'
            assert choice==rec['call']
    return dict(closest_gap=float(lower),shared_radius=float(lower/2),midpoint=list(map(float,middle)),
                central_threshold=float(cut))


def main():
    start=time.process_time()
    data=read('s138-diagnostic.json')
    for key in ('pins','checks','scalar_tables'):
        for n,h in data[key].items():
            assert hashlib.sha256((P/n).read_bytes()).hexdigest()==h
    check_trace(data['rejection'])
    assert len(rows('scalar'))==5 and len(rows('points'))==30
    assert exact()==data['physical_ms']
    print('PASS S138 nextafter, mean exchange, rational witnesses, high precision controls and overlap',
          'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    main()
