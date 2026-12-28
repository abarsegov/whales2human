"""Check S78 inputs and reconstruct the locked similarities from the stored features."""
import sys,csv,json,time,hashlib
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s78_source import render,place,edges,sha,CASES,SHIFTS,ARMS,cycle
from s78_predict import load,SEAL,LOCK,PRED
from s78_clean_check import verify
from s78_checks import derive_clock,verify_clock,verify_layout
from s78_clean_check import TAPS
from s61_audit import native,contrast
from s78_phase_check import verify_cycle
from s78_bands import clean_check
from s78_gram_check import reference
from s78_geometry_check import reference as geometry_oracle
from s78_bridge_check import bridge
from s78_preflight import manifest
from scipy.signal import fftconvolve
from s56_detector import retained_peaks
from s58_verify import matches_fine
TRUTH=ROOT/'s78-truth.json'
LEDGER=ROOT/'s78-ledger.json'


def table(name,n):
    with (ROOT/('s78-'+name+'.csv')).open(newline='') as f:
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


FLAGS='valid call oldcall geocall geohit candidate radial axial candhit hit oldhit'.split()
COUNTS=['peaks','available']
MODES=('K4','V4')
POS=('X','Match')
NEG=('Noise','Flat','Rank','Burst','Ring','Smooth','Sharp')


def independent_layout(d,c,r,wave,info,audio,ks):
    def taper(x,n):
        # sin squared, evaluated independently of the cosine window.
        m=np.minimum(np.arange(len(x)),np.arange(len(x))[::-1])
        return x*np.sin(.5*np.pi*np.minimum(1.,m/n))**2
    generator=np.random.Generator(np.random.PCG64([26122778,d,100*r+7]))
    generator.uniform(.60,.85)
    sd=generator.uniform(.0030,.0044)*(1.+r*.1)*3
    g=np.random.Generator(np.random.PCG64([26122778,d,40+r]))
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


def retained(xs):
    n=len(xs[0])
    h=np.eye(n)-1/n
    y=[h@x for x in xs]
    norm=np.array([np.sqrt(np.linalg.norm(v@v.T)) for v in y])
    if min(norm)**2<=1.e-10:
        return -3.
    traces=np.array([[np.sum(a*b) for a in y] for b in y])/np.outer(norm,norm)
    return traces.sum()/(4*np.trace(traces))


def audit_group(z,i,j,tracks,times,c,q):
    sets=[tracks[a:a+4] for a in (0,4,8)]
    flags=[match(p) for p in sets]+[match(tracks)]
    assert flags==z['ready'][i,j].tolist()
    assert [len(t) for t,g in tracks]==z['counts'][i,j].ravel().tolist()
    valid=len(times)==30 and all(len(t)==30 and all(abs(int(u)-v*88200)<=49392000
                for u,v in zip(t,times)) for t,g in tracks)
    out={}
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
        r,lead,sign,geo=geometry_oracle(g)
        f,decision=bridge(g,sign,geo)
        np.testing.assert_allclose([r,lead,f],z['stats'][index],atol=1.e-8,rtol=0)
        for key,values in [('candidate',sign),('binary',geo),('final',decision)]:
            start,end=z[key+'_ptr'][index:index+2]
            assert values==z[key][start:end].tolist(),(i,j,m,key)
        old=cut(g)
        assert old==z['calls'][l:h].tolist()
        good=valid and r>=0 and lead>=0 and g is not None
        def correct(v):
            if not good or not v or q is None:
                return -1
            return int(15+abs(np.dot(q,v))/2)
        def passes(v):
            if c in POS:
                return correct(v)>25
            return not v and (good or c=='Noise')
        out[m]=dict(peaks=sum(len(t) for t,g in tracks),available=int(g is not None),
                    call=int(bool(decision)),oldcall=int(bool(old)),geocall=int(bool(geo)),candidate=int(bool(sign)),
                    valid=int(good),R=r if good else -3.,L=lead if good else -3.,F=f if good else -3.,
                    radial=int(good and r<=.4),axial=int(good and lead>=.75),
                    correct=correct(sign),candhit=int(correct(sign)>25),
                    hit=int(passes(decision)),oldhit=int(passes(old)),geohit=int(passes(geo)))
    return out


def aggregate(rows):
    assert len(rows)==2
    result={k:sum(t[k] for t in rows) for k in COUNTS}
    for k in FLAGS:
        result[k]=(max if k in ('call','oldcall','geocall') else min)(v[k] for v in rows)
    for k in ['R','L','F']:
        result[k]=sum(v[k] for v in rows)/2 if min(v[k] for v in rows)>=0 else -3.
    return result


def audit_totals(groups,report,locked,pairs):
    table={}
    results={}
    for (a,m,c),rows in groups.items():
        assert len(rows)==24
        entry={k:sum(t[k] for t in rows) for k in FLAGS+COUNTS}
        for key in ('R','L','F'):
            values=[u[key] for u in rows if u[key]>=0]
            entry[key]=float(np.median(values)) if values else None
        compare_fields(entry,report['totals'][a][m][c])
        table[a,m,c]=entry
    for a in ARMS:
        for m in MODES:
            joint,old,geo=(np.array([all(groups[a,m,c][d][k] for c in CASES)
                                 for d in range(24)]) for k in ('hit','oldhit','geohit'))
            cal=np.array([all(groups[a,m,c][d]['hit'] for c in CASES if c!='Sharp') for d in range(24)])
            metric=dict(joint=int(sum(joint)),old=int(sum(old)),wins=int(sum(joint & ~geo)),
                        losses=int(sum(geo & ~joint)),geometry=int(sum(geo)),calibration=int(sum(cal)))
            for name in ('Smooth','Sharp'):
                d=groups[a,m,name]
                assert all(v['call']<=v['geocall'] for v in d)
                metric[name+'Removed']=sum(v['geocall']-v['call'] for v in d)
                metric[name+'Retained']=sum(v['call'] for v in d)
            values=[dict(joint=int(j),old=int(o),geometry=int(g),calibration=int(ok))
                    for j,o,g,ok in zip(joint,old,geo,cal)]
            for name,tag,p,q,threshold in [('axis','L','Match','Ring',.125),
                                            ('radius','R','Rank','Match',.2),
                                            ('sharp','F','Match','Sharp',.2),
                                            ('smooth','F','Match','Smooth',.2)]:
                def matrix(case):
                    return np.array([[locked[d,a,case,r,m][tag] for r in (0,1)] for d in range(24)])
                x,y=matrix(p),matrix(q)
                valid=(x>=0)&(y>=0)
                complete=valid.all(axis=1)
                diff=np.where(valid,x-y,-100.)
                meets=diff.min(axis=1)>=threshold
                metric[name]=int(sum(meets))
                metric[name+'full']=int(sum(complete))
                metric[name+'Median']=float(np.median(diff[complete].mean(axis=1))) if complete.any() else None
                for d,v in enumerate(values):
                    v[name+'0'],v[name+'1']=diff[d]
                    v[name]=int(meets[d])
                    v[name+'full']=int(complete[d])
            for d,v in enumerate(values):
                v['both']=min(v['smooth'],v['sharp'])
                compare_fields(v,pairs[a,m,d])
            metric['both']=sum(v['both'] for v in values)
            compare_fields(metric,report['cross'][a][m])
            results[a,m]=metric
    ctrl=all(results['U',m]['calibration']>19 and table['U',m,'Sharp']['valid']>19 and table['U',m,'Noise']['available']==0 for m in MODES)
    for a in ('B','T'):
        for c in POS:
            for m in MODES:
                v=table[a,m,c]
                ctrl=ctrl and v['hit']<2 and v['valid']>19
    checks={'control':ctrl}
    for a in ('H','D'):
        v=results[a,'V4']
        blind=ctrl and v['joint']>19 and max(table[a,'V4',c]['call'] for c in NEG)<2
        flags=dict(blind=blind,gain=blind and v['wins']>11 and v['losses']<2,
                   radius=ctrl and v['radius']>19,axis=ctrl and v['axis']>19,
                   sharp=ctrl and v['sharp']>19,smooth=ctrl and v['smooth']>19,
                   candidate=ctrl and all(table[a,'V4',c]['candhit']>19 for c in POS))
        if a=='H':
            checks.update(flags)
        else:
            checks.update({k+'_shared':bool(v and checks[k]) for k,v in flags.items()})
    assert checks==report['gates']


def main():
    start=time.process_time()
    seal=json.loads(SEAL.read_text())
    prescan=manifest()
    assert seal['preflight']==sha(ROOT/'s78-preflight.json') and seal['inputs']==prescan['inputs']
    assert seal['layouts']==prescan['layouts'] and seal['scripts']==prescan['scripts']
    assert seal['prior']==59194 and sha(TRUTH)==seal['truth']
    assert len({v['input'] for v in seal['inputs']})==len({v['codec'] for v in seal['inputs']})==5184
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    ledger=json.loads(LEDGER.read_text())
    assert sha(LOCK)==ledger['lock'] and all(sha(ROOT/k)==v for k,v in ledger['files'].items())
    data=load()
    truth=json.loads(TRUTH.read_text())
    with np.load(PRED,allow_pickle=False) as file:
        z={k:file[k] for k in file.files}
    assert z['ptr'].shape==(6049,) and z['ptr'][0]==0 and z['ptr'][-1]==len(z['g'])
    assert np.all(np.diff(z['ptr'])>=0)
    rec={(int(w['draw']),w['arm'],w['case'],int(w['receiver']),w['mode']):w for w in table('records',6048)}
    scenes={(int(w['draw']),w['arm'],w['case'],w['mode']):w for w in table('scenes',3024)}
    pairs={(w['arm'],w['mode'],int(w['draw'])):w for w in table('pairs',336)}
    assert len(rec)==6048 and len(scenes)==3024 and len(truth)==5184 and len(pairs)==336
    for name in ['binary','candidate','final']:
        ptr=z[name+'_ptr']
        assert ptr.shape==(6049,) and ptr[0]==0 and ptr[-1]==len(z[name]) and min(np.diff(ptr))>=0
    assert CASES==('X','Rank','Flat','Match','Burst','Ring','Smooth','Sharp','Noise') and ARMS==('H','J','D','K','B','U','T')
    assert SHIFTS==(0,64,128,192)
    assert z['cuts'].shape==(6049,) and z['cuts'][0]==0 and z['cuts'][-1]==len(z['calls'])
    assert np.all(np.diff(z['cuts'])>=0)
    order=np.random.default_rng([26122778,24,81]).permutation(5184).reshape(24,9,3,4,2)
    blocks=np.array([order[d,c,:,:,r] for d,c,r in np.ndindex(24,9,2)])
    shuffle=np.random.default_rng([26122778,24,82]).permutation(432)
    assert np.array_equal(blocks[shuffle],data['groups']) and np.array_equal(blocks[shuffle],z['groups'])
    locate={int(q[0,0]):i for i,q in enumerate(blocks[shuffle])}
    totals={(a,m,c):[] for a in ARMS for m in MODES for c in CASES}
    locked={}
    high=peak=fine=layout=phase=latent=0.
    clean=[]
    checked=set()
    schedules=set()
    for d in range(24):
        wave,info,_=render(d)
        high=max(high,verify(d,wave,info))
        assert np.max(abs(np.array(prescan['clean'][d])-clean_check(d,wave)))<1.e-8
        clean.append(np.array(prescan['clean'][d]))
        lo,hi,err=clean[-1]
        assert lo>159 and max(hi,err)<.01
        for r in (0,1):
            times=info[r][1]['samples']
            assert 35000<=times[0]<=36500 and min(np.diff(times))>=2850 and max(np.diff(times))<=3250
            schedules.add(tuple(times))
        features={}
        for c,r in np.ndindex(9,2):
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
                    q=np.asarray(info[r][1]['labels']) if c in POS+('Rank','Smooth','Sharp') else None
                    i=locate[int(order[d,case,0,0,r])]
                    tr=[features[u,a] for u in blocks[shuffle[i]].ravel()]
                    v=audit_group(z,i,j,tr,info[r][case+1]['samples'],c,q)
                    for m in MODES:
                        locked[key+(r,m)]=v[m]
                        compare_fields(v[m],rec[key+(r,m)])
                    rows.append(v)
                for m in MODES:
                    pair=aggregate([v[m] for v in rows])
                    compare_fields(pair,scenes[key+(m,)])
                    totals[a,m,c].append(pair)
    assert len(locked)==6048 and z['stats'].shape==(6048,3)
    audit_totals(totals,json.loads((ROOT/'s78-results.json').read_text()),locked,pairs)
    assert peak<1.e-7 and fine<1.e-6 and latent<1.e-7 and len(checked)==5184 and len(schedules)==48
    assert phase<1.e-10 and abs(phase-seal['rotation'])<1.e-12
    measures=np.stack(clean)
    print('Clean Ref minimum, target maximum, subband error',measures[:,0].min(),*measures[:,1:].max(axis=0))
    print('PASS 5184 native hashes, 6048 slots, 6048 records, 3024 scenes, 336 pairs, layout',layout,
          'wave',high,'phase',phase,'centroid',peak,'subband vectors',fine,'codec vectors',latent,
          'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
