"""FL143. Necessary ray separation under the constant-velocity explanation."""
from fractions import Fraction as Q
from math import acos,cos,degrees,hypot,radians
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from period import C,V,balanced,evaluate,inventory,groups
from straight import intercept,trace,upper,check


def limiting(x,z,pick):
    d = upper(x,z,pick)
    delta = z-x-4*pick
    assert delta>0
    q = (2*d+V*delta)/(2*d+C*delta)
    # Strict q<1 also excludes a zero outer ray, since equality in the
    # triangle inequality would then give a ratio of 1.
    assert 0<q<1
    right_angle_excluded = 2*q*q<1
    return q,right_angle_excluded,d*(1+Q(V,C))


def vector(w,s,r,p,x,z):
    a = [w[j]+s[j]*p-r[j]*x for j in range(2)]
    b = [w[j]-s[j]*p+r[j]*z for j in range(2)]
    la,lb = hypot(*a),hypot(*b)
    assert min(la,lb)>0
    total = [u+v for u,v in zip(a,b)]
    assert abs(la+lb-2*hypot(*w)-C*(z-x))<1e-8
    assert max(abs(total[j]-2*w[j]-r[j]*(z-x)) for j in range(2))<1e-11
    dot = sum(u*v for u,v in zip(a,b))
    theta = degrees(acos(max(-1,min(1,dot/(la*lb)))))
    assert cos(radians(theta/2))<=hypot(*total)/(la+lb)+1e-9
    assert hypot(*total)<=2*hypot(*w)+V*(z-x)+1e-9
    return theta


def fixtures():
    total = 0
    for d in [3,75,500]:
        for w in [(d,2*d),(0,d),(d,-d)]:
            for s in [(-V,0),(3,-4),(0,0)]:
                for r in [(0,0),(4,3),(V,0)]:
                    x,z = trace(2,w,s,r)
                    if z-x<1e-8:
                        continue
                    angle = vector(w,s,r,2,x,z)
                    q,flag,_ = limiting(Q(x),Q(z),Q(0))
                    assert angle+1e-6>=2*degrees(acos(float(q)))
                    assert not flag or angle>90
                    total += 1
    print('nondegenerate synthetic bounds verified',total)


def main(path):
    fixtures()
    seq = inventory(groups(path))
    for err in (Q(0),Q(1,2000)):
        totals = []
        print('pick_ms',float(err*1000),'date role closest, necessary degrees,',
              'constructed, one endpoint, excludes 90, simultaneous upper m')
        for (date,v),row in zip(seq,evaluate(seq,err)):
            if not row[5]:
                continue
            a,b,c = [m.time for m in v[1::2]]
            x,z = b-a,c-b
            u,w = balanced(x,z,err)
            p,d = intercept(u,w)
            q,flag,sup = limiting(x,z,err)
            lower = 2*degrees(acos(float(q)))
            actual = vector((0,float(d)),(-V,0),(V,0),float(p),float(u),float(w))
            assert actual>=lower and (lower>90)==flag
            other = check(x,z,err)[2]
            solo = '-'
            if other is not None:
                sing = vector((0,float(other)),(-V,0),(0,0),float((u+w)/2),float(u),float(w))
                assert sing>=lower
                solo = '%.6f'%sing
            print(date,row[1],abs(row[2]-Q('21.9'))<Q(1,10000),
                  '%.6f %.6f'%(lower,actual),solo,flag,'%.8f'%float(sup))
            totals.append(flag)
        assert len(totals)==4
        print('right angle or less excluded',sum(totals),'of',len(totals))
    print('range, direction and exact right-angle checks passed')


if __name__=='__main__':
    main(Path(sys.argv[1]))
