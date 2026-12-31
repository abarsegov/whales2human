"""FL173. Enforce one latent follow-up history across nested comparisons."""
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from bounds import setup,grid,nested,extreme


def run(p,panels,args):
    full,sub = panels['all'],panels['screened']
    calls,wear,_,_ = args
    a,b = p.weights(full),p.weights(sub)
    assert set(b)<=set(a) and len(a)==len(full) and len(b)==len(sub)
    assert len({(c.b,c.j) for c in full})==len(full)
    assert all(b[c]>=a[c] for c in b)
    A,lo,hi = p.tally(full)
    B,low,high = p.tally(sub)
    print('observed B - A',p.fmt(B-A),'naive endpoints',p.fmt(low-hi),p.fmt(high-lo))
    opened = [c for c in full if c.status=='declared_end']
    print('unresolved shared / full only',sum(c in b for c in opened),sum(c not in b for c in opened))
    coeff = {c:b.get(c,F(0))-a[c] for c in opened}

    # First evaluate every distinct turning point, including the null option.
    lower,upper = B-A,B-A
    for c,k in coeff.items():
        knots = [t for t in (0,c.own,c.own+c.increment,550) if 0<=t<=550]
        values = [k*F(c.difference(t)) for t in knots]+[F(0)]
        lower += min(values)
        upper += max(values)
    for sign,target in [(-1,lower),(1,upper)]:
        point = {c:(550 if k*sign>=0 else 0) for c,k in coeff.items()}
        selected = {c:t for c,t in point.items() if coeff[c]*sign*F(c.alternate_difference(t))>0}
        assert nested(sub,selected)-nested(full,selected)==target
    print('same answers, relaxed endpoints',p.fmt(lower),p.fmt(upper))

    opts = grid(p,full,*args)
    kept = grid(p,sub,*args)
    assert {c:gs for c,gs in opts.items() if c in b}==kept
    def check(name,selected):
        p.verify_completion([(0,c,g) for c,g in selected.items()],calls,wear)
        assert all(g in opts[c] for c,g in selected.items())
        u,v = nested(full,selected),nested(sub,selected)
        delta = B-A+sum(coeff[c]*F(c.difference(g)) for c,g in selected.items())
        assert delta==v-u and lower<=delta<=upper
        print(name,len(selected),p.fmt(u),p.fmt(v),p.fmt(delta))
        return u,v,delta

    print('assignment n A B B-minus-A')
    check('absent',{})
    for label,sign in [('smallest',-1),('largest',1)]:
        best = {}
        bound = B-A
        for c,gs in opts.items():
            choices = [(coeff[c]*F(c.difference(g)),g) for g in gs]+[(F(0),None)]
            val,g = max(choices,key=lambda pair:sign*pair[0])
            if val:
                best[c] = g
            bound += val
        assert check(label,best)[2]==bound
    for label,cases,choices,sign,k in [('reverse_full',full,opts,1,3),('reverse_screen',sub,kept,-1,15)]:
        selected = {c:g for _,c,g in extreme(p,cases,choices,sign)[:k]}
        u,v,_ = check(label,selected)
        assert (u>0 if sign==1 else v<0)
    print('strict order under relaxed model',lower>0)


if __name__=='__main__':
    run(*setup(*map(Path,sys.argv[1:])))
