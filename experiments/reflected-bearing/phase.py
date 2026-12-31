"""Integrate a common phase shift across the four pre-run bins of a tracked issue."""
from pathlib import Path
import sys
import numpy as np
import soundfile as sf

sys.path.insert(0,str(Path(__file__).resolve().parent))
import reflect as r
import fetch


def bins(f, row, track):
    s = float(row["second_in_recording"])
    a = track["a"]
    prev = None
    out = []
    for k in range(4):
        t,v = r.picks(f,s-15*(k+1))
        assert t.min() >= 0 and t.max() < 15
        if prev is None:
            options = v[np.abs(v@a)<=np.cos(np.deg2rad(20.))]
            prev = options[np.argmax((options@v.T>=r.CAP).sum(axis=1))]
        b = v@prev>=r.CAP
        prev = r.unit(v[b].sum(axis=0))
        np.testing.assert_allclose(prev,track["u"][3-k],rtol=0,atol=1e-10)
        out.append((t[v@a>=r.CAP],t[b]))
    return out


def union(a,w):
    lengths = []
    for t in sorted(a):
        left,right = max(0.,t-w),min(15.,t+w)
        if lengths and lengths[-1][1] >= left:
            lengths[-1][1] = right
        else:
            lengths.append([left,right])
    return lengths


def chance(bins,w):
    n,observed = 0,0
    mean = 0.
    events = [(0.,0),(15.,0)]
    grid = (np.arange(4096)+.5)*15/4096
    sample = np.zeros(len(grid),int)
    for a,b in bins:
        n += len(b)
        observed += int((abs(b[:,None]-a[None,:])<=w).any(axis=1).sum())
        ranges = union(a,w)
        mean += len(b)*sum(hi-lo for lo,hi in ranges)/15
        for lo,hi in ranges:
            for t in b:
                # [lo,hi) after shifting a single point b by a uniform phase.
                left,right = (lo-t)%15,(hi-t)%15
                if left >= right:
                    events.extend([(0.,1),(15.,-1)])
                events.extend([(left,1),(right,-1)])
        # Cross-check via direct nearest-neighbor queries on a midpoint mesh.
        times = (b[:,None]+grid[None,:])%15
        a = np.r_[-np.inf,np.sort(a),np.inf]
        pos = np.searchsorted(a,times)
        gaps = np.minimum(a[pos]-times,times-a[pos-1])
        sample += (gaps<=w).sum(axis=0)
    x,d = np.array(sorted(events)).T
    lengths = np.diff(x)/15.
    hits = np.cumsum(d)[:-1]
    used = hits[lengths>0]
    assert min(used)>=0 and max(used)<=n
    np.testing.assert_allclose(lengths.sum(),1.,atol=1e-12,rtol=0)
    np.testing.assert_allclose(hits@lengths,mean,atol=1e-9,rtol=0)
    veto = lengths@(2*hits>=n)
    active = (2*used>=n).astype(int)
    jumps = np.abs(np.diff(np.r_[active,active[0]])).sum()
    assert abs((2*sample>=n).mean()-veto) <= jumps/len(grid)+1e-10
    return np.array([observed/n,mean/n,2*observed>=n,veto],float)


def panel(site,folders):
    rows = r.reconstruct(folders,site)
    files = fetch.sources()
    keys = {z["buzz"]:z for z in fetch.roster()}
    result = []
    for t in rows:
        a,u = t["a"],t["u"]
        if r.angle(u[2],u[3])<.25 or r.paired(a,u,2)[0]<30:
            continue
        row = keys[t["name"]]
        url = row["recording"]
        with sf.SoundFile(fetch.locate(url,files[url],folders)) as f:
            data = bins(f,row,t)
        full = chance(data,.4)
        assert abs(t["overlap"]-full[0])<1e-12
        result.append(dict(day=t["day"],broad=full,narrow=chance(data,.04)))
    assert (len(result),sum(x["broad"][2] for x in result))=={"Jordan":(12,10),"Savannah":(17,15)}[site]
    return result


def report(site,rows,kind):
    days = r.dates(rows,kind)
    if len(days)<3:
        print(site,kind,"unsupported")
        return False
    M = np.stack([x[kind] for x in rows])
    G = np.stack([v for _,v in days])
    print(site,kind,"cases, dates, vetoed, expected",len(rows),len(days),int(sum(M[:,2])),f"{sum(M[:,3]):.6f}")
    print("overlap observed phase, veto observed phase",*(f"{v:.6f}" for v in G.mean(axis=0)))
    delta = G[:,::2]-G[:,1::2]
    gain = delta.mean(axis=0)
    omit = (delta.sum(axis=0)-delta)/(len(days)-1)
    print("excess overlap and veto, min and max omissions",*(f"{v:.6f}" for v in
          (*gain,*omit.min(axis=0),*omit.max(axis=0))))
    if kind=="broad":
        for (day,_),z in zip(days,delta,strict=True):
            print("date",day,*(f"{v:.6f}" for v in z))
        return bool(gain[0]>=.10 and gain[1]>=.20 and np.min(omit)>0)
    return bool(gain[0]>0)


def main(*folders):
    assert __debug__
    ok = []
    for site in ("Jordan","Savannah"):
        rows = panel(site,folders)
        ok.extend(report(site,rows,kind) for kind in ("broad","narrow"))
    print("broad narrow by site, passes all",*ok,all(ok))


if __name__=="__main__":
    main(*sys.argv[1:])
