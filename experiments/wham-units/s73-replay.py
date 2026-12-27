"""Check S73 inputs and reconstruct the locked similarities from the stored features."""
import sys,csv,json,time,hashlib
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s73_source import render,place,edges,sha,CASES,SHIFTS,ARMS,BASE,cycle
from s73_predict import load,SEAL,LOCK,PRED
from s73_clean_check import verify
from s73_checks import derive_clock,verify_clock,verify_layout
from s73_clean_check import TAPS
from s61_audit import native,contrast
from s73_phase_check import verify_cycle
from s73_bands import clean_check
from scipy.signal import fftconvolve
from s56_detector import retained_peaks
from s58_verify import matches_fine
TRUTH=ROOT/'s73-truth.json'
LEDGER=ROOT/'s73-ledger.json'


def table(name,n):
    with (ROOT/('s73-'+name+'.csv')).open(newline='') as f:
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


def cut(g):
    if g is None:
        return []
    # Real symmetric positive semidefinite Gram. Check the decision by SVD.
    mat=(g+g.T)*.5
    left,w,_=np.linalg.svd(mat)
    if w[0]<=w[1]+1.e-8 or w[0]*w[0]<np.dot(w[1:],w[1:]):
        return []
    x=left[:,0]
    v=np.sort(x)
    span=v[-1]-v[0]
    gaps=sorted([(b-a,j+1) for j,(a,b) in enumerate(zip(v,v[1:]))],reverse=True)
    (gap,n),(second,_)=gaps[:2]
    if span<=1.e-10 or gap-second<=1.e-10 or gap/span<.40 or min(n,len(x)-n)/len(x)<.2:
        return []
    hi=x>(v[n-1]+v[n])*.5
    return np.where(hi==hi[0],1,-1).tolist()


def audit_group(z,i,j,tracks,truth):
    gs=[]
    valid=[]
    count=0
    ready=[]
    for k in range(3):
        pair=tracks[2*k:2*k+2]
        assert z['counts'][i,j,k].tolist()==[len(t) for t,g in pair]
        count+=sum(len(t) for t,g in pair)
        valid.append(len(truth)==30 and all(len(t)==30 and all(abs(int(u)-v*88200)<=49392000
                for u,v in zip(t,truth)) for t,g in pair))
        ready.append(match(pair))
        n=len(pair[0][0])
        g=None
        if ready[k] and n>=10:
            center=np.eye(n)-np.ones((n,n))/n
            g=merge([normalized(center@w@center) for _,w in pair])
        gs.append(g)
    ready.append(match(tracks))
    gs.append(merge(gs) if ready[3] else None)
    assert z['ready'][i,j].tolist()==ready
    calls=[]
    for k,g in enumerate(gs):
        pos=28*i+4*j+k
        u,v=z['ptr'][pos:pos+2]
        lo,hi=z['cuts'][pos:pos+2]
        assert (g is None)==(u==v)
        if g is not None:
            saved=z['g'][u:v].reshape(g.shape)
            np.testing.assert_allclose(saved,g,atol=1.e-8,rtol=0)
            assert abs(np.linalg.norm(saved)-1.)<1.e-8 and abs(saved.sum(axis=1)).max()<1.e-7
        pred=cut(g) if k in (0,3) else []
        assert pred==z['calls'][lo:hi].tolist(),(i,j,k,pred)
        calls.append(pred)
    return dict(gs=gs,base=valid[0] and gs[0] is not None,valid=all(valid) and gs[3] is not None,
                issued=calls[0],call=calls[3],peaks=count,matrices=sum(g is not None for g in gs[:3]),
                pooled=int(gs[3] is not None))


def compare_fields(expected,actual):
    for k,v in expected.items():
        if isinstance(v,(int,np.integer,bool,np.bool_)):
            assert int(actual[k])==int(v),(k,v,actual[k])
        elif v is not None:
            assert abs(v-float(actual[k]))<1.e-8,(k,v,actual[k])
        else:
            assert actual[k] is None


FLAGS='base valid usable issued call basepass hit similar retained joint'.split()
DETAIL='P S M gain over C O before after'.split()
COUNTS='peaks matrices pooled'.split()


def independent_layout(d,c,r,wave,info,audio,ks):
    def taper(x,n):
        # sin squared, evaluated independently of the cosine window.
        m=np.minimum(np.arange(len(x)),np.arange(len(x))[::-1])
        return x*np.sin(.5*np.pi*np.minimum(1.,m/n))**2
    generator=np.random.Generator(np.random.PCG64([26122773,d,100*r+7]))
    generator.uniform(.60,.85)
    sd=generator.uniform(.0030,.0044)*(1.+r*.1)*3
    g=np.random.Generator(np.random.PCG64([26122773,d,40+r]))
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


def target(d,r,c,info):
    if c not in ('X','Rank'):
        return None
    sign=np.asarray(info[r][1]['labels'])
    if c=='X':
        return sign
    out=np.zeros(30)
    ids=np.asarray(info[r][1]['identity'])
    for a in (-1,1):
        rng=np.random.default_rng([26122773,d,4+a])
        idx=np.flatnonzero(sign==a)
        out[idx[np.argsort(ids[idx])]]=a*rng.permutation(np.arange(1,30,2))/30
    return out


def assess(groups,c,q):
    counts={k:sum(t[k] for t in groups) for k in COUNTS}
    row={k:int(all(t[k] for t in groups)) for k in ('base','valid')}
    row.update(counts,usable=int(counts['matrices']+counts['pooled']>0))
    for valid,flag,out in [('base','issued','basepass'),('valid','call','hit')]:
        proposed=[item[flag] for item in groups]
        row[flag]=int(any(len(v)>0 for v in proposed))
        if c=='X':
            row[out]=int(row[valid] and all(len(v)==30 and abs(np.asarray(v)@q)>=22 for v in proposed))
        else:
            row[out]=int((row[valid] or c=='Noise') and not row[flag])
    row.update(similar=0,retained=0,joint=0,**dict.fromkeys(DETAIL,-3.))
    if not row['valid']:
        return row
    mats=[t['gs'] for t in groups]
    if q is not None:
        q=q-q.mean()
        z=np.outer(q,q)/np.dot(q,q)
        aligned=np.array([[np.sum(g[j]*z) for j in [0,3]] for g in mats])
        row['before'],row['after']=np.mean(aligned,axis=0)
        row['retained']=int(np.min(aligned[:,1])>=.10 and max(aligned[:,0]-aligned[:,1])<=.05)
    vec=[[residual(g) for g in line] for line in mats]
    if any(v is None for line in vec for v in line):
        return row
    flat=np.array([[v[I,J] for v in line] for line in vec])
    values=[]
    for h,idx in enumerate(([2,0,1],[1,2,0])):
        sims=1.-.5*np.sum((flat[0,:,None,:]-flat[h+1,None,:,:])**2,axis=2)
        m,p=sims[3,3],sims[0,0]
        same=np.trace(sims[:3,:3])/3
        cycled=np.mean(sims[np.arange(3),idx])
        inverse=np.mean(sims[idx,np.arange(3)])
        values.append([p,same,m,m-p,m-same,cycled,inverse])
    row.update(dict(zip(DETAIL[:7],np.mean(values,axis=0))))
    row['similar']=int(np.all(np.array(values)[:,2:5]>=[.80,.05,.05]))
    row['joint']=min(row['similar'],row['retained'])
    return row


def aggregate(parts):
    row={k:sum(v[k] for v in parts) for k in COUNTS}
    for k in FLAGS:
        row[k]=(max if k in ('usable','issued','call') else min)(v[k] for v in parts)
    for k in DETAIL:
        nums=[v[k] for v in parts]
        row[k]=np.mean(nums) if min(nums)>-2.99 else -3.
    return row


def audit_totals(groups,report):
    table={}
    cross={}
    for key,rows in groups.items():
        a,c=key
        assert len(rows)==24
        entry={k:sum(t[k] for t in rows) for k in FLAGS+COUNTS}
        for k in DETAIL:
            vs=[t[k] for t in rows if t[k]>-2.99]
            entry[k]=float(np.median(vs)) if vs else None
        compare_fields(entry,report['totals'][a][c])
        table[key]=entry
    for a in ARMS:
        cross[a]={k:sum(min(groups[a,c][d][k] for c in CASES) for d in range(24)) for k in ('basepass','hit')}
    assert cross==report['cross']
    ok=table['U','Noise']['matrices']==table['U','Noise']['pooled']==0
    for c in ('X','Rank','Flat'):
        ok=ok and min(table['U',c]['hit'],table['U',c]['valid'])>19
    for a in ('T','B'):
        ok=ok and table[a,'X']['valid']>19 and table[a,'X']['hit']<2
    gates={'control':ok}
    for a in ('H','D'):
        stable=ok and table[a,'X']['joint']>19 and table[a,'Rank']['joint']>19
        blind=ok and cross[a]['hit']>19 and all(table[a,c]['call']<2 for c in ('Rank','Flat','Noise'))
        if a=='H':
            gates.update(stabilized=stable,blind=blind)
        else:
            gates.update(stabilized_shared=gates['stabilized'] and stable,blind_shared=gates['blind'] and blind)
    assert gates==report['gates']


def main():
    start=time.process_time()
    seal=json.loads(SEAL.read_text())
    assert seal['prior']==44434 and sha(TRUTH)==seal['truth']
    assert len({v['input'] for v in seal['inputs']})==len({v['codec'] for v in seal['inputs']})==3456
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    ledger=json.loads(LEDGER.read_text())
    assert sha(LOCK)==ledger['lock'] and all(sha(ROOT/k)==v for k,v in ledger['files'].items())
    data=load()
    truth=json.loads(TRUTH.read_text())
    with np.load(PRED,allow_pickle=False) as file:
        z={k:file[k] for k in file.files}
    assert z['ptr'].shape==(16129,) and z['ptr'][0]==0 and z['ptr'][-1]==len(z['g'])
    assert np.all(np.diff(z['ptr'])>=0)
    rec={(int(w['draw']),w['arm'],w['case'],int(w['receiver'])):w for w in table('records',1344)}
    scenes={(int(w['draw']),w['arm'],w['case']):w for w in table('scenes',672)}
    assert len(rec)==1344 and len(scenes)==672 and len(truth)==3456
    assert CASES==('X','Rank','Flat','Noise') and ARMS==('H','J','D','K','B','U','T')
    assert BASE==(0,101,155) and SHIFTS==(0,101,155,27,128,182)
    assert z['cuts'].shape==(16129,) and z['cuts'][0]==0 and z['cuts'][-1]==len(z['calls'])
    assert np.all(np.diff(z['cuts'])>=0)
    order=np.random.default_rng([26122773,24,73]).permutation(3456).reshape(24,4,3,3,2,2)
    blocks=np.array([order[d,c,k,:,:,r] for d,c,k,r in np.ndindex(24,4,3,2)])
    shuffle=np.random.default_rng([26122773,24,74]).permutation(576)
    assert np.array_equal(blocks[shuffle],data['groups']) and np.array_equal(blocks[shuffle],z['groups'])
    locate={int(q[0,0]):i for i,q in enumerate(blocks[shuffle])}
    totals={(a,c):[] for a in ARMS for c in CASES}
    high=peak=fine=layout=phase=latent=0.
    clean=[]
    checked=set()
    schedules=set()
    for d in range(24):
        wave,info,_=render(d)
        high=max(high,verify(d,wave,info))
        clean.append(clean_check(d,wave))
        lo,hi,err=clean[-1]
        assert lo>159 and max(hi,err)<.01
        for r in (0,1):
            times=info[r][1]['samples']
            assert 35000<=times[0]<=36500 and min(np.diff(times))>=2850 and max(np.diff(times))<=3250
            schedules.add(tuple(times))
        features={}
        for c,r in np.ndindex(4,2):
            packets=edges(d,r)
            audio=np.stack([place(wave,c,r,packets,k) for k in SHIFTS])
            layout=max(layout,independent_layout(d,c,r,wave,info,audio,SHIFTS))
            for pos,(k,trace) in enumerate(zip(SHIFTS,audio)):
                phases=cycle(trace)
                phase=max(phase,verify_cycle(*phases))
                for ph,x in enumerate(phases):
                    i=int(order[d,c,pos%3,ph,pos//3,r])
                    assert i not in checked
                    assert truth[i]==dict(row=i,draw=d,case=CASES[c],receiver=r,shift=k,phase=ph,
                                          **info[r][c+1])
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
            for j,a in enumerate(ARMS):
                key=(d,a,c)
                rows=[]
                for r in (0,1):
                    obs=[]
                    for pos in range(3):
                        i=locate[int(order[d,case,pos,0,0,r])]
                        tr=[features[q,a] for q in blocks[shuffle[i]].ravel()]
                        obs.append(audit_group(z,i,j,tr,info[r][case+1]['samples']))
                    v=assess(obs,c,target(d,r,c,info))
                    compare_fields(v,rec[key+(r,)])
                    rows.append(v)
                result=aggregate(rows)
                compare_fields(result,scenes[key])
                totals[a,c].append(result)
    audit_totals(totals,json.loads((ROOT/'s73-results.json').read_text()))
    assert peak<1.e-7 and fine<1.e-6 and latent<1.e-7 and len(checked)==3456 and len(schedules)==48
    assert phase<1.e-10 and abs(phase-seal['rotation'])<1.e-12
    measures=np.stack(clean)
    print('Clean Ref minimum, target maximum, subband error',measures[:,0].min(),*measures[:,1:].max(axis=0))
    print('PASS 3456 native hashes, 16128 slots, 1344 records, 672 scenes, layout',layout,
          'wave',high,'phase',phase,'centroid',peak,'subband Gram',fine,'latent Gram',latent,
          'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
