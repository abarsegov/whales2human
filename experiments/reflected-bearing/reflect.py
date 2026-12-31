"""Compare a real beam with its geometric reflection across the preceding track plane."""
from collections import Counter
from pathlib import Path
import sys
import types
import numpy as np
import soundfile as sf

sys.path.insert(0,str(Path(__file__).resolve().parent))
import fetch

# Do not write Numba caches inside a checkout.
lander = types.ModuleType("lander")
source = fetch.blob(fetch.LANDER).decode("utf8").replace("cache=True", "cache=False")
exec(compile(source, "lander.py", "exec"),vars(lander))
CAP = np.cos(np.deg2rad(6.))
RATE = 16000


def unit(v):
    return v/np.linalg.norm(v)


def angle(a,b):
    return np.rad2deg(np.arccos(np.clip(a@b,-1,1)))


def picks(f,start):
    f.seek(round(RATE*start))
    x = f.read(15*RATE,dtype="float32")
    assert x.shape == (15*RATE,4)
    d = lander.usable(lander.detect(x.T.copy())[0])
    if not len(d):
        return np.empty(0),np.empty((0,3))
    size = np.linalg.norm(d[:,2:5],axis=1)
    k = (.7<=size) & (size<=1.3) & (d[:,8]<4.6)
    return d[k,0], d[k,2:5]/size[k,None]


def cluster(t,v,a,last):
    if last is None:
        centers = v[np.abs(v@a)<=np.cos(np.deg2rad(20.))]
        if not len(centers):
            return None
        votes = (centers@v.T >= CAP).sum(axis=1)
        last = centers[np.argmax(votes)]
    members = v@last >= CAP
    if members.sum()<5 or np.ptp(t[members])<5:
        return None
    center = unit(v[members].sum(axis=0))
    same = t[v@a>=CAP]
    near = (np.abs(t[members,None]-same)<=.4).any(axis=1).sum()
    return center,int(members.sum()),int(near)


def measure(f,r):
    s = float(r["second_in_recording"])
    issue = s+float(r["lasts_s"])+10
    delays = np.array([float(r[f"late{k}_us"]) for k in range(1,5)])
    a = unit(-lander.VERT.T@delays)
    history = []
    for k in range(4):
        t,v = picks(f,s-15*(k+1))
        p = cluster(t,v,a,history[-1][0] if history else None)
        if p is None or not 20<=angle(p[0],a)<=160:
            return "pre"+str(k),None
        history.append(p)
    if round((issue+30)*RATE)>len(f):
        return "edge",None
    overlap = sum(p[2] for p in history)/sum(p[1] for p in history)
    history.reverse()
    for k in range(2):
        t,v = picks(f,issue+15*k)
        p = cluster(t,v,a,history[-1][0])
        if p is None:
            return "post"+str(k),None
        history.append(p)
    u = np.stack([p[0] for p in history])
    z = np.array([angle(a,h) for h in u])
    change = z[3]-z[5]
    excess = change+(z[3]-z[2])*(issue+30-s)/15
    return "graded",dict(a=a,u=u,day=r["buzz"].split("_")[1][:8],name=r["buzz"],
                         parent=np.array([change,excess]),overlap=overlap)


def dates(rows,key):
    return [(day,np.mean([r[key] for r in rows if r["day"]==day],axis=0))
            for day in sorted({r["day"] for r in rows})]


def reconstruct(folders,site):
    files = fetch.sources()
    selected = [r for r in fetch.roster() if site in r["place"]]
    located = {u:fetch.locate(u,files[u],folders) for u in sorted({r["recording"] for r in selected})}
    missing = sum(p is None for p in located.values())
    if missing:
        print(site,"unavailable files",missing,"of",len(located))
        return []
    cases,flow = [],Counter()
    for r in selected:
        with sf.SoundFile(located[r["recording"]]) as f:
            assert f.channels==4 and f.samplerate==RATE
            status,case = measure(f,r)
        flow[status]+=1
        if case is not None:
            cases.append(case)
    print(site,len(located),"files",len(selected),"rows",sorted(flow.items()))
    parent = dates(cases,"parent")
    refs = {"Jordan":(23,6,.06317,2.33709), "Savannah":(31,5,.77617,-.11933)}
    n,d,c,e = refs[site]
    estimates = np.mean([z for _,z in parent],axis=0)
    print("parent change and excess",*(f"{v:.6f}" for v in estimates))
    assert (len(cases),len(parent)) == (n,d)
    np.testing.assert_allclose(estimates,[c,e],atol=.001,rtol=0)
    return cases

def paired(a,u,j):
    n = unit(np.cross(u[j],u[3]))
    alt = a-2*(a@n)*n
    assert abs(np.linalg.norm(alt)-1)<1e-10
    real_angles = np.array([angle(a,z) for z in u])
    fake_angles = np.array([angle(alt,z) for z in u])
    np.testing.assert_allclose(real_angles[[j,3]],fake_angles[[j,3]],rtol=0,atol=1e-7)
    scores = .5*(fake_angles-real_angles)
    # Independently use the scalar triple product for each signed offset.
    denom = np.sqrt(1-(u[j]@u[3])**2)
    normal_a = np.linalg.det([u[j],u[3],a])/denom
    normal_u = np.array([np.linalg.det([u[j],u[3],v])/denom for v in u])
    base = u@a
    shadow = base-2*normal_u*normal_a
    check = .5*np.rad2deg(np.arccos(shadow.clip(-1,1))-np.arccos(base.clip(-1,1)))
    np.testing.assert_allclose(scores,check,rtol=0,atol=1e-7)
    assert np.all(scores*normal_a*normal_u >= -1e-8)
    return angle(a,alt),scores


def compare(cases,label):
    j = 1 if label=="longer" else 2
    kept,log = [],Counter()
    for r in cases:
        a,u = r["a"],r["u"]
        if angle(u[j],u[3]) < .25:
            log["small_step"]+=1
            continue
        sep,x = paired(a,u,j)
        if sep < 30:
            log["near_copy"]+=1
            continue
        if label=="sparse" and r["overlap"] >= .5:
            log["coincident"]+=1
            continue
        order = [1,0,2]
        s,v = paired(a[order],u[:,order],j)
        np.testing.assert_allclose(sep,s,atol=1e-7,rtol=0)
        np.testing.assert_allclose(x,v,atol=1e-7,rtol=0)
        kept.append(dict(r,delta=np.array([x[5],x[4],x[0],x[5]-x[0]]),sep=sep))
    summary = dates(kept,"delta")
    n = len(summary)
    print(label,"graded dates",len(kept),n,"excluded",sorted(log.items()))
    assert len(kept)+sum(log.values())==len(cases)
    if not n:
        print("no eligible dates")
        return None
    by_day = np.stack([v for _,v in summary])
    means = by_day.mean(axis=0)
    print("final interim earlier final-earlier",*(f"{x:.6f}" for x in means))
    if label=="main":
        sizes = Counter(r["day"] for r in kept)
        for day,row in summary:
            print("day",day,sizes[day],*(f"{x:.6f}" for x in row))
        bad = min(kept,key=lambda h:h["delta"][0])
        print("minimum",bad["name"],"beam gap and half differences",
              *(f"{x:.5f}" for x in (bad["sep"],*bad["delta"])))
    print("date range",*(f"{x:.6f}" for x in (by_day[:,0].min(),by_day[:,0].max())))
    if n<3:
        print("insufficient dates")
        return None
    omit = (by_day[:,0].sum()-by_day[:,0])/(n-1)
    print("omission range",f"{min(omit):.6f}",f"{max(omit):.6f}")
    if label=="main":
        return bool(means[0]>=.5 and means[1]>0 and means[3]>0 and min(omit)>0)
    return bool(means[0]>0)


def main(*folders):
    assert __debug__
    pool = {s:reconstruct(folders,s) for s in ("Jordan","Savannah")}
    for site, cases in pool.items():
        if not cases:
            continue
        print("site",site)
        status = [compare(cases,k) for k in ("main","longer","sparse")]
        print("pass main longer sparse",*status)


if __name__=="__main__":
    main(*sys.argv[1:])
