from collections import defaultdict
import numpy as np

def screen(rows, clicks, buoys, T_ms, r_m, e_ms, v_mps, early):
    fields = ('wave','date','file','seg_start','ref')
    groups = defaultdict(list)
    for i,c in enumerate(clicks): groups[tuple(c[k] for k in fields)+(c['tid'],)].append((i,c))
    snaps = {tuple(b[k] for k in fields)+(b['t0_rel'],):b for b in buoys}
    result = []
    for row in rows:
        key = tuple(row[k] for k in fields)
        t0 = float(row['t0_rel'])
        snap = snaps[key+(row['t0_rel'],)]
        tracks=[]
        available=True
        for track in ('a','b'):
            marks=[]
            for i,c in groups[key+(row['tid_'+track],)]:
                t=float(c['t_rel_s'])
                if -22 <= t-t0 < 0:
                    for st in 'ABCD':
                        tau=c.get('tau_'+st+'_ms','')
                        if tau.strip() and round(1e6*t+1000*float(tau))+1000*e_ms > round(1e6*(t0+.6)): available=False
                    if t-t0 >= -20: marks.append((i,c))
            tracks.append(marks)
        witnesses=[]
        within=False
        for st in 'ABCD':
            z=snap.get(st+'_z','')
            if not z.strip(): continue
            bound=2*e_ms/1000+2*(abs(float(z))+r_m)/1469.1
            upper=T_ms/1000*(1-v_mps/1469.1)-bound
            limit=round(1e6*(t0+(0 if early else .6)))
            def arrival(c):
                tau=c.get('tau_'+st+'_ms','')
                if not tau.strip(): return None
                a=round(1e6*float(c['t_rel_s'])+1000*float(tau))
                return a if a+1000*e_ms<=limit else None
            def hit(a,b):
                x,y=arrival(a[1]),arrival(b[1])
                return x is not None and y is not None and bound < abs(x-y)/1e6 < upper
            for a in tracks[0]:
                for b in tracks[1]:
                    if a[0]!=b[0] and hit(a,b): witnesses.append((st,a[0],b[0]))
            for marks in tracks:
                for i,a in enumerate(marks):
                    for b in marks[i+1:]:
                        if hit(a,b): within=True
        double=any(s!=t and a!=c and b!=d for i,(s,a,b) in enumerate(witnesses) for t,c,d in witnesses[i+1:])
        result.append((bool(witnesses),double,within,available))
    return result

def fit(rows):
    dates=np.array([r['date'] for r in rows])
    x0=np.array([[float(r['b2']),float(r['b2'])-float(r['b1'])] for r in rows])
    x1=np.column_stack((x0,[np.clip(float(r['a2'])-float(r['a1']),-.5,.5) for r in rows]))
    y=np.array([float(r['y']) for r in rows])
    predictions=[np.empty(len(rows)),np.empty(len(rows))]
    slopes={}
    for date in sorted(set(dates)):
        train,test=dates!=date,dates==date
        counts={d:np.sum(dates[train]==d) for d in set(dates[train])}
        w=np.array([min(counts[d],10)/counts[d] for d in dates[train]],dtype=float)
        w*=len(w)/w.sum()
        for j,x in enumerate((x0,x1)):
            mu=np.average(x[train],axis=0,weights=w)
            sd=np.maximum(np.sqrt(np.average((x[train]-mu)**2,axis=0,weights=w)),1e-8)
            z=np.column_stack((np.ones(train.sum()),(x[train]-mu)/sd))
            penalty=np.diag([0.]+[np.sqrt(20.)]*x.shape[1])
            beta=np.linalg.lstsq(np.vstack((z*np.sqrt(w)[:,None],penalty)),np.r_[y[train]*np.sqrt(w),np.zeros(x.shape[1]+1)],rcond=None)[0]
            predictions[j][test]=beta[0]+((x[test]-mu)/sd)@beta[1:]
            if j==1: slopes[date]=float(beta[-1]/sd[-1])
    return predictions[0],predictions[1],slopes

def _tests():
    base=dict(wave='w',date='d',file='f',seg_start='0',ref='A')
    row=dict(base,t0_rel='30',tid_a='a',tid_b='b')
    buoy=dict(base,t0_rel='30',**{s+'_z':'1' for s in 'ABCD'})
    def mark(tid,t,stations='AB'):
        return dict(base,tid=tid,t_rel_s=str(t),**{'tau_'+s+'_ms':('0' if s in stations else '') for s in 'ABCD'})
    marks=[mark('a',20),mark('b',20.04),mark('a',22),mark('b',22.04)]
    assert screen([row],marks,[buoy],100,2,1,10,False)==[(True,True,False,True)]
    assert screen([row],marks[:2],[buoy],100,2,1,10,False)==[(True,False,False,True)]
    assert screen([row],marks+[mark('a',20.04)],[buoy],100,2,1,10,False)[0][2]
    late=mark('a',29.99,''); late['tau_A_ms']='700'
    assert not screen([row],marks+[late],[buoy],100,2,1,10,True)[0][3]
    data=[dict(date=str(d),b1=str(i),b2=str(i+1),a1='0',a2='0',y='2') for d in range(3) for i in range(4)]
    p,q,slopes=fit(data)
    assert np.allclose(p,2) and np.allclose(q,2) and all(abs(s)<1e-10 for s in slopes.values())
    print('psh_verify: synthetic fixtures passed')

if __name__=='__main__': _tests()
