"""Exact arithmetic for s5-limits.md. No simulation, fitting or data access."""
from fractions import Fraction as F
from math import cos, pi, isclose, exp, log


def verify(ok):
    if not ok:
        raise ArithmeticError('counterexample check failed')


def frozen(values, expected):
    a, b, c = values
    s = (c-a)/c
    r = (c-2*b+a)/(c-a)
    verify((s,r)==expected and s>F(1,10) and r<F(1,8))
    print('V', *(str(x) for x in values), 'S', s, 'R', r, '=> switched')


def main():
    p = F(3,4)
    # For harmonics 1 and 2 the mean cosine over the refreshed vertices is zero.
    for h in (1,2):
        refresh = sum(cos(2*pi*h*j/8) for j in range(8))/8
        verify(isclose(refresh, 0, abs_tol=1e-12))
        for k in range(1,41):
            jump = p**k
            continuous = p**(k*h*h)
            verify(isclose(float(continuous),exp(k*h*h*log(float(p))),rel_tol=1e-12))
            if h==1:
                verify(jump==continuous)
            else:
                verify(jump>continuous)
    frozen([2*(1-p**k) for k in (1,2,3)], (F(21,37), F(-1,7)))
    print('second harmonic at one bin', p, p**4)
    v = []
    for k in range(41):
        overlap = F(len(set(range(4)).intersection(range(k,k+4))), 4)
        same_block = F(sum((start+k)//4==0 for start in range(4)), 4)
        verify(overlap==same_block==max(1-F(k,4),0))
        v.append(2*(1-overlap))
    frozen(v[1:4], (F(2,3),F(0)))


if __name__ == '__main__':
    main()
