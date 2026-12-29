"""Independent FL34 implementation. Run beside roster.py after calibration passes."""
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

US = 1000000

def thin(rows):
    """Compare to preceding ORIGINAL mark; input tuples start (time, physical row)."""
    ordered = sorted(rows, key=lambda z: (z[0], z[1]))
    return [z for i,z in enumerate(ordered) if not i or z[0]-ordered[i-1][0] > 120000]


def vectors(rows):
    angles = np.radians(np.array([[z[2],z[3]] for z in rows], dtype=float))
    b,h = angles.T
    return np.column_stack((np.cos(h)*np.cos(b),np.cos(h)*np.sin(b),np.sin(h)))


def cones(rows):
    if not rows:
        return []
    rows = sorted(rows, key=lambda z: (z[0],z[1]))
    xyz = vectors(rows)
    remaining = np.ones(len(rows), dtype=bool)
    c3,c6 = math.cos(math.radians(3))+1e-9, math.cos(math.radians(6))+1e-9
    out = []
    # Count against all prefix marks, irrespective of which centers remain.
    while remaining.any():
        ids = np.flatnonzero(remaining)
        counts = np.array([np.count_nonzero(xyz @ xyz[i] > c3) for i in ids])
        pick = int(ids[int(np.argmax(counts))])
        if counts.max() < 9:
            break
        axis = np.median(xyz[xyz @ xyz[pick] > c3], axis=0)
        norm = np.linalg.norm(axis)
        remaining[pick] = False
        if not norm:
            continue
        axis /= norm
        remaining[xyz @ axis > c6] = False
        if abs(math.degrees(math.asin(float(np.clip(axis[2],-1,1))))) >= 70:
            continue
        subset = thin([z for z,ok in zip(rows,xyz @ axis > c3) if ok])
        if len(subset) >= 12:
            out.append((axis,np.array([z[0] for z in subset],dtype=np.int64)))
    return out


def peak(a,b):
    """705 a, 384 b; delay = b-a, integer-microsecond search."""
    delta = b[:,None]-a[None,:]
    ib,ia = np.where(abs(delta) < 2*US)
    if len(ia) < 12:
        return None
    d = delta[ib,ia]
    order = np.argsort(d,kind='stable')
    d,ia,ib = d[order],ia[order],ib[order]
    count = np.searchsorted(d,d+30000,side='left')-np.arange(len(d))
    ix = int(np.argmax(count))
    lo = d[ix]
    remote = count[abs(d-lo)>100000]
    runner = int(remote.max()) if len(remote) else 0
    n = int(count[ix])
    if n < 12 or n < 2*runner:
        return None
    # Greedy one-to-one inside the selected half-open peak, including seam cases.
    i=j=0
    hits=[]
    delays=[]
    while i<len(a) and j<len(b):
        gap=int(b[j])-int(a[i])
        if gap < lo:
            j+=1
        elif gap >= lo+30000:
            i+=1
        else:
            hits.append(int(a[i])); delays.append(gap); i+=1; j+=1
    n=len(hits)
    if n<12 or hits[-1]-hits[0]<10*US:
        return None
    # Twice lag is integral, preserving exact half-microseconds.
    ds = sorted(delays)
    lag2 = int(ds[n//2])*2 if n%2 else int(ds[n//2-1])+int(ds[n//2])
    return lag2


def links(tracks,axes,rotation=0):
    candidates = []
    for j,(_,raw) in enumerate(axes):
        b = np.sort((raw+28*US+rotation*US)%(26*US)-28*US) if rotation else raw
        for ident,a in tracks.items():
            delay = peak(a,b)
            if delay is not None:
                candidates.append((ident,j,delay))
    na,nb = Counter(x[0] for x in candidates),Counter(x[1] for x in candidates)
    return {i:(j,d) for i,j,d in candidates if na[i]==1 and nb[j]==1}


def greedy(a,b,lag2,scale=1):
    i=j=0
    hits=[]
    while i<len(a) and j<len(b):
        residual = 2*int(b[j])-lag2-2*int(a[i])
        if residual < -30000*scale:
            j+=1
        elif residual > 30000*scale:
            i+=1
        else:
            hits.append(int(a[i])); i+=1; j+=1
    return len(hits)>=5 and hits[-1]-hits[0]>=4*US*scale


def halves(a,b,ident,axis,lag2):
    result={r:[] for r in (0,9,-9)}
    c3=math.cos(math.radians(3))+1e-9
    for lo,hi in ((2*US,30*US),(30*US,58*US)):
        left=np.array([z[0] for z in thin([z for z in a if z[4]==ident and lo<=z[0]<hi])],dtype=np.int64)
        selected=[z for z in b if 2*lo+lag2<=2*z[0]<2*hi+lag2]
        if selected:
            selected=[z for z,ok in zip(selected,vectors(selected)@axis>c3) if ok]
        right=np.array([z[0] for z in thin(selected)],dtype=np.int64)
        for rot in result:
            # Doubled coordinates preserve fractional-microsecond interval origins.
            rotated2=np.sort((2*right-(2*lo+lag2)+2*rot*US)%(56*US)+(2*lo+lag2)) if rot else 2*right
            # Greedy works directly in half-us units here.
            result[rot].append(greedy(2*left,rotated2,2*lag2,2))
    return {k:(any(v),all(v)) for k,v in result.items()}


def digest(keys):
    return hashlib.sha256(''.join(k+'\n' for k in sorted(keys)).encode('ascii')).hexdigest()


def load(con,folder,device,recordings):
    # 384 query deliberately does not read whale or any other local track ID.
    idcol=', whale' if device.endswith('705') else ''
    sql=f'''SELECT recording, second, file_row_number, bearing, height{idcol}, echo
      FROM read_parquet(?, file_row_number=true)
      WHERE recording IN ({','.join('?' for _ in recordings)})
      AND CAST(khz AS DOUBLE)<4.6 AND isfinite(CAST(bearing AS DOUBLE))
      AND isfinite(CAST(height AS DOUBLE)) AND isfinite(CAST(second AS DOUBLE))
      ORDER BY file_row_number'''
    out=defaultdict(list)
    for z in con.execute(sql,[str(folder/(device+'.parquet')),*recordings]).fetchall():
        rec,sec,row,bearing,height=z[:5]
        ident,echo=(int(z[5]),z[6]) if idcol else (None,z[5])
        out[rec].append((round(float(sec)*US),int(row),float(bearing),float(height),ident,echo))
    return out


def main(folder):
    from roster import tables,read,assemble,sample
    from coverage import pairs,overlap,stamp,R
    data=tables()
    lengths={(rec,r['recording']):int(r['seconds']) for rec in R for r in read(data,'recordings/'+rec)}
    pp=pairs()
    mapping=defaultdict(list)
    for aa,bb in pp:
        gap=int((stamp(aa)-stamp(bb)).total_seconds())
        mapping[bb].append((aa,gap))
    source,_=assemble(data)
    cases=[]
    for r in sample(source,1,True,False):
        if r['rec']!=R[1]:
            continue
        eligible=[(a,g) for a,g in mapping[r['file']] if overlap(60*(r['m']+1),g,1,lengths[R[0],a],0)[1]]
        if eligible:
            assert len(eligible)==1
            cases.append((r,*eligible[0]))
    assert len(cases)==219
    con=duckdb.connect()
    con.execute('SET threads=1')
    recordings=[sorted({a for _,a,_ in cases}),sorted({r['file'] for r,_,_ in cases})]
    raw=[load(con,folder,dev,files) for dev,files in zip(R,recordings)]
    output=[]
    for echoes in (False,True):
        for r,aname,gap in cases:
            issue=60*(r['m']+1)*US
            offset=(gap-51)*US-issue
            a=[(z[0]-issue,*z[1:]) for z in raw[1][r['file']] if echoes or not z[5]]
            b=[(z[0]+offset,*z[1:]) for z in raw[0][aname] if echoes or not z[5]]
            key=f"{r['file']}|{r['m']}|{r['b']}"
            record=dict(echo=echoes,key=key,block=r['block'],date=r['file'][:8],available384=-offset/US)
            tracks=defaultdict(list)
            axes=[]
            full=(issue>=26*US and offset<=-28*US and offset+lengths[R[0],aname]*US>=-2*US)
            if full:
                for z in a:
                    if z[4]>=0 and -26*US<=z[0]<-4*US:
                        tracks[z[4]].append(z)
                tracks={i:np.array([z[0] for z in thin(v)],dtype=np.int64) for i,v in tracks.items() if len(thin(v))>=12}
                axes=cones([z for z in b if -28*US<=z[0]<-2*US])
            for rot in (0,9,-9):
                found=links(tracks,axes,rot)
                focal=found.get(r['b'])
                record['pre'+str(rot)]=bool(focal)
                record['both'+str(rot)]=False
                if focal:
                    j,lag2=focal
                    answer=halves(a,b,r['b'],axes[j][0],lag2)
                    record['both'+str(rot)]=answer[0][1]
                    if rot==0:
                        separated=[i in found and float(axes[found[i][0]][0]@axes[j][0])<=math.cos(math.radians(15)) for i in r['peers']]
                        record.update(companion_any=any(separated),companion_all=all(separated),axis=axes[j][0].tolist(),lag2=lag2)
                        for rr,(either,both) in answer.items():
                            record['post_either'+str(rr)]=either
                            record['post_both'+str(rr)]=both
            record['group']='measured' if r['y'] is not None else 'missing'
            output.append(record)
    for echoes in (False,True):
        for group in ('measured','missing'):
            selected=[r for r in output if r['echo']==echoes and r['group']==group]
            fields=['pre0','pre9','pre-9','both0','both9','both-9','companion_any','companion_all','post_either0','post_both9','post_both-9']
            for excluded in [None,*sorted({r['block'] for r in selected})]:
                rows=[r for r in selected if r['block']!=excluded]
                print(json.dumps(dict(echo=echoes,group=group,omit=excluded,n=len(rows),counts={f:sum(bool(r.get(f)) for r in rows) for f in fields},hashes={f:digest([r['key'] for r in rows if r.get(f)]) for f in ('pre0','both0')}),sort_keys=True))
    paired=defaultdict(dict)
    for row in output:
        paired[row['key']][row['echo']]=row
    stable=0
    for pair in paired.values():
        x,y=pair[False],pair[True]
        if x['group']=='measured' and x['pre0'] and y['pre0']:
            stable+=int(np.dot(x['axis'],y['axis'])>math.cos(math.radians(3))+1e-9 and abs(x['lag2']-y['lag2'])<=30000)
    print('same-link measured',stable)
    # Detailed witnesses support block/date and denominator comparisons without depth scores.
    if '--cases' in sys.argv:
        for row in output:
            print('case',json.dumps(row,sort_keys=True))


if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    sys.path.insert(0,sys.argv[2])
    import duckdb
    import numpy as np
    main(Path(sys.argv[1]))
