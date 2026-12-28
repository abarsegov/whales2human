"""BRG. Search simultaneous, fixed-horizontal-position paths, retaining every case."""

import numpy as np

C, FS = 1500., 16000.
RADII = np.arange(5., 10001., 5.)
CAP = 5.
# Slightly shrink angular caps to avoid constructing an out-of-cap certificate.
COS = np.cos(np.deg2rad(CAP-1e-8))


def vectors(angles):
    a, h = np.deg2rad(np.asarray(angles)).T
    return np.column_stack((np.cos(a)*np.cos(h),np.sin(a)*np.cos(h),np.sin(h)))


def error(angles, az, el):
    u = vectors([[az,el]])[0]
    return float(np.rad2deg(np.arccos(np.clip(vectors(angles) @ u, -1, 1))).max())


def location_a(views):
    x, y, z = vectors(views).mean(axis=0)
    az = float(np.rad2deg(np.arctan2(y,x)))
    el = float(np.rad2deg(np.arctan2(z,np.hypot(x,y))))
    if el <= 0:
        el = .5
    assert 0 < el <= 90 and error(views,az,el) < CAP
    return az, el


def caps(views, reference, height):
    # height is signed elevation in radians at each radius and anchor.
    bearings, measured = np.moveaxis(np.asarray(views), -1, 0)
    center = (bearings-reference+180)%360-180
    # Central B is well away from a pole. Its first reading confines the
    # solution to +/- 15 deg. No other center can wrap into that arc.
    assert np.max(abs(center)) < 120
    el = np.deg2rad(measured)
    ratio = (COS-np.sin(height[...,None])*np.sin(el))/(np.cos(height[...,None])*np.cos(el))
    half = np.rad2deg(np.arccos(np.clip(ratio,-1.,1.)))
    lo = (center-half).max(axis=-1)
    hi = (center+half).min(axis=-1)
    hi[(ratio > 1).any(axis=-1)] = -np.inf
    return lo, hi


def geometry(row, H):
    units = row["anchors"]
    t = np.array([q["tick"] for q in units],float)/FS
    delay = np.array([q["echo_tick"]-q["tick"] for q in units],float)/FS
    assert np.all(np.diff(t)>0) and row["b_tick"]/FS > max(t+delay)
    D = C*delay
    assert np.all((D>0) & (D<2*H))
    radii = RADII[:,None]
    h = H - .5*D*np.sqrt(1+radii*radii/(H*H-D*D/4))
    distance = np.hypot(radii,h)
    assert np.max(abs(np.hypot(radii,2*H-h)-distance-D)) < 1e-8
    el = np.arctan2(h,radii)
    up = np.arctan2(2*H-h,radii)
    ref, alt = row["b_dirs"][0]
    assert abs(alt) < 60
    a, b = caps([q["direct"] for q in units],ref,el)
    c, d = caps([q["image"] for q in units],ref,up)
    low, high = np.maximum(a,c), np.minimum(b,d)
    high[(h <= 0) | (h >= H)] = -np.inf
    u, v = caps(row["b_dirs"],ref,el)
    stop = np.maximum(low,u), np.minimum(high,v)
    return dict(alt=h, distance=distance, time=t, lo=low, hi=high,
                left=stop[0], right=stop[1], bearing=ref)


def all_paths(g, limit, orders):
    # When all packages are kept and the final one stays put, the common
    # azimuth intersection is identical for every ordering of the interior.
    low = np.maximum(g["lo"].max(axis=1),g["left"][:,-1])
    high = np.minimum(g["hi"].min(axis=1),g["right"][:,-1])
    rows = np.flatnonzero(low <= high)
    good = np.zeros(len(orders), bool)
    witness = None
    if not len(rows):
        return good, witness
    for number, order in enumerate(orders):
        h = g["alt"][rows][:,order]
        distance = g["distance"][rows][:,order]
        elapsed = np.diff(g["time"]-distance/C, axis=1)
        ok = np.flatnonzero(np.all((elapsed>0) & (abs(np.diff(h,axis=1))<=limit*elapsed),axis=1))
        if len(ok):
            good[number] = True
            if number == 0:
                k = int(rows[ok[0]])
                witness = (k, float((low[k]+high[k])/2), list(range(len(order))))
    return good, witness


def chain(g, limit):
    # The last anchor also needs central-B caps. For every feasible subset,
    # the largest lower endpoint is a feasible choice. Earlier visits only
    # require their direct and reflected directions, not the terminal cap.
    a, b, u, v = (g[k] for k in ("lo","hi","left","right"))
    starts = np.column_stack((a, u))
    emitted = g["time"]-g["distance"]/C
    n = a.shape[1]
    best, path = 0, None
    for k in np.flatnonzero((u<=v).any(axis=1)):
        if (a[k]<=b[k]).sum() <= best:
            continue
        theta = np.unique(starts[k])
        active = (a[k] <= theta[:,None]) & (theta[:,None] <= b[k])
        end = (u[k] <= theta[:,None]) & (theta[:,None] <= v[k])
        keep = (active.sum(axis=1)>best) & end.any(axis=1)
        if not keep.any():
            continue
        theta, active, end = theta[keep], active[keep], end[keep]
        t, h = emitted[k], g["alt"][k]
        gaps = t[None,:]-t[:,None]
        links = (gaps>0) & (abs(h[None,:]-h[:,None]) <= limit*gaps)
        length = np.zeros(active.shape,int)
        prev = np.full(active.shape,-1,int)
        for j in range(n):
            ix = np.flatnonzero(active[:,j])
            if not len(ix):
                continue
            length[ix,j] = 1
            prior = np.flatnonzero(links[:j,j])
            if not len(prior):
                continue
            parent = prior[length[np.ix_(ix,prior)].argmax(axis=1)]
            lengths = length[ix,parent]
            length[ix,j] += lengths
            prev[ix,j] = np.where(lengths>0,parent,-1)
        m = np.where(end,length,0)
        if m.max() > best:
            best = int(m.max())
            i,j = np.unravel_index(m.argmax(),m.shape)
            ids = []
            while j >= 0:
                ids.append(int(j))
                j = prev[i,j]
            path = int(k),float(theta[i]),ids[::-1]
    return path
