"""starts and ends of clicking of whales followed over whole dives. Development 2021 only. Counts first, no question scored"""
import pickle,numpy as np,collections
from near import *
from follow import turn
W=pickle.load(open('whales.pkl','rb'))
QUIET,LOUD=300.,4.0
def covered(a,b):
    i=np.searchsorted(TS,a-300); j=np.searchsorted(TS,b); t=TS[i:j]
    if not len(t): return 0.
    return sum(max(0,min(b,x+300)-max(a,x)) for x in t)/(b-a)
out=[]
for n,w in enumerate(W):
    q=np.concatenate(w); q=q[np.argsort(q[:,0])]; a,b=q[0,0],q[-1,0]
    if b-a<1200: continue
    c,_=heard(a-1500,b+1500); 
    if not len(c): continue
    az=np.interp(c[:,0],q[:,0],np.degrees(np.unwrap(np.radians(q[:,1]))))
    k=abs(turn(c[:,1]-az))<2.0; t,s=c[k,0],c[k,3]; o=np.argsort(t); t,s=t[o],s[o]
    cut=np.flatnonzero(np.diff(t)>120)+1; B=[(x,y) for x,y in zip(np.split(t,cut),np.split(s,cut)) if len(x)>=40 and np.ptp(x)>=120]
    for i,(x,y) in enumerate(B):
        base=np.median(y)
        for kind,e,first in (('start',x[0],y[x<x[0]+120]),('end',x[-1],y[x>x[-1]-120])):
            lo,hi=(e-QUIET,e) if kind=='start' else (e,e+QUIET)
            still=((t>lo+1)&(t<hi-1)).sum()
            out.append((n,kind,e,float(np.median(first)),float(base),int(still),covered(lo,hi),x[-1]-x[0]))
pickle.dump(out,open('bouts.pkl','wb'))
print('SNR limit',box.SNR); 
for kind in ('start','end'):
    r=[o for o in out if o[1]==kind]; g=[o for o in r if o[5]<=3 and o[6]>.95]; l=[o for o in g if o[3]>=box.SNR+LOUD]
    print(kind,len(r),'quiet for 5 min and covered',len(g),'and loud at the edge',len(l),'whales',len({o[0] for o in l}))
    e=np.array(sorted((o[2],o[0]) for o in l)); m=0; days=set()
    span={n:(np.concatenate(W[n])[:,0].min(),np.concatenate(W[n])[:,0].max()) for n in {o[0] for o in l}}
    for t,n in e:
        o=[k for k in span if k!=n and span[k][0]<t<span[k][1]]
        if o: m+=1; days.add(datetime.fromtimestamp(t,timezone.utc).strftime('%m-%d'))
    print('   with another followed whale present:',m,'on',len(days),'dates')
