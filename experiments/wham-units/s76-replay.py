"""Check S76 inputs and reconstruct the locked similarities from the stored features."""
import sys,csv,json,time,hashlib
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s76_source import render,place,edges,sha,CASES,SHIFTS,ARMS,cycle
from s76_predict import load,SEAL,LOCK,PRED
from s76_clean_check import verify
from s76_checks import derive_clock,verify_clock,verify_layout
from s76_clean_check import TAPS
from s61_audit import native,contrast
from s76_phase_check import verify_cycle
from s76_bands import clean_check
from s76_gram_check import reference
from scipy.signal import fftconvolve
from s56_detector import retained_peaks
from s58_verify import matches_fine
TRUTH=ROOT/'s76-truth.json'
LEDGER=ROOT/'s76-ledger.json'


def table(name,n):
    with (ROOT/('s76-'+name+'.csv')).open(newline='') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==n
    return rows


def part(data,name,row):
    ptr=data[name+'_ptr']
    return data[name][ptr[row]:ptr[row+1]]


def readout(data,row,name):
    t=part(data,'native' if name in ('B','J','K','U') else 'times',row)
    if name=='B':
        x=part(data,'B',row).reshape(-1,1)
    elif name=='T':
        dt=[(int(b)-int(a))/88200 for a,b in zip(t,t[1:])]
        x=np.array(([dt[0]]+dt) if dt else [0.]*len(t)).reshape(-1,1)
    else:
        f=part(data,'f'+name,row)
        if len(t):
            x=f.reshape(len(t),-1)
        else:
            assert not len(f)
            x=np.empty((0,0))
        np.testing.assert_allclose((x@x.T).ravel(),part(data,name,row),atol=1.e-8,rtol=1.e-9)
    return t,x


def subbands(x,times,s):
    # Independent windowed ideal bandpasses, FFT convolution and a common-origin projection.
    points=np.array(times,dtype=np.int64)//88200+160*s-24000
    if not len(points):
        return np.empty((0,4))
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
    return y.T@(np.eye(4)-.25)


def normalized(m):
    length=np.sqrt((m*m).sum())
    return m/length if length>1e-10 else None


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


def compare_fields(expected,actual):
    for k,v in expected.items():
        if isinstance(v,(int,np.integer,bool,np.bool_)):
            assert int(actual[k])==int(v),(k,v,actual[k])
        elif v is not None:
            assert abs(v-float(actual[k]))<1.e-8,(k,v,actual[k])
        else:
            assert actual[k] is None


FLAGS='validK4 callK4 hitK4 validV4 callV4 hitV4 full reduced preserved clock'.split()
COUNTS='peaks availableK4 availableV4'.split()
DETAIL='energy WK4 WV4 drop qK4 qV4 gain leadK4 leadV4 gapK4 gapV4'.split()


def independent_layout(d,c,r,wave,info,audio,ks):
    def taper(x,n):
        # sin squared, evaluated independently of the cosine window.
        m=np.minimum(np.arange(len(x)),np.arange(len(x))[::-1])
        return x*np.sin(.5*np.pi*np.minimum(1.,m/n))**2
    generator=np.random.Generator(np.random.PCG64([26122776,d,100*r+7]))
    generator.uniform(.60,.85)
    sd=generator.uniform(.0030,.0044)*(1.+r*.1)*3
    g=np.random.Generator(np.random.PCG64([26122776,d,40+r]))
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
    if c in ('Noise','Flat','Burst'):
        return None
    sign=np.asarray(info[r][1]['labels'])
    if c in ('X','Match'):
        return sign
    out=np.zeros(30)
    ids=np.asarray(info[r][1]['identity'])
    for a in (-1,1):
        rng=np.random.default_rng([26122776,d,4+a])
        idx=np.flatnonzero(sign==a)
        out[idx[np.argsort(ids[idx])]]=a*rng.permutation(np.arange(1,30,2))/30
    return out


def retained(xs):
    n=len(xs[0])
    h=np.eye(n)-1/n
    y=[h@x for x in xs]
    norm=np.array([np.sqrt(np.linalg.norm(v@v.T)) for v in y])
    if min(norm)**2<=1.e-10:
        return -3.
    traces=np.array([[np.sum(a*b) for a in y] for b in y])/np.outer(norm,norm)
    return traces.sum()/(4*np.trace(traces))


def true_projector(samples):
    angle=2*np.pi*((np.array(samples)*44100)%(768*16000))/(768*16000)
    basis=np.stack([np.cos(angle),np.sin(angle),np.cos(2*angle),np.sin(2*angle)],axis=1)
    h,_=np.linalg.qr(basis-basis.mean(axis=0))
    return h@h.T


def audit_group(z,i,j,tracks,times,c,q):
    sets=[tracks[a:a+4] for a in (0,4,8)]
    flags=[match(p) for p in sets]+[match(tracks)]
    assert flags==z['ready'][i,j].tolist()
    assert [len(t) for t,g in tracks]==z['counts'][i,j].ravel().tolist()
    valid=len(times)==30 and all(len(t)==30 and all(abs(int(u)-v*88200)<=49392000
                for u,v in zip(t,times)) for t,g in tracks)
    row=dict(peaks=sum(len(t) for t,g in tracks),reduced=0,preserved=0,clock=0)
    row.update(dict.fromkeys(DETAIL,-3.))
    grams=[None,None]
    energy=[-3.]*3
    if min(flags) and len(tracks[0][0])>=10:
        inputs=[[x for _,x in block] for block in sets]
        per=[reference(xs) for xs in inputs]
        grams=[merge(qs) for qs in zip(*per)]
        energy=[retained(xs) for xs in inputs]
    np.testing.assert_allclose(energy,z['energy'][i,j],atol=1.e-9,rtol=0)
    for x,m in enumerate(('K4','V4')):
        g=grams[x]
        index=(i*7+j)*2+x
        b,e=z['ptr'][index:index+2]
        l,h=z['cuts'][index:index+2]
        assert (g is None)==(b==e)
        if g is not None:
            saved=z['g'][b:e].reshape(g.shape)
            np.testing.assert_allclose(g,saved,atol=1.e-8,rtol=0)
            assert abs(np.linalg.norm(saved)-1.)<1.e-8 and abs(saved.sum(axis=1)).max()<1.e-7
        frac=-3.
        if g is not None:
            left,sv,_=np.linalg.svd((g+g.T)/2)
            ordered=sorted(left[:,0])
            width=ordered[-1]-ordered[0]
            if sv[0]>sv[1]+1.e-8 and width>1.e-10:
                frac=max((y-x)/width for x,y in zip(ordered,ordered[1:]))
        assert abs(frac-z['gaps'][index])<1.e-8
        labels=cut(g)
        assert labels==z['calls'][l:h].tolist(),(i,j,m)
        ok=valid and g is not None
        row['available'+m]=int(g is not None)
        row['valid'+m]=int(ok)
        row['call'+m]=int(bool(labels))
        if c in ('X','Match'):
            row['hit'+m]=int(ok and bool(labels) and abs(np.asarray(labels)@q)>=22)
        else:
            row['hit'+m]=int((ok or c=='Noise') and not labels)
        if ok:
            row['gap'+m]=frac
            row['W'+m]=np.trace(true_projector(times)@(g.T@g))
            w=np.linalg.svd((g+g.T)/2,compute_uv=False)
            row['lead'+m]=(w[0]/np.linalg.norm(w))**2
            if q is not None:
                q0=normalized(q.astype(float)-np.mean(q))
                row['q'+m]=np.sum(g*np.outer(q0,q0))
    row['full']=min(row['validK4'],row['validV4'])
    if row['full']:
        row['energy']=sum(energy)/3
        row['drop']=row['WK4']-row['WV4']
        row['reduced']=int(row['WV4']+.1<=row['WK4'])
        if c in ('X','Match','Rank'):
            row['gain']=row['qV4']-row['qK4']
            row['preserved']=int(row['qV4']>=max(.1,row['qK4']-.05))
        row['clock']=int(row['reduced'] and (row['preserved'] or c=='Flat'))
    return row


def aggregate(rows):
    assert len(rows)==2
    row={k:sum(v[k] for v in rows) for k in COUNTS}
    for k in FLAGS:
        row[k]=(max if k.startswith('call') else min)(v[k] for v in rows)
    for k in DETAIL:
        nums=[v[k] for v in rows]
        row[k]=sum(nums)/2 if min(nums)>-2.99 else -3.
    return row


def audit_totals(groups,report,locked):
    table={}
    cross={}
    for key,rows in groups.items():
        a,c=key
        assert len(rows)==24
        entry={k:sum(t[k] for t in rows) for k in FLAGS+COUNTS}
        for k in DETAIL:
            vs=[t[k] for t in rows if t[k]!=-3.]
            entry[k]=float(np.median(vs)) if vs else None
        compare_fields(entry,report['totals'][a][c])
        table[key]=entry
    for a in ARMS:
        hit={m:np.array([min(groups[a,c][d]['hit'+m] for c in CASES) for d in range(24)]) for m in ('K4','V4')}
        cross[a]={m:int(np.sum(x)) for m,x in hit.items()}
        for m in ('K4','V4'):
            cross[a]['base'+m]=sum(min(groups[a,c][d]['hit'+m] for c in CASES if c!='Burst') for d in range(24))
        cross[a]['wins']=int(np.sum(hit['V4']>hit['K4']))
        cross[a]['losses']=int(np.sum(hit['K4']>hit['V4']))
    assert cross==report['cross']
    pair={}
    for a in ARMS:
        pair[a]={}
        for name,first,second in [('shape','Match','Rank'),('scale','X','Match')]:
            for m in ('K4','V4'):
                def grid(c):
                    return np.array([locked[d,a,c,r]['gap'+m] for d in range(24) for r in (0,1)]).reshape(24,2)
                p,h=grid(first),grid(second)
                keep=np.all((p>=0)&(h>=0),axis=1)
                delta=(p-h)[keep]
                ans=dict(n=int(sum(keep)),higher=int(sum(np.all(delta>=.05,axis=1))),
                         lower=int(sum(np.all(delta<=-.05,axis=1))),
                         median=float(np.median((delta[:,0]+delta[:,1])/2)) if keep.any() else None)
                compare_fields(ans,report['paired'][a][name+m])
                pair[a][name+m]=ans
    ok=True
    for m in ('K4','V4'):
        ok=ok and table['U','Noise']['available'+m]==0 and cross['U']['base'+m]>19
        for a in ('T','B'):
            for c in ('X','Match'):
                ok=ok and table[a,c]['valid'+m]>19 and table[a,c]['hit'+m]<2
    gates={'control':ok}
    for a in ('H','D'):
        b=table[a,'Burst']
        flags={'alignment':ok and table[a,'Match']['clock']>19 and table[a,'Rank']['clock']>19}
        flags['burst']=ok and min(b['validV4'],b['hitV4'])>19 and b['callV4']<2
        flags['blind']=ok and cross[a]['V4']>19 and max(table[a,c]['callV4'] for c in ('Rank','Flat','Burst','Noise'))<2
        flags['shape']=ok and pair[a]['shapeV4']['higher']>19
        flags['scale']=ok and pair[a]['scaleV4']['higher']>19
        if a=='H':
            gates.update(flags)
        else:
            gates.update({k+'_shared':v and gates[k] for k,v in flags.items()})
    assert gates==report['gates']


def main():
    start=time.process_time()
    seal=json.loads(SEAL.read_text())
    assert seal['prior']==52498 and sha(TRUTH)==seal['truth']
    assert len({v['input'] for v in seal['inputs']})==len({v['codec'] for v in seal['inputs']})==3456
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    ledger=json.loads(LEDGER.read_text())
    assert sha(LOCK)==ledger['lock'] and all(sha(ROOT/k)==v for k,v in ledger['files'].items())
    data=load()
    truth=json.loads(TRUTH.read_text())
    with np.load(PRED,allow_pickle=False) as file:
        z={k:file[k] for k in file.files}
    assert z['ptr'].shape==(4033,) and z['ptr'][0]==0 and z['ptr'][-1]==len(z['g'])
    assert np.all(np.diff(z['ptr'])>=0)
    rec={(int(w['draw']),w['arm'],w['case'],int(w['receiver'])):w for w in table('records',2016)}
    scenes={(int(w['draw']),w['arm'],w['case']):w for w in table('scenes',1008)}
    assert len(rec)==2016 and len(scenes)==1008 and len(truth)==3456
    assert CASES==('X','Rank','Flat','Match','Burst','Noise') and ARMS==('H','J','D','K','B','U','T')
    assert SHIFTS==(0,64,128,192)
    assert z['cuts'].shape==(4033,) and z['cuts'][0]==0 and z['cuts'][-1]==len(z['calls'])
    assert np.all(np.diff(z['cuts'])>=0)
    order=np.random.default_rng([26122776,24,77]).permutation(3456).reshape(24,6,3,4,2)
    blocks=np.array([order[d,c,:,:,r] for d,c,r in np.ndindex(24,6,2)])
    shuffle=np.random.default_rng([26122776,24,78]).permutation(288)
    assert np.array_equal(blocks[shuffle],data['groups']) and np.array_equal(blocks[shuffle],z['groups'])
    locate={int(q[0,0]):i for i,q in enumerate(blocks[shuffle])}
    totals={(a,c):[] for a in ARMS for c in CASES}
    locked={}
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
        for c,r in np.ndindex(6,2):
            packets=edges(d,r)
            audio=np.stack([place(wave,c,r,packets,k) for k in SHIFTS])
            layout=max(layout,independent_layout(d,c,r,wave,info,audio,SHIFTS))
            for pos,(k,trace) in enumerate(zip(SHIFTS,audio)):
                phases=cycle(trace)
                phase=max(phase,verify_cycle(*phases))
                for ph,x in enumerate(phases):
                    i=int(order[d,c,ph,pos,r])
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
                    sub=subbands(x,times,k)
                    fine=max(fine,float(np.max(abs(sub.ravel()-part(data,'fU',i)),initial=0)))
                    track=data['tracks'][i]
                    peaks=retained_peaks(track,ticks)
                    found=part(data,'times',i)
                    assert len(peaks)==len(found)
                    assert all(matches_fine(track,ticks,j,int(t))[0] for j,t in zip(peaks,found))
                    for a in ARMS:
                        features[i,a]=readout(data,i,a)
                    for a in ('D','K'):
                        ts,vectors=features[i,a]
                        y=contrast(data['latent'][i],ticks,ts)
                        if len(ts):
                            latent=max(latent,float(np.max(abs(y-vectors))))
        for case,c in enumerate(CASES):
            for j,a in enumerate(ARMS):
                key=(d,a,c)
                rows=[]
                for r in (0,1):
                    q=target(d,r,c,info)
                    i=locate[int(order[d,case,0,0,r])]
                    tr=[features[u,a] for u in blocks[shuffle[i]].ravel()]
                    v=audit_group(z,i,j,tr,info[r][case+1]['samples'],c,q)
                    locked[key+(r,)]=v
                    compare_fields(v,rec[key+(r,)])
                    rows.append(v)
                result=aggregate(rows)
                compare_fields(result,scenes[key])
                totals[a,c].append(result)
    assert len(locked)==2016 and z['gaps'].shape==(4032,)
    audit_totals(totals,json.loads((ROOT/'s76-results.json').read_text()),locked)
    assert peak<1.e-7 and fine<1.e-6 and latent<1.e-7 and len(checked)==3456 and len(schedules)==48
    assert phase<1.e-10 and abs(phase-seal['rotation'])<1.e-12
    measures=np.stack(clean)
    print('Clean Ref minimum, target maximum, subband error',measures[:,0].min(),*measures[:,1:].max(axis=0))
    print('PASS 3456 native hashes, 4032 slots, 2016 records, 1008 scenes, layout',layout,
          'wave',high,'phase',phase,'centroid',peak,'subband vectors',fine,'codec vectors',latent,
          'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
