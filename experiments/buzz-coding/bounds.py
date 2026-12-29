"""Bound all continuous recodings with quadratic forms and barycentric subdivision."""
from itertools import combinations_with_replacement
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import forms

PAD = 2e-7  # numerical allowance, percentage points
GOAL = .002
BUDGET = 8192-5  # five arithmetic check calls
DEPTH = 10
ROOT = np.array([[1.,0.,0.], [1.,1.,0.], [1.,0.,1.]])
TRIPLES = [p for p in combinations_with_replacement(range(3),3) if p[0] != p[2]]


def build(blocks):
    r = np.concatenate([b[1] for b in blocks])
    which = np.repeat(np.arange(6),[len(b[1]) for b in blocks])
    masks = np.array([which == i for i in range(6)],float)
    weights = masks / masks.sum(axis=1,keepdims=True)
    total = weights.sum(0)
    w = np.vstack([total, total-weights])
    w *= 100 / (w @ r**2)[:,None]
    matrices = [b[2][k] for k in (0,1) for b in blocks]
    n,d = [np.concatenate(items,axis=0) for items in zip(*matrices)]
    assert np.linalg.eigvalsh(d-np.diag([10.,0.,0.])).min() > -1e-9
    return n,d,w


def cells(v,n,d):
    """Enclose squared error relative to *linear interpolation* of vertex losses."""
    p = v@n@v.T
    q = v@d@v.T
    a = np.diagonal(p,axis1=1,axis2=2)/np.diagonal(q,axis1=1,axis2=2)
    # Residual at lambda minus sum lambda_i a_i. Multiply numerator
    # and denominator by sum(lambda) to get homogeneous cubic controls.
    top = np.zeros(len(n))
    ratio = np.zeros(len(n))
    fail = np.zeros(len(n),bool)
    for i,j,k in TRIPLES:
        # The three cyclic contributions divided by 3 yield the
        # Bernstein coefficients, including when two indices coincide.
        den = q[:,i,j]+q[:,j,k]+q[:,k,i]
        num = (p[:,i,j]-a[:,k]*q[:,i,j] + p[:,j,k]-a[:,i]*q[:,j,k]
               + p[:,k,i]-a[:,j]*q[:,k,i])
        top = np.maximum(top,np.abs(num))
        fail |= den <= 1e-6
        ratio = np.maximum(ratio,np.abs(num)/np.maximum(den,1e-6))
    # The three all-equal indices have zero numerator. If any control
    # is nonpositive, use the Schur lower bound D >= 10 pointwise.
    error = np.where(fail,top/30,ratio)+1e-12
    slack = error*(2*np.max(np.abs(a),axis=1)+error)
    variance = np.ptp(a,axis=1)**2/4
    return a*a, slack, slack+variance


def enclose(v,n,d,w):
    vertices,upper,lower = cells(v,n,d)
    losses = np.column_stack((vertices,upper,lower)).reshape(2,w.shape[1],5)
    z = w@losses
    gain = 100-z[:,:,:3]
    extra, less = z[:,:,3],z[:,:,4]
    # The same coding is applied to recent and older, with identical
    # barycentric weights even in the difference.
    at = np.stack((gain[0],gain[1],gain[0]-gain[1]),axis=1)
    neg = np.stack((extra[0],extra[1],extra[0]+less[1]),axis=1)
    pos = np.stack((less[0],less[1],less[0]+extra[1]),axis=1)
    return at.min(2)-neg-PAD, at.max(2)+pos+PAD, at


def children(v):
    x,y,z = v
    xy,yz,zx = (x+y)/2,(y+z)/2,(z+x)/2
    return [np.array(t) for t in ((x,xy,zx),(y,yz,xy),(z,zx,yz),(xy,yz,zx))]


def guard(blocks, args):
    # Additional deterministic on-panel arithmetic checks, without selection.
    for v in [ROOT]+children(ROOT):
        lo,hi,g = enclose(v,*args)
        for weights in (np.array([.17,.52,.31]),np.array([.5,0.,.5])):
            _,u,w = weights@v
            actual = forms.summary(blocks,u,w)
            assert np.all(actual>=lo) and np.all(actual<=hi)
        for i,(_,u,w) in enumerate(v):
            np.testing.assert_allclose(forms.summary(blocks,u,w),g[:,:,i],atol=1e-9,rtol=0)
    print("Vertex and interior checks passed")


def solve(blocks):
    args = build(blocks)
    guard(blocks,args)
    best_low = np.full((7,3),np.inf)
    best_high = -best_low
    outer_low = best_low.copy()
    outer_high = best_high.copy()
    queue = [ROOT]
    evaluated = finished = 0
    for depth in range(DEPTH+1):
        branch = []
        for v in queue:
            lo,hi,at = enclose(v,*args)
            evaluated += 1
            best_low = np.minimum(best_low,at.min(2))
            best_high = np.maximum(best_high,at.max(2))
            branch.append((v,lo,hi))
        queue = []
        for v,lo,hi in branch:
            unresolved = (np.max(best_low-lo) > GOAL-PAD or
                          np.max(hi-best_high) > GOAL-PAD)
            if unresolved and depth < DEPTH and evaluated+len(queue)+4 <= BUDGET:
                queue.extend(children(v))
            else:
                outer_low = np.minimum(outer_low,lo)
                outer_high = np.maximum(outer_high,hi)
                finished += 1
        if not queue:
            break
    assert not queue and 4*finished == 3*evaluated+1 and evaluated <= BUDGET
    assert np.all(best_low>=outer_low) and np.all(best_high<=outer_high)
    # An attained value supplies the other side of each extremum bracket.
    worst = max(np.max(best_low-outer_low),np.max(outer_high-best_high))+PAD
    print("triangles",evaluated,"leaves",finished,"depth",depth,"widest_pp",f"{worst:.8f}")
    print("omit metric min_lo min_hi max_lo max_hi (percentage points)")
    for j, key in enumerate(["none"]+[x[0] for x in blocks]):
        for k,label in enumerate(("recent","older","recent-older")):
            print(key,label,*(f"{a[j,k]:+.8f}" for a in
                             (outer_low,best_low+PAD,best_high-PAD,outer_high)))


if __name__ == "__main__":
    solve(forms.sample())
