"""How many equal units is an interval worth, and how much wider must it be to hold the truth in 95% of made-up worlds? Written anew after #2716, own code.
usage: intervals.py FOLDER MODULE FUNCTION KIND SCRIPT ARGS...   runs SCRIPT with the drawing function wrapped"""
import sys,os,runpy,importlib,numpy as np
def factor(w,runs=1500,draws=800):
    w=w[w>0]; n=len(w); rng=np.random.default_rng(5); K=np.random.default_rng(6).multinomial(n,np.full(n,1/n),size=draws)*w; K=K/K.sum(1,keepdims=True); worst=0
    inv=np.minimum(w.mean()/w,100)
    for shape in 'bs':
        for kind in (1,.5,0):
            e=rng.normal(size=(runs,n))
            if shape=='s': a,b=e,rng.normal(size=(runs,n)); e=(a*(.4*a+np.sqrt(.84)*b)-.4)/np.sqrt(1.16)
            v=e*np.sqrt(kind+(1-kind)*inv/inv.mean()); m=v@w/w.sum(); q=np.percentile(v@K.T,[2.5,97.5],axis=1)
            r=np.where(m>0,m/np.maximum(m-q[0],1e-12),-m/np.maximum(q[1]-m,1e-12)); worst=max(worst,np.quantile(r,.95))
    return worst
def flip(N,reps=200000):
    """two-sided p if the sum of every unit is as likely to lie on the other side of 0. No interval, no made-up worlds"""
    g,c,s=np.random.default_rng(0),0,abs(N.sum())-1e-12
    for _ in range(reps//10000): c+=(abs(g.choice([-1.,1.],(10000,len(N)))@N)>=s).sum()
    return c/reps
seen={}
def report(N,M,lo,hi):
    N,M=np.asarray(N,float),np.asarray(M,float); k=M>0; N,M=N[k],M[k]
    if len(M)<3: return
    key=(round(N.sum(),6),round(M.sum(),6))
    if key in seen: return
    seen[key]=1; s=N.sum()/M.sum(); f=factor(M)
    a,b=s-f*(s-lo),s+f*(hi-s); print(f"      [eff] {s:+.3f} ({lo:+.3f} to {hi:+.3f}); {len(M)} units worth {M.sum()**2/(M**2).sum():.1f}; x{f:.2f}: ({a:+.3f} to {b:+.3f}); random signs p {flip(N):.4f}{'   <-- no longer clear of 0' if lo*hi>0 and a*b<=0 else ''}",flush=True)
if __name__=='__main__':
    folder,mod,fun,kind,script,*args=sys.argv[1:]; os.chdir(folder); sys.path.insert(0,folder); m=importlib.import_module(mod); old=getattr(m,fun)
    if kind=='interval':
        def new(day,N,M,seed=0):
            r=old(day,N,M,seed); u,i=np.unique(m.weeks(day),return_inverse=True); report(np.bincount(i,N),np.bincount(i,M),*r[0]); return r
    if kind=='alike':
        def new(y,p,week,reps=4000):
            r=old(y,p,week,reps); g=np.unique(week,return_inverse=True)[1]; report(np.bincount(g,y*p),np.bincount(g,abs(y*p)),*r[1]); return r
    if kind=='pacific':
        def new(day,encounter,a,b,reps=4000):
            r=old(day,encounter,a,b,reps)
            if reps:
                u,first=np.unique(day,return_index=True); e=np.unique(encounter[first],return_inverse=True)[1]; report(np.bincount(e,r[2]),np.bincount(e,r[3]),*r[1])
            return r
    if kind=='like':
        def new(T,z,p,q=None,reps=4000,unit=None):
            r=old(T,z,p,q,reps,unit)
            if q is None: s=T.sums(z,p,T.week if unit is None else unit); report(s[0],s[1],r[1],r[2])
            return r
    def own(N,M):
        k=M>0; N,M=N[k],M[k]; K=np.random.default_rng(1).integers(len(M),size=(4000,len(M))); return np.percentile(N[K].sum(1)/M[K].sum(1),[2.5,97.5])
    if kind=='agree':
        def new(*a,**k):
            r=old(*a,**k); report(r[2],r[3],*r[1]); return r
    if kind=='again':
        def new(day,n,M):
            r=old(day,n,M); i=np.unique(m.week(day),return_inverse=True)[1]; report(np.bincount(i,n),np.bincount(i,M),*r[0]); return r
    if kind=='reach':
        def new(parts,level=95,reps=10000):
            r=old(parts,level,reps)
            for (N,M,_),v in zip(parts,r): report(N,M,v[1],v[2])
            return r
    if kind=='sums':
        def new(*a):
            r=old(*a); N,M=np.asarray(r[0],float),np.asarray(r[1],float)
            if (M>0).sum()>2: report(N,M,*own(N,M))
            return r
    setattr(m,fun,new); sys.argv=[script,*args]
    src=open(script).read(); g=m.__dict__
    if script!=mod+'.py': runpy.run_path(os.path.join(folder,script),run_name='__main__')
    else: exec(compile('if True:\n'+src[src.index('if __name__'):].split('\n',1)[1],script,'exec'),g)
