"""Independent scalar check of two nominal joined paths; no raw data emitted."""
import csv, hashlib, math, sys
from decimal import Decimal
from pathlib import Path
from scipy.io import loadmat

CASES = [([2609,2610,2611,2612],91), ([2616,2621],91),
         ([2687,2689,2691,2693,2695],70), ([2697,2699],70),
         ([2609,2610,2611,2612,2616,2621],91),
         ([2687,2689,2691,2693,2695,2697,2699],70)]
DIGESTS = ['17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
'f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e',
'b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853']

def checked(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError('Input digest mismatch: ' + path.name)
    return path

def track(mat, tag, ticks, stays):
    lo, hi = ticks[0]-50, ticks[-1]+120
    matches = [r for r in stays if r['tag']=='sw15_091'+tag
               and float(r['from_s'])*10 <= lo-9 and float(r['to_s'])*10 > hi]
    if len(matches)!=1: raise ValueError('Bridge crosses or lacks a stay')
    row=matches[0]
    axes=[[float(row[k+'_'+i]) for i in 'xyz'] for k in ('forward','right','up')]
    points=[(0.,0.)]; vel=[]
    for j in range(lo,hi):
        if tag=='a':
            A=mat['A'][j]; M=mat['M'][j]
            x,y,z=[sum(v*w for v,w in zip(axis,A)) for axis in axes]
            a,b,c=[sum(v*w for v,w in zip(axis,M)) for axis in axes]
            h=math.hypot(y,z)
            n=(a*h-x*(b*y+c*z)/h)/math.hypot(x,h)
            e=(c*y-b*z)/h
            mag=math.hypot(n,e); n,e=n/mag,e/mag
        else:
            angle=float(mat['head'].flat[j]); n,e=math.cos(angle),math.sin(angle)
        if not math.isfinite(n+e) or not math.isfinite(float(mat['p'].flat[j])):
            raise ValueError('Nonfinite compass or depth bridge')
        vel.append((n*.5,e*.5))
        points.append((points[-1][0]+n*.05,points[-1][1]+e*.05))
    depths=[]
    for j in ticks:
        d=math.fsum(float(mat['p'].flat[k]) for k in range(j-9,j+1))/10
        if not math.isfinite(d): raise ValueError('Nonfinite depth')
        depths.append(d)
    origin=points[ticks[0]-lo]
    pos=[(points[t-lo][0]-origin[0],points[t-lo][1]-origin[1]) for t in ticks]
    def mean(start,end):
        return tuple(math.fsum(vel[j-lo][k] for j in range(start,end))/(end-start) for k in (0,1))
    return pos,depths,[mean(t+20,t+70) for t in (ticks[0],ticks[-2])]

def main():
    parent, table, movement=map(Path,sys.argv[1:])
    checked(table,DIGESTS[0])
    mats=[loadmat(checked(movement/('sw15_091'+tag+'prh10.mat'),DIGESTS[i+1])) for i,tag in enumerate('ab')]
    with table.open(encoding='utf-8-sig',newline='') as f: rows=dict(enumerate(csv.DictReader(f),2))
    stays_path=checked(parent/'experiments/nose-axis/stays.csv', '3a80c4d90513ccc16642bdf53dbbd928e5ab0654a81cfce4dc4714d8a4655c82')
    with stays_path.open(newline='') as f: stays=list(csv.DictReader(f))
    for ids,off in CASES:
        times=[[Decimal(rows[i+k]['TsTo']) for i in ids] for k in (0,off)]
        if any(not Decimal(rows[i]['Focal']) for i in ids): raise ValueError('Unexpected caller')
        ticks=[[int(t*10) for t in tt] for tt in times]
        a,b=[track(d,tag,ts,stays) for d,tag,ts in zip(mats,'ab',ticks)]
        lag=[1500*float(y-x) for x,y in zip(*times)]
        anchor_indices=(0,len(ids)-2) if ids[0] in (2609,2687) and len(ids) in (6,7) else (0,)
        counts={}; values=[[] for _ in anchor_indices]; zero=[]; fits=0; all_residuals=[]
        for index in range(3600):
            theta=math.radians(index/10); base=(10*math.cos(theta),10*math.sin(theta))
            sep=[(base[0]+q[0]-p[0],base[1]+q[1]-p[1]) for p,q in zip(a[0],b[0])]
            residual=[lag[i]-math.hypot(math.hypot(*sep[i]),b[1][i]-a[1][i]) for i in range(len(ids))]
            all_residuals.append(residual)
            lower,upper=residual[0]-1.5,residual[0]+1.5
            for i in range(1,len(ids)):
                delta=.075*float(times[0][i]-times[0][i-1])
                lower=max(lower-delta,residual[i]-1.5); upper=min(upper+delta,residual[i]+1.5)
                if lower >= upper: break
            if not lower < upper: continue
            fits+=1
            projections=[]
            for k,j in enumerate(anchor_indices):
                x,y=sep[j]; v=b[2][k]; projections.append(-(x*v[0]+y*v[1])/math.hypot(x,y))
                values[k].append(projections[-1])
            signs=tuple('+' if p>0 else '-' if p<0 else '0' for p in projections)
            counts[signs]=counts.get(signs,0)+1
            left=max(r-1.5 for r in residual); right=min(r+1.5 for r in residual)
            if left<right: zero.append((index/10,signs,left,right))
        expected={(2609,4):1146,(2616,2):1404,(2687,5):1057,(2697,2):3600,(2609,6):0,(2687,7):562}
        assert fits == expected[(ids[0],len(ids))]
        print('Block',ids[0], 'fit',fits,'of 3600; joint signs',sorted(counts.items()))
        if not fits:
            # Monotonic bisection for smallest uniform residual half-width, retaining fixed drift.
            def possible(r, allowance):
                low, high=r[0]-allowance,r[0]+allowance
                for i in range(1,len(ids)):
                    drift=.075*float(times[0][i]-times[0][i-1])
                    low=max(low-drift,r[i]-allowance); high=min(high+drift,r[i]+allowance)
                    if low > high: return False
                return low <= high
            low,high=0.,1000.
            for _ in range(35):
                mid=(low+high)/2
                if any(possible(r,mid) for r in all_residuals): high=mid
                else: low=mid
            assert 2.676 < low <= high < 2.677
            print(' grid minimum per-lag residual allowance m',round(high,6), '(nominal 1.5 m); continuous-bearing lower bound',math.floor(max(0,low-20*math.sin(math.radians(.025)))*1e6)/1e6)
            continue
        if len(ids)==7: assert set(counts)=={('+','+')} and all(min(v)>0 for v in values)
        else: assert min(values[0]) < 0 < max(values[0])
        for k,v in enumerate(values): print(' anchor',ids[anchor_indices[k]],'inward B extrema m/s',round(min(v),6),round(max(v),6))
        pair=next(((x,y) for x in zero for y in zero if x[1]!=y[1] and max(x[2],y[2])<min(x[3],y[3])),None)
        if pair:
            x,y=pair; print(' common zero-drift intercept witnesses:',x[0],x[1],y[0],y[1], 'overlap m',round(min(x[3],y[3])-max(x[2],y[2]),6))
        else: print(' No opposing sign patterns with a shared zero-drift intercept found on grid')
    print('All input SHA-256 digests matched. Grid witnesses only; no inference about real motion.')

if __name__=='__main__': main()
