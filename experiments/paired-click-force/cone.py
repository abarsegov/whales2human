"""FL50. A and pressure alone, under two different hypotheses for constant z bias."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mechanisms import logs

R = .05
H = np.sqrt(1-R*R)
G = 9.80665


def original():
    rng = np.random.Generator(np.random.PCG64(3996))
    a = rng.uniform(1,5,size=(4,196,2))
    for k in range(2,66):
        a[:,3*k,:] = a[:,3*k-1,::-1]
    u = np.arange(200)/10
    tilt = np.deg2rad(a.ravel()[:,None])*np.sin(np.pi*u)**2
    return logs(np.stack([np.sin(tilt),np.zeros_like(tilt),np.cos(tilt)],axis=-1))[:,0]


def rate(b):
    """First 100 steps, then their reversal omitting the step back to t=20."""
    step = np.pi/50
    d = step + b[:,None]*(2*np.sin(step)*np.cos((2*np.arange(100)+1)*step))
    e = (20*R*np.sin(d/2))**2
    return np.sqrt((2*e.sum(axis=1)-e[:,0])/199)


def find(target):
    lo = np.zeros_like(target)
    hi = lo+5
    print("RMS brackets %.9f %.9f g/s"%(rate(lo)[0],rate(hi)[0]))
    print("requested %.9f %.9f g/s"%(target.min(),target.max()))
    for i in range(60):
        if i==0:
            assert np.all(rate(lo)<target) and np.all(target<rate(hi))
        mid = (lo+hi)/2
        under = rate(mid) < target
        lo[under] = mid[under]
        hi[~under] = mid[~under]
    b = (lo+hi)/2
    assert np.max(abs(rate(b)-target))<1e-12
    return b


def path(t,b):
    u = np.minimum(t,20-t)
    angle = 2*np.pi*u/10 + b[:,None]*np.sin(2*np.pi*u/5)
    return np.stack([np.cos(angle),np.sin(angle)],axis=-1)


def tilted(t,b):
    # Matrix from the gravity axis to the specified cone direction.
    v = np.arange(3)==2
    angle = np.pi*np.minimum(t,20-t)/5
    theta = angle + b[:,None]*np.sin(2*angle)
    x,y = R*np.cos(theta),R*np.sin(theta)
    k = np.zeros(x.shape+(3,3))
    k[...,0,2], k[...,1,2] = x,y
    k[...,2,0], k[...,2,1] = -x,-y
    rotation = np.eye(3)+k+(k@k)/(1+H)
    assert np.max(abs(rotation.swapaxes(-2,-1)@rotation-np.eye(3))) < 1e-12
    assert np.max(abs(np.linalg.det(rotation)-1)) < 1e-12
    return rotation@v.astype(float)


def main():
    reference = original()
    b = find(np.exp(reference))
    t = np.arange(200)/10
    midpoints = (np.arange(2000)+.5)/100
    print("bins",len(b),"b from %.8f to %.8f"%(b.min(),b.max()))
    checks = []
    for start in range(0,len(b),32):
        ids = slice(start,start+32)
        controls = b[ids]
        # Ideal point rotation vs translation at fixed attitude.
        a = tilted(t,controls)
        horizontal = R*path(t,controls)
        level = np.concatenate((horizontal,np.ones(horizontal.shape[:2]+(1,))),axis=-1)
        z = level + np.array([0.,0.,H-1])
        error = abs(a-z).max()
        unbiased = np.linalg.norm(a-level,axis=-1)
        assert error < 1e-12
        assert unbiased.min() > 0 and np.max(abs(unbiased-(1-H)))<1e-12
        measures = np.array([logs(a),logs(z)])
        rawerr = abs(measures[:,:,0]-reference[ids]).max()
        radialerr = abs(measures[:,:,1]-np.log(1e-12)).max()
        assert max(rawerr,radialerr)<1e-10
        boundary = path(np.array([0.,20.]),controls)
        assert np.allclose(boundary,[1.,0.],rtol=0,atol=1e-12)
        # Integrated velocity and displacement from midpoint quadrature.
        force = G*R*path(midpoints,controls)
        dv = np.sum(force,axis=1)/100
        dx = np.sum(force*(20-midpoints[None,:,None]),axis=1)/100
        vel = np.linalg.norm(dv,axis=1).max()
        disp = np.linalg.norm(dx,axis=1).max()
        assert max(vel,disp)<1e-9
        vertical_acc = G*(level[...,2]-1)
        depth = 500 + np.cumsum(np.cumsum(vertical_acc,axis=1),axis=1)/100
        assert np.array_equal(depth,np.full_like(depth,500.))
        checks.append([error,rawerr,radialerr,vel,disp,unbiased.min()])
    metrics = np.array(checks)
    print("max A difference g, raw and radial log error, closure m/s and m",
          *("%.3g"%e for e in metrics[:,:5].max(axis=0)))
    print("world 2 offset %.12f g, minimum difference with zero offset %.12f g"%
          (H-1,metrics[:,5].min()))
    print("speed <= %.7f m/s, displacement <= %.6f m"%(5*G*R,50*G*R))
    print("All checks passed.")


if __name__=="__main__":
    main()
