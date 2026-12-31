"""Independent nested bisection check of the two packets."""
import math

assert __debug__

def add(a,b): return (a[0]+b[0],a[1]+b[1])
def sub(a,b): return (a[0]-b[0],a[1]-b[1])
def mul(a,s): return (a[0]*s,a[1]*s)
def dot(a,b): return a[0]*b[0]+a[1]*b[1]
def norm(a): return math.hypot(*a)
def unit(a): return mul(a,1/norm(a))
def bisect(f,a,b):
    fa,fb=f(a),f(b)
    assert fa*fb < 0, (fa,fb)
    for _ in range(100):
        m=(a+b)/2
        if f(m)*fa > 0: a,fa=m,f(m)
        else: b=m
    return (a+b)/2

c=1400.0
source=(-292.1279429960956,58.4199674462908)
mid1=(0.0,240.01000002076887)
mid2=add(mid1,(-0.5226313419666662,-2.0768880071324387e-08))
baselines=[(0.04925695240656517,-0.008231417837613013),(0.04849516592096415,-0.008879168833641314)]
packets=[]
for i,(mid,base) in enumerate(zip((mid1,mid2),baselines)):
    src=source if i==0 else (source[0],-source[1])
    p=[sub(mid,mul(base,.5)),add(mid,mul(base,.5))]
    direction=unit(base)
    vm=mul(direction if i==0 else (direction[1],-direction[0]),9.999)
    active=[mul(unit(sub(pos,src)),14.999 if i==0 else -14.999) for pos in p]
    velocities=[(active[0],sub(mul(vm,2),active[0])),(sub(mul(vm,2),active[1]),active[1])]
    def arrival(mean,j):
        v=velocities[j][j]
        return bisect(lambda t:c*t-norm(sub(add(p[j],mul(v,t-mean)),src)),0,1)
    mean=bisect(lambda m:(arrival(m,0)+arrival(m,1))/2-m,.1,.5)
    times=[arrival(mean,j) for j in range(2)]
    assert times[0]<mean<times[1] and abs(sum(times)/2-mean)<1e-14
    endpoints=[]
    for half,t in enumerate(times):
        endpoints.append([add(p[j],mul(velocities[half][j],t-mean)) for j in range(2)])
    packets.append((mean,times,p,velocities,endpoints))

assert packets[0][1][1] < packets[1][1][0]
segments=[]
for mean,ts,p,vs,ends in packets:
    segments.extend([(ts[0],mean,ends[0],p,vs[0]),(mean,ts[1],p,ends[1],vs[1])])
t0,t1=packets[0][1][1],packets[1][1][0]
a,b=packets[0][4][1],packets[1][4][0]
segments.append((t0,t1,a,b,[mul(sub(b[j],a[j]),1/(t1-t0)) for j in range(2)]))

maxphone=maxmid=maxbase=maxz=0.0
depths=[]
for t0,t1,a,b,v in segments:
    assert t1>t0
    maxphone=max(maxphone,*(norm(x) for x in v))
    maxmid=max(maxmid,norm(mul(add(*v),.5)))
    for pos in (a,b): depths.extend(x[1] for x in pos)
    b0=sub(a[1],a[0]); db=sub(sub(b[1],b[0]),b0)
    # The norm is convex; the squared vertical fraction has at most one
    # nonzero stationary point (plus a zero minimum) along a linear segment.
    candidates=[0.0,1.0]
    den=db[1]*dot(b0,db)-b0[1]*dot(db,db)
    if den:
        u=(b0[1]*dot(b0,db)-db[1]*dot(b0,b0))/den
        if 0<u<1: candidates.append(u)
    for u in candidates:
        base=add(b0,mul(db,u)); length=norm(base)
        assert length>0
        maxbase=max(maxbase,length); maxz=max(maxz,abs(base[1])/length)
assert min(depths)>=240 and max(depths)<=275
assert maxphone<15 and maxmid<10 and maxbase<.05 and maxz<.182
assert norm(sub(*baselines))<.001
obs=[(206869/120000, (24.183421,24.353525)),(212190/120000,(11.536083,11.645782))]
offsets=[]
for packet,(frame,lagrange) in zip(packets,obs):
    mean,ts,*_=packet
    lag=(ts[1]-ts[0])*1e6-5.35
    assert lagrange[0]-2.5<=lag<=lagrange[1]+2.5
    offsets.append((frame-.004-mean,frame+.004-mean))
    print(f'mean={mean:.12f} arrivals={ts[0]:.12f},{ts[1]:.12f} biased_lag_us={lag:.9f}')
lo=max(x[0] for x in offsets); hi=min(x[1] for x in offsets)
assert lo<hi
print(f'common clock offset in [{lo:.12f}, {hi:.12f}] s')
print(f'depth=[{min(depths):.12f},{max(depths):.12f}] max phone={maxphone:.12f} midpoint={maxmid:.12f} baseline={maxbase:.12f} abs_unit_z={maxz:.12f}')
print(f'baseline mean change={norm(sub(*baselines)):.12f} m, all speed bounds < sound speed')
