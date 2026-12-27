"""whole dives: join pieces of tracks over pauses by bearing alone. Development only, prints counts of single whales"""
import os,pickle,sys,numpy as np,collections
WORK=os.environ["WORK"]                                                      # folder of hear.py and together.py of experiments/pacific-boxes
from datetime import datetime,timezone
turn=lambda x:(np.asarray(x)+180)%360-180
def pieces(path):
    d=pickle.load(open(path,'rb')); P=[]
    for k,W in d['files'].items():
        t0=datetime.strptime(k[:15],"%Y%m%dT%H%M%S").replace(tzinfo=timezone.utc).timestamp()
        for w in W: P.append(np.column_stack([t0+w[:,0],w[:,1]]))
    return sorted(P,key=lambda p:p[0,0])
def ahead(w,t):
    """where should it be: line through its last 40 minutes, slope held small when known badly"""
    q=np.concatenate(w); q=q[q[:,0]>q[-1,0]-2400]; b=q[-1,1]; y=b+turn(q[:,1]-b); x=(q[:,0]-q[-1,0])/60
    if len(q)<6 or np.ptp(x)<4: return y[-3:].mean(),0.
    X=np.column_stack([np.ones(len(x)),x]); S=np.diag([1e-4,1/0.15**2*0.05**2]); c=np.linalg.solve(X.T@X/ .3**2+np.diag([1e-6,1/0.2**2]),X.T@(y-b)/.3**2)
    return b+c[0]+c[1]*(t-q[-1,0])/60,c[1]
def link(P,most=2400,near=3.0,more=0.08):
    W=[]
    for p in P:
        t=p[0,0]; c=[]
        for w in W:
            g=t-w[-1][-1,0]
            if -30<g<=most:
                e,_=ahead(w,t); d=abs(float(turn(p[:3,1].mean()-e)))
                if d<near+more*max(g,0)/60: c.append((d,w))
        if c: min(c,key=lambda x:x[0])[1].append(p)
        else: W.append([p])
    return W
def bouts(w,hole=300):
    out=[]
    for p in w:
        if out and p[0,0]-out[-1][1]<=hole: out[-1][1]=max(out[-1][1],p[-1,0])
        else: out.append([p[0,0],p[-1,0]])
    return np.array(out)
if __name__=='__main__':
    P=pieces(WORK+'/together.pkl'); W=link(P)
    B=[bouts(w) for w in W]; print(len(P),'pieces',len(W),'whales by bearing; with 1,2,3.. bouts',sorted(collections.Counter(len(b) for b in B).items()))
    on=np.concatenate([(b[:,1]-b[:,0])/60 for b in B if len(b)>2]); off=np.concatenate([(b[1:,0]-b[:-1,1])/60 for b in B if len(b)>2]); cyc=np.concatenate([(b[1:,0]-b[:-1,0])/60 for b in B if len(b)>2])
    for n,x in (('clicking',on),('pause',off),('start to start',cyc)): print(n,'min',np.percentile(x,[10,25,50,75,90]).round(0),len(x))
    print('hist start to start',np.histogram(cyc,np.arange(0,101,10))[0]); print('hist pause',np.histogram(off,np.arange(0,41,4))[0]); print('hist clicking',np.histogram(on,np.arange(0,61,5))[0])
    pickle.dump(W,open('whales.pkl','wb'))
