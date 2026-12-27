"""Check S72 inputs and reconstruct the locked similarities from the stored features."""
import sys,csv,json,time,hashlib
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s72_source import render,place,edges,sha,CASES,SHIFTS,ARMS,SETS,SLOTS,FAMILIES
from s72_predict import load,SEAL,LOCK,PRED
from s72_clean_check import verify
from s72_checks import derive_clock,verify_clock,verify_layout
from s72_clean_check import TAPS
from s61_audit import native,contrast
from s72_fixture import rotations
from s72_bands import clean_check
from scipy.signal import fftconvolve
from s56_detector import retained_peaks
from s58_verify import matches_fine
TRUTH=ROOT/'s72-truth.json'
LEDGER=ROOT/'s72-ledger.json'


def table(name,n):
    with (ROOT/('s72-'+name+'.csv')).open(newline='') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==n
    return rows


def part(data,name,row):
    ptr=data[name+'_ptr']
    return data[name][ptr[row]:ptr[row+1]]


def readout(data,row,name):
    if name in ('B','J','K','U'):
        t=part(data,'native',row)
    else:
        t=part(data,'times',row)
    if name=='B':
        v=part(data,'B',row)
        g=np.multiply.outer(v,v)
    elif name=='T':
        v=np.asarray([(int(y)-int(x))/88200 for x,y in zip(t,t[1:])])
        g=np.multiply.outer(np.insert(v,0,v[0]),np.insert(v,0,v[0])) if len(v) else np.zeros((len(t),len(t)))
    else:
        g=part(data,name,row).reshape((len(t),len(t)))
    return t,g


def subbands(x,times,s):
    # Independent windowed ideal bandpasses, FFT convolution and a common-origin projection.
    points=np.array(times,dtype=np.int64)//88200+160*s-24000
    if not len(points):
        return np.empty((0,0))
    u=np.arange(-128,129)
    w=np.hamming(257)
    k=np.arange(-640,641)
    centers=[]
    for a in (2500,3500,4500,5500):
        lo=a/8000
        hi=lo+.125
        h=(hi*np.sinc(u*hi)-lo*np.sinc(u*lo))*w
        e=fftconvolve(x,h,mode='same')**2
        env=e[points[:,None]+k]
        centers.append((env*k).sum(axis=1)/env.sum(axis=1))
    y=np.stack(centers)
    return y.T@(np.eye(4)-.25)@y


# Model one additive term per event on the 435 undirected pairs.
I,J=np.triu_indices(30,1)
DESIGN=np.eye(30)[I]+np.eye(30)[J]
Q,R=np.linalg.qr(DESIGN)
assert np.linalg.matrix_rank(R)==30


def normalized(m):
    length=np.sqrt((m*m).sum())
    return m/length if length>1e-10 else None


def residual(g):
    if g is None:
        return None
    v=g[I,J]
    t=v-Q@(Q.T@v)
    assert abs(t@DESIGN).max()<1.e-9
    u=normalized(t)
    if u is None:
        return None
    out=np.zeros((30,30))
    out[I,J]=u
    out[J,I]=u
    return out


def merge(gs):
    if any(g is None for g in gs):
        return None
    return normalized(np.mean(gs,axis=0))


def match(tracks):
    t=tracks[0][0].tolist()
    return all(len(x)==len(t) and all(abs(int(s)-j)<=98784000 for s,j in zip(x,t)) for x,g in tracks)


def verify_pair(z,i,j,pair,truth):
    assert z['counts'][i,j].tolist()==[len(t) for t,g in pair]
    valid=len(truth)==30 and all(len(t)==30 and all(abs(int(u)-v*88200)<=49392000
            for u,v in zip(t,truth)) for t,g in pair)
    ok=match(pair)
    assert int(z['ready'][i,j])==int(ok)
    n=len(pair[0][0])
    g=None
    if ok and n>=10:
        C=np.eye(n)-np.ones((n,n))/n
        g=merge([normalized(C@w@C) for _,w in pair])
    loc=7*i+j
    u,v=z['ptr'][loc:loc+2]
    assert (g is None)==(u==v)
    if g is not None:
        saved=z['g'][u:v].reshape(g.shape)
        np.testing.assert_allclose(saved,g,atol=1.e-8,rtol=0)
        assert abs(np.linalg.norm(saved)-1.)<1.e-8 and abs(saved.sum(axis=1)).max()<1.e-7
    return g if valid else None,g is not None


def compare_fields(expected,actual):
    for k,v in expected.items():
        if isinstance(v,(int,np.integer,bool,np.bool_)):
            assert int(actual[k])==int(v),(k,v,actual[k])
        elif v is not None:
            assert abs(v-float(actual[k]))<1.e-8,(k,v,actual[k])
        else:
            assert actual[k] is None


RAW='E Pm Pp Cm Cp Om Op'.split()
DETAIL=RAW+'P C O gain against'.split()
FLAGS='valid allvalid exact compensated restored stable'.split()
OFFSETS={0:0,256:147,101:58,155:89,27:16,283:163,128:74,182:105}


def independent_layout(d,c,r,wave,info,audio,ks):
    def taper(x,n):
        # sin squared, evaluated independently of the cosine window.
        m=np.minimum(np.arange(len(x)),np.arange(len(x))[::-1])
        return x*np.sin(.5*np.pi*np.minimum(1.,m/n))**2
    generator=np.random.Generator(np.random.PCG64([26122772,d,100*r+7]))
    generator.uniform(.60,.85)
    sd=generator.uniform(.0030,.0044)*(1.+r*.1)*3
    g=np.random.Generator(np.random.PCG64([26122772,d,40+r]))
    pads=[taper(fftconvolve(g.normal(0,sd,2400),TAPS,mode='same'),160) for _ in range(2)]
    body=taper(wave[c+1,r,28800:132800],320)
    assert verify_layout(audio,ks)==dict(different=0,worst=0.)
    maximum=0.
    for j,k in enumerate(ks):
        expected=np.zeros(160000)
        expected[320:2720]=pads[0]
        expected[-2880:-480]=pads[1]
        begin=4800+160*k
        expected[begin:begin+len(body)]=body
        maximum=max(maximum,float(abs(expected-audio[j]).max()))
        for t in info[r][c+1]['samples']:
            offset=t-24000+160*k
            assert np.array_equal(wave[c+1,r,t-512:t+512],audio[j,offset-512:offset+512])
    assert maximum<1.e-12
    return maximum


def score(gs,case):
    rr=[residual(g) for g in gs]
    item={**dict.fromkeys(FLAGS,0),**dict.fromkeys(DETAIL,-3.)}
    if any(g is None for g in rr[:4]):
        return item
    def sim(a,b):
        return 1.-.5*float(np.sum((a[I,J]-b[I,J])**2))
    def middle(index):
        return .5*(sim(rr[0],rr[index])+sim(rr[1],rr[index]))
    e=sim(rr[0],rr[1])
    p=np.array([middle(2),middle(3)])
    exact=e>=.90 and (e-p>=.10).all()
    item.update(valid=1,E=e,Pm=p[0],Pp=p[1],P=p.mean(),exact=int(exact))
    if case=='Flat':
        item['stable']=int(min(e,*p)>=.99)
    if len(rr)!=8 or any(g is None for g in rr[4:]):
        return item
    c=np.array([middle(4),middle(5)])
    o=np.array([middle(6),middle(7)])
    good=exact and (c-p>=.05).all() and (c-o>=.05).all()
    item.update(allvalid=1,Cm=c[0],Cp=c[1],Om=o[0],Op=o[1],C=c.mean(),O=o.mean(),
                gain=(c-p).mean(),against=(c-o).mean(),compensated=int(good),
                restored=int(good and (np.abs(c-e)<=.05).all()))
    if case in ('X','Rank'):
        item['stable']=int(min(e,*p,*c,*o)>=.99)
    return item


def frame_audit(data,indices,member):
    arr=[]
    for v,i in enumerate(indices):
        k=SETS[v][0]+27*member
        clock,frames=derive_clock(k)
        assert tuple(data['ticks'][i])==clock
        pos={f:j for j,f in enumerate(frames)}
        ids=[pos[t+OFFSETS[k]] for t in range(32,384)]
        a=data['latent'][i,ids]
        assert a.shape==(352,32) and a.dtype==np.float32 and np.isfinite(a).all()
        arr.append(a)
    def same(i,j):
        return 352-np.count_nonzero(np.any(arr[i]!=arr[j],axis=1))
    out=[same(0,1)/352]+[(same(0,v)+same(1,v))/704 for v in range(2,len(arr))]
    return {**dict.fromkeys(RAW,-3.),**dict(zip(RAW,out))}


def audit_totals(groups,frames,report):
    table={}
    for key,rows in groups.items():
        a,c=key
        assert len(rows)==24
        entry={k:sum(t[k] for t in rows) for k in FLAGS+['quiet','present']}
        for k in DETAIL:
            values=[t[k] for t in rows if t[k]>-2.99]
            entry[k]=float(np.median(values)) if values else None
        compare_fields(entry,report['totals'][a][c])
        table[key]=entry
    emb={}
    for c in CASES:
        part=[frames[d,c] for d in range(24)]
        assert all(len(block)==4 for block in part)
        emb[c]=sum(all(row['E']>=.95 for row in block) for block in part)
        entry=dict(pass_count=emb[c])
        for k in RAW:
            v=[np.mean([t[k] for t in block]) for block in part if all(t[k]!=-3. for t in block)]
            entry[k]=np.median(v) if v else None
        compare_fields(entry,report['embeddings'][c])
    ok=not table['U','Noise']['present'] and min(table['U',c]['stable'] for c in ('X','Rank','Flat'))>19
    gates=dict(control=ok,embeddings=min(emb['X'],emb['Flat'])>19)
    for col in ('exact','compensated','restored'):
        primary=ok and min(table['H',c][col] for c in ('X','Flat'))>19
        shared=primary and min(table['D',c][col] for c in ('X','Flat'))>19
        gates[col]=primary
        gates[col+'_shared']=shared
    assert gates==report['gates']


def main():
    start=time.process_time()
    seal=json.loads(SEAL.read_text())
    assert seal['prior']==41746 and sha(TRUTH)==seal['truth']
    assert len({v['input'] for v in seal['inputs']})==len({v['codec'] for v in seal['inputs']})==2688
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    ledger=json.loads(LEDGER.read_text())
    assert sha(LOCK)==ledger['lock'] and all(sha(ROOT/k)==v for k,v in ledger['files'].items())
    data=load()
    truth=json.loads(TRUTH.read_text())
    with np.load(PRED,allow_pickle=False) as file:
        z={k:file[k] for k in file.files}
    assert z['ptr'].shape==(9409,) and z['ptr'][0]==0 and z['ptr'][-1]==len(z['g'])
    assert np.all(np.diff(z['ptr'])>=0)
    rec={(int(w['draw']),w['arm'],w['case'],int(w['receiver'])):w for w in table('records',1344)}
    scenes={(int(w['draw']),w['arm'],w['case']):w for w in table('scenes',672)}
    frames={(int(w['draw']),w['case'],int(w['receiver']),int(w['member'])):w for w in table('frames',384)}
    assert len(rec)==1344 and len(scenes)==672 and len(truth)==2688 and len(frames)==384
    assert CASES==('X','Rank','Flat','Noise') and ARMS==('H','J','D','K','B','U','T')
    assert SETS==((0,0),(256,0),(101,0),(155,0),(101,-3),(155,3),(101,3),(155,-3))
    assert SLOTS==tuple((i,j) for i in range(4) for j in range(8) if i!=3 or j<4)
    assert set(OFFSETS)==set(SHIFTS)
    for k,v in OFFSETS.items():
        assert -384<=441*k-768*v<384
    order=np.random.default_rng([26122772,24,72]).permutation(2688).reshape(24,28,2,2)
    groups=np.array([order[d,s,:,r] for d,s,r in np.ndindex(24,28,2)])
    shuffle=np.random.default_rng([26122772,24,73]).permutation(1344)
    assert np.array_equal(groups[shuffle],data['pairs']) and np.array_equal(groups[shuffle],z['pairs'])
    locate={int(q[0]):i for i,q in enumerate(groups[shuffle])}
    totals={(a,c):[] for a in ARMS for c in CASES}
    raw={}
    high=peak=fine=layout=phase=latent=0.
    clean=[]
    checked=set()
    schedules=set()
    for d in range(24):
        wave,info,_=render(d)
        high=max(high,verify(d,wave,info))
        waves={0:wave,-3:render(d,-3)[0],3:render(d,3)[0]}
        phase=max(phase,rotations(d,waves))
        clean.append(clean_check(d,wave))
        lo,hi,err=clean[-1]
        assert lo>159 and max(hi,err)<.01 and phase<1.e-10
        for r in (0,1):
            times=info[r][1]['samples']
            assert 35000<=times[0]<=36500 and min(np.diff(times))>=2850 and max(np.diff(times))<=3250
            schedules.add(tuple(times))
        features={}
        for c,r in np.ndindex(4,2):
            packets=edges(d,r)
            for family in (FAMILIES if c!=3 else FAMILIES[:1]):
                rot=SETS[family[0]][1]
                ks=[SETS[v][0]+p for v in family for p in (0,27)]
                audio=np.stack([place(waves[rot],c,r,packets,k) for k in ks])
                layout=max(layout,independent_layout(d,c,r,waves[rot],info,audio,ks))
                for u,(k,x) in enumerate(zip(ks,audio)):
                    variant=family[u//2]
                    i=int(order[d,8*c+variant,u%2,r])
                    assert SETS[variant][1]==rot and i not in checked
                    assert truth[i]==dict(row=i,draw=d,case=CASES[c],receiver=r,shift=k,variant=variant,
                                          rotation=rot,**info[r][c+1])
                    ticks=data['ticks'][i]
                    assert verify_clock(k,ticks)
                    assert hashlib.sha256(x.tobytes()).hexdigest()==seal['inputs'][i]['input']
                    checked.add(i)
                    times,b=native(x,ticks,24000-160*k)
                    assert list(times)==part(data,'native',i).tolist()
                    peak=max(peak,float(np.max(abs(b-part(data,'B',i)),initial=0)))
                    gram=subbands(x,times,k)
                    fine=max(fine,float(np.max(abs(gram.ravel()-part(data,'U',i)),initial=0)))
                    track=data['tracks'][i]
                    peaks=retained_peaks(track,ticks)
                    found=part(data,'times',i)
                    assert len(peaks)==len(found)
                    assert all(matches_fine(track,ticks,j,int(t))[0] for j,t in zip(peaks,found))
                    for a in ARMS:
                        features[i,a]=readout(data,i,a)
                    for a in ('D','K'):
                        ts,g=features[i,a]
                        y=contrast(data['latent'][i],ticks,ts)
                        latent=max(latent,float(np.max(abs(y@y.T-g),initial=0)))
        for case,c in enumerate(CASES):
            slots=range(8*case,min(8*case+8,28))
            raw[d,c]=[]
            for r,p in np.ndindex(2,2):
                values=frame_audit(data,[order[d,s,p,r] for s in slots],p)
                compare_fields(values,frames[d,c,r,p])
                raw[d,c].append(values)
            for j,a in enumerate(ARMS):
                key=(d,a,c)
                rows=[]
                for r in (0,1):
                    gs=[]
                    quiet=True
                    exists=False
                    for s in slots:
                        i=locate[int(order[d,s,0,r])]
                        tr=[features[q,a] for q in groups[shuffle[i]]]
                        quiet=quiet and all(not len(t) for t,g in tr)
                        g,present=verify_pair(z,i,j,tr,info[r][case+1]['samples'])
                        exists=exists or present
                        gs.append(g)
                    v=dict(quiet=int(quiet),present=int(exists),**score(gs,c))
                    compare_fields(v,rec[key+(r,)])
                    rows.append(v)
                result=dict(quiet=min(q['quiet'] for q in rows),present=max(q['present'] for q in rows))
                for name in FLAGS:
                    result[name]=min(q[name] for q in rows)
                for name in DETAIL:
                    x=[q[name] for q in rows]
                    result[name]=-3. if min(x)==-3. else float(np.mean(x))
                compare_fields(result,scenes[key])
                totals[a,c].append(result)
    audit_totals(totals,raw,json.loads((ROOT/'s72-results.json').read_text()))
    assert peak<1.e-7 and fine<1.e-6 and latent<1.e-7 and len(checked)==2688 and len(schedules)==48
    measures=np.stack(clean)
    print('Clean Ref minimum, target maximum, subband error',measures[:,0].min(),*measures[:,1:].max(axis=0))
    print('PASS 2688 native hashes, 9408 slots, 1344 records, 672 scenes, 384 frame rows, layout',layout,
          'wave',high,'phase',phase,'centroid',peak,'subband Gram',fine,'latent Gram',latent,
          'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
