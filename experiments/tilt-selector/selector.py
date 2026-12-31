"""Rebuild T-5386 and test how much a different binary selector could help."""
from collections import Counter,defaultdict
from fractions import Fraction as Q
from hashlib import sha1,sha256
from itertools import product
from pathlib import Path
from struct import unpack_from
import csv
import io
import math
import sys
import subprocess

import numpy as np


def git(key):
    b = subprocess.check_output(["git","cat-file","blob",key])
    assert sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==key
    return b.decode("utf-8-sig")


def manifest():
    pins = {}
    for key in ["3f5fa87e7541f0dfe0a00788ac266dd1fae0a74e","6ea61b20109bd08dd2cf23525701834fda9ff61b"]:
        for s in git(key).splitlines():
            if s.strip() and not s.startswith("#"):
                h,name = s.split()
                pins[name] = h
    return pins


def sensor(root,pins,b):
    # Restricted MATLAB Level 5 reader for the two checked numeric arrays.
    name = f"sw15_{b}prh10.mat"
    data = (root/"S06"/name).read_bytes()
    assert sha256(data).hexdigest()==pins["S06/"+name] and data[126:128]==b"IM"
    def element(i):
        t,n = unpack_from("<II",data,i)
        if t>>16:
            assert t>>16<=4
            return t&65535,i+4,t>>16,i+8
        return t,i+8,n,i+8+((n+7)//8)*8
    pos = 128
    wanted = {}
    while pos+8<=len(data):
        t,a,size,pos = element(pos)
        assert t==14
        _,_,_,a = element(a)
        code,offset,nb,a = element(a)
        assert code==5
        dims = unpack_from("<"+"i"*(nb//4),data,offset)
        _,offset,n,a = element(a)
        field = data[offset:offset+n]
        if field not in (b"A",b"fs"):
            continue
        dtype,offset,n,_ = element(a)
        dt = np.dtype({1:"i1",2:"u1",3:"<i2",4:"<u2",5:"<i4",6:"<u4",7:"<f4",9:"<f8"}[dtype])
        assert math.prod(dims)*dt.itemsize==n and field not in wanted
        wanted[field] = np.frombuffer(data,dt,count=math.prod(dims),offset=offset).reshape(dims,order="F")
    assert wanted[b"fs"].item()==10 and wanted[b"A"].shape[1]==3
    return wanted[b"A"].copy()


def calls(root,pins):
    name = "dswp-2014-2016-retagged-maor-2025.csv"
    buf = (root/"S19A"/name).read_bytes()
    assert sha256(buf).hexdigest()==pins["S14/"+name]
    out = defaultdict(list)
    for line,r in enumerate(csv.DictReader(io.StringIO(buf.decode("utf-8-sig"))),2):
        tag = r["Tag"][2:]
        if tag not in {"078a","078c","090a","090b","091a","091b"}:
            continue
        n = int(r["nClicks"])
        if not 3<=n<=41:
            continue
        gaps = tuple(Q(r[f"ICI{k}"]) for k in range(1,n))
        if min(gaps)<=0:
            continue
        role = "?"
        if (r["Focal"],r["Whale"])==("1.0","1"):
            role = "A"
        elif r["Focal"]=="0.0" and r["Whale"] not in ("1",""):
            role = "B"
        start = float(r["TsTo"])
        out[tag].append((line,start,start+sum(map(float,gaps)),role,gaps))
    return out


def pairings(left,right,delta):
    assert all(any(c[3]=="A" for c in stream) for stream in (left,right))
    disputed = set()
    degree = Counter()
    edges = []
    for x,y in product(left,right):
        if len(x[4])!=len(y[4]) or any(abs(a-b)>Q(2,1000) for a,b in zip(x[4],y[4])):
            continue
        if x[3]==y[3]=="A":
            disputed.update([x[0],y[0]])
        if all(abs(y[k]-x[k]-delta)<=.5 for k in (1,2)):
            edges.append((x,y))
            degree.update([x[0],y[0]])
    return [(x,y) for x,y in edges if len(x[4])==4 and {x[3],y[3]}=={"A","B"}
            and all(degree[r[0]]==1 and r[0] not in disputed for r in (x,y))]


def direction(data,t):
    v = data[t-9:t+1].mean(axis=0)
    return v/np.linalg.norm(v)


def forecast(data,t):
    old,now,y = [direction(data,i) for i in (t-50,t,t+50)]
    # Tangent basis and atan2 error versus sine weights and chord distance.
    c = float(now@old)
    tangent = old-c*now
    s = np.linalg.norm(tangent)
    theta = math.atan2(s,c)
    assert 0<theta<math.pi
    def difference(w):
        a = math.cos(w*theta)*now+math.sin(w*theta)*tangent/s
        b = (math.sin((1-w)*theta)*now+math.sin(w*theta)*old)/s
        angle = math.degrees(math.atan2(np.linalg.norm(np.cross(y,a)),y@a))
        chord = 2*math.degrees(math.asin(min(1,np.linalg.norm(y-b)/2)))
        assert abs(angle-chord)<1e-8
        return angle
    return difference(.2),difference(.4),difference(0),.2*math.degrees(theta)


def rebuild(root):
    pins = manifest()
    marks = calls(root,pins)
    bad = {int(r["line"]) for r in csv.DictReader(io.StringIO(git(
        "7138223b62b4a8869ad4e5764afc3c8036bdc17a")))}
    stays = defaultdict(list)
    for r in csv.DictReader(io.StringIO(git("e7b6d9cfd95042b86cf9f62e65ba70e046f88e4f"))):
        if r["tag"].startswith("sw15_"):
            stays[r["tag"][5:]].append((float(r["from_s"]),float(r["to_s"])))
    stops = {"078a":355700,"090b":324550,"078c":163460,"091a":64320}
    out = []
    counts = []
    skipped = Counter()
    for a,b,shift in (("078a","078c",-2466.838),("090a","090b",-1449.715),
                      ("091a","091b",-2000.202)):
        pairs = pairings(marks[a],marks[b],shift)
        counts.append(len(pairs))
        for tag,order in ((a,0),(b,1)):
            acc = sensor(root,pins,tag)
            candidates = []
            for pair in pairs:
                v,u = pair[order],pair[1-order]
                if v[3]!="B" or v[0] in bad or u[0] in bad:
                    continue
                candidates.append((math.floor((v[2]+1)*10),v[0],u,v))
            prev = -1000
            for t,_,u,v in sorted(candidates):
                if t-prev<50:
                    skipped["spacing"]+=1
                    continue
                prev = t
                l,h = t-209,t+50
                if l<0 or h>=min(len(acc),stops.get(tag,len(acc))) or t-100>=10*v[1]:
                    skipped["clock"]+=1
                    continue
                if not any(x<=l/10 and h/10<y for x,y in stays[tag]):
                    skipped["stay"]+=1
                    continue
                assert np.isfinite(acc[l:h+1]).all()
                out.append((tag,u[4],v[4],forecast(acc,t),forecast(acc,t-150)))
    print("links per pair",*counts,"excluded",dict(skipped))
    assert counts==[6,72,45] and skipped=={"spacing":42,"stay":10,"clock":14}
    assert Counter(k[:3] for k,*_ in out)=={"078":4,"090":40,"091":13}
    return out


def slow(x):
    assert (x[1]>x[0])==(float(x[1])>float(x[0]))
    return int(x[1]>x[0])


def feasible(x):
    delta = x[1]-x[0]
    eps = Q(4,1000)
    assert min(x[:2])>eps/2
    return {v for v,ok in [(0,delta<=eps),(1,delta> -eps)] if ok}


def limits(vals,flags,size=None):
    states = {0:(0.,0.)}
    for val,bits in zip(vals,flags):
        nxt = {}
        for n,(a,b) in states.items():
            for bit in bits:
                lo,hi = nxt.get(n+bit,(math.inf,-math.inf))
                nxt[n+bit] = min(lo,a+val*bit),max(hi,b+val*bit)
        states = nxt
    if size is None:
        alt = np.array([min(r[0] for r in states.values()),max(r[1] for r in states.values())])
        direct = np.sum([[min(v*k for k in s),max(v*k for k in s)] for v,s in zip(vals,flags)],axis=0)
    else:
        alt = states[size]
        direct = [sum(sorted(vals,reverse=rev)[:size]) for rev in (False,True)]
    assert np.max(abs(np.asarray(alt)-direct))<1e-10
    return np.array(direct)


def fmt(seq):
    return " ".join(f"{v:.7f}" for v in seq)


def audit(rows):
    base,signal,hold,all_high,rotate,gain,early,ceil = range(8)
    dates = sorted({z[0][:3] for z in rows})
    labels = [slow(z[1]) for z in rows]
    first = []
    for day in dates:
        vals = []
        for i,(tag,a,b,q,e) in enumerate(rows):
            if tag[:3]!=day:
                continue
            prev = labels[i-1] if i and rows[i-1][0]==tag else labels[max(
                j for j,z in enumerate(rows) if z[0]==tag)]
            c = labels[i]
            vals.append([q[0],q[c],q[2],q[1],q[prev],q[0]-q[c],c*(e[0]-e[1]),c*q[3]])
        first.append(np.mean(vals,axis=0))
    published = np.mean(first,axis=0)
    print("replay",len(rows),sum(labels),fmt(published))
    assert len(rows)==57 and sum(labels)==20
    assert list(np.round(published,6))==[21.738326,22.689426,20.645030,22.953528,
                                        22.061328,-.951100,-2.152614,1.388543]
    print("gains vs history: A B rectangle_min max count_min max free_min max hold")
    results = []
    for i,day in enumerate(dates):
        d = [z for z in rows if z[0][:3]==day]
        a = np.array([slow(z[1]) for z in d])
        b = np.array([slow(z[2]) for z in d])
        flags = [feasible(z[1])|feasible(z[2]) for z in d]
        assert all(int(u) in choices and int(v) in choices for u,v,choices in zip(a,b,flags))
        delta = np.array([z[3][0]-z[3][1] for z in d])
        full = [{0,1} for _ in d]
        by_tag = np.zeros(2)
        for tag in sorted({z[0] for z in d}):
            mask = np.array([z[0]==tag for z in d])
            by_tag += limits(delta[mask],full,int(sum(a[mask])))
        out = np.array([delta@a,delta@b,*limits(delta,flags),*by_tag,*limits(delta,full),
                        sum(z[3][0]-z[3][2] for z in d)])/len(d)
        assert abs(out[0]-first[i][gain])<1e-11
        results.append(out)
        print("day n A B different ambiguous",day,len(d),sum(a),sum(b),sum(a!=b),
              sum(len(z)>1 for z in flags),fmt(out))
    for i in [None,*range(3)]:
        avg = np.mean([z for j,z in enumerate(results) if i!=j],axis=0)
        print("equal" if i is None else "without "+dates[i],fmt(avg),
              "possible",*(bool(v>=1 and v>avg[8]) for v in avg[[3,5,7]]))


if __name__=="__main__":
    audit(rebuild(Path(sys.argv[1])))
