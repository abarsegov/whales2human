"""Check S71 inputs and reconstruct the locked similarities from the stored features."""
import sys,csv,json,time,hashlib
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s71_source import render,parameters,variants,edges,sha,CASES,SHIFTS,ARMS
from s71_predict import load,SEAL,LOCK,PRED
from s71_clean_check import verify
from s71_checks import derive_clock,verify_clock,verify_layout
from s71_clean_check import TAPS
from s61_audit import native
from s71_bands import clean_check
from scipy.signal import fftconvolve
from s56_detector import retained_peaks
from s58_verify import matches_fine
TRUTH=ROOT/'s71-truth.json'
LEDGER=ROOT/'s71-ledger.json'


def table(name,n):
    with (ROOT/('s71-'+name+'.csv')).open(newline='') as f:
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


def verify_bundle(z,i,j,tracks,truth):
    valid=[]
    ok=[]
    expected=[]
    for k,pair in enumerate(tracks):
        assert z['counts'][i,j,k].tolist()==[len(t) for t,g in pair]
        valid.append(len(truth)==30 and all(len(t)==30 and all(abs(int(u)-v*88200)<=49392000
                    for u,v in zip(t,truth)) for t,g in pair))
        consistent=match(pair)
        ok.append(consistent)
        n=len(pair[0][0])
        g=None
        if consistent and n>=10:
            C=np.eye(n)-np.ones((n,n))/n
            g=merge([normalized(C@w@C) for _,w in pair])
        expected.append(g)
    assert z['ready'][i,j].tolist()==ok
    result=[]
    present=False
    for k,g in enumerate(expected):
        loc=28*i+4*j+k
        u,v=z['ptr'][loc:loc+2]
        assert (g is None)==(u==v)
        if g is not None:
            present=True
            saved=z['g'][u:v].reshape(g.shape)
            np.testing.assert_allclose(saved,g,atol=1.e-8,rtol=0)
            assert abs(np.linalg.norm(saved)-1.)<1.e-8 and abs(saved.sum(axis=1)).max()<1.e-7
            g=saved
        result.append(g if valid[k] else None)
    return result,present


def compare_fields(expected,actual):
    for k,v in expected.items():
        if isinstance(v,(int,np.integer,bool,np.bool_)):
            assert int(actual[k])==int(v),(k,v,actual[k])
        elif v is not None:
            assert abs(v-float(actual[k]))<1.e-8,(k,v,actual[k])
        else:
            assert actual[k] is None


DETAIL='near left right flanks delta edge margin minflank target0 target101 target99 target103'.split()
FLAGS='valid stable position beyond bilateral'.split()


def independent_layout(d,c,r,wave,info,audio):
    def taper(x,n):
        # sin squared, evaluated independently of the cosine window.
        m=np.minimum(np.arange(len(x)),np.arange(len(x))[::-1])
        return x*np.sin(.5*np.pi*np.minimum(1.,m/n))**2
    generator=np.random.Generator(np.random.PCG64([26122771,d,100*r+7]))
    generator.uniform(.60,.85)
    sd=generator.uniform(.0030,.0044)*(1.+r*.1)*3
    g=np.random.Generator(np.random.PCG64([26122771,d,40+r]))
    pads=[taper(fftconvolve(g.normal(0,sd,2400),TAPS,mode='same'),160) for _ in range(2)]
    body=taper(wave[c+1,r,28160:159680],320)
    assert verify_layout(audio)==dict(different=0,worst=0.)
    maximum=0.
    for e,j in np.ndindex(2,8):
        k=SHIFTS[j]
        expected=np.zeros(160000)
        expected[320:2720]=pads[e]
        expected[-2880:-480]=pads[1-e]
        begin=4160+160*k
        expected[begin:begin+len(body)]=body
        maximum=max(maximum,float(abs(expected-audio[e,j]).max()))
        for t in info[r][c+1]['samples']:
            offset=t-24000+160*k
            assert np.array_equal(wave[c+1,r,t-512:t+512],audio[e,j,offset-512:offset+512])
    assert maximum<1.e-12
    return maximum


def score(views,target):
    rr=[[residual(g) for g in gs] for gs in views]
    if any(g is None for gs in rr for g in gs):
        blank={**dict.fromkeys(FLAGS,0),**dict.fromkeys(DETAIL,-3.)}
        return [blank,blank]
    def distance(a,b):
        v=a[I,J]-b[I,J]
        return float(.5*np.dot(v,v))
    edge=float(np.mean([distance(rr[0][k],rr[1][k]) for k in range(4)]))
    answer=[]
    for gs in rr:
        n,l,r=[distance(gs[0],v) for v in gs[1:]]
        f=.5*(l+r)
        passes=f>=n+.05
        stronger=passes and f>=n+edge+.05
        record=dict(valid=1,stable=int(max(n,f,edge)<=.001),position=int(passes),beyond=int(stronger),
                    bilateral=int(stronger and min(l,r)>=n+.025),near=1-n,left=1-l,right=1-r,flanks=1-f,
                    delta=f-n,edge=edge,margin=f-n-edge,minflank=min(l,r)-n)
        for col,g in zip(DETAIL[-4:],gs):
            record[col]=-3. if target is None else 1-distance(target,g)
        answer.append(record)
    return answer


def audit_totals(groups,report):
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
    ok=not table['U','Noise']['present'] and min(table['U',c]['stable'] for c in ('X','Rank','Flat'))>19
    gates={'control':ok}
    for col in ('position','beyond','bilateral'):
        primary=ok and min(table['H',c][col] for c in ('X','Flat'))>19
        shared=primary and min(table['D',c][col] for c in ('X','Flat'))>19
        gates[col]=primary
        gates[col+'_shared']=shared
    assert gates==report['gates']


def main():
    start=time.process_time()
    seal=json.loads(SEAL.read_text())
    assert seal['prior']==38674 and sha(TRUTH)==seal['truth']
    assert len({v['input'] for v in seal['inputs']})==len({v['codec'] for v in seal['inputs']})==3072
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    ledger=json.loads(LEDGER.read_text())
    assert sha(LOCK)==ledger['lock'] and all(sha(ROOT/k)==v for k,v in ledger['files'].items())
    data=load()
    truth=json.loads(TRUTH.read_text())
    with np.load(PRED,allow_pickle=False) as file:
        z={k:file[k] for k in file.files}
    assert z['ptr'].shape==(10753,) and z['ptr'][0]==0 and z['ptr'][-1]==len(z['g'])
    assert np.all(np.diff(z['ptr'])>=0)
    rec={(int(w['draw']),w['arm'],w['case'],int(w['receiver']),int(w['edge_layout'])):w for w in table('records',2688)}
    scenes={(int(w['draw']),w['arm'],w['case']):w for w in table('scenes',672)}
    assert len(rec)==2688 and len(scenes)==672 and len(truth)==3072
    order=np.random.default_rng([26122771,24,71]).permutation(3072).reshape(24,4,2,8,2)
    groups=np.array([[order[d,c,e,j::4,r] for j in range(4)] for d,c,e,r in np.ndindex(24,4,2,2)])
    shuffle=np.random.default_rng([26122771,24,72]).permutation(384)
    assert np.array_equal(groups[shuffle],data['bundles']) and np.array_equal(groups[shuffle],z['bundles'])
    locate={int(q[0,0]):i for i,q in enumerate(groups[shuffle])}
    totals={(a,c):[] for a in ARMS for c in CASES}
    high=peak=fine=layout=0.
    clean=[]
    checked=0
    for d in range(24):
        wave,info,_=render(d)
        high=max(high,verify(d,wave,info))
        clean.append(clean_check(d,wave))
        lo,hi,err=clean[-1]
        assert lo>159 and max(hi,err)<.01
        features={}
        for c,r in np.ndindex(4,2):
            audio=variants(wave,c,r,edges(d,r))
            layout=max(layout,independent_layout(d,c,r,wave,info,audio))
            for e,k in np.ndindex(2,8):
                s=SHIFTS[k]
                i=int(order[d,c,e,k,r])
                assert truth[i]==dict(row=i,draw=d,case=CASES[c],receiver=r,shift=s,edge=e,**info[r][c+1])
                ticks=data['ticks'][i]
                assert verify_clock(s,ticks)
                x=audio[e,k]
                assert hashlib.sha256(x.tobytes()).hexdigest()==seal['inputs'][i]['input']
                checked+=1
                times,b=native(x,ticks,24000-160*s)
                assert list(times)==part(data,'native',i).tolist()
                peak=max(peak,float(np.max(abs(b-part(data,'B',i)),initial=0)))
                u=subbands(x,times,s)
                fine=max(fine,float(np.max(abs(u.ravel()-part(data,'U',i)),initial=0)))
                raw=data['tracks'][i]
                peaks=retained_peaks(raw,ticks)
                found=part(data,'times',i)
                assert len(peaks)==len(found)
                assert all(matches_fine(raw,ticks,j,int(t))[0] for j,t in zip(peaks,found))
                for a in ARMS:
                    features[i,a]=readout(data,i,a)
        for case,c in enumerate(CASES):
            for j,a in enumerate(ARMS):
                key=(d,a,c)
                quiet=True
                exists=False
                rows=[]
                for r in (0,1):
                    views=[]
                    for e in (0,1):
                        i=locate[int(order[d,case,e,0,r])]
                        tr=[[features[q,a] for q in pair] for pair in groups[shuffle[i]]]
                        quiet=quiet and all(not len(t) for pair in tr for t,g in pair)
                        gs,present=verify_bundle(z,i,j,tr,info[r][case+1]['samples'])
                        exists=exists or present
                        views.append(gs)
                    target=None
                    if c=='X':
                        target=residual(np.multiply.outer(info[r][1]['labels'],info[r][1]['labels']).astype(float))
                    elif c=='Rank':
                        vals=parameters(d,r)[1][2]
                        target=residual(np.outer(vals,vals))
                    for e,v in enumerate(score(views,target)):
                        compare_fields(v,rec[key+(r,e)])
                        rows.append(v)
                result=dict(quiet=int(quiet),present=int(exists))
                assert len(rows)==4
                for name in FLAGS:
                    result[name]=min(q[name] for q in rows)
                for name in DETAIL:
                    x=[q[name] for q in rows]
                    result[name]=-3. if min(x)==-3. else float(np.mean(x))
                compare_fields(result,scenes[key])
                totals[a,c].append(result)
    audit_totals(totals,json.loads((ROOT/'s71-results.json').read_text()))
    assert peak<1.e-7 and fine<1.e-6 and checked==3072
    measures=np.stack(clean)
    print('Clean Ref minimum, target maximum, subband error',measures[:,0].min(),*measures[:,1:].max(axis=0))
    print('PASS 3072 native hashes, 10752 matrix slots, 2688 records, 672 draw rows, layout',layout,
          'wave',high,'centroid',peak,'subband Gram',fine,'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
