"""Check S74 inputs and reconstruct the locked similarities from the stored features."""
import sys,csv,json,time,hashlib
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s74_source import render,place,edges,sha,CASES,SHIFTS,ARMS,BASE,cycle
from s74_predict import load,SEAL,LOCK,PRED
from s74_clean_check import verify
from s74_checks import derive_clock,verify_clock,verify_layout
from s74_clean_check import TAPS
from s61_audit import native,contrast
from s74_phase_check import verify_cycle
from s74_bands import clean_check
from s74_projection_check import reference
from scipy.signal import fftconvolve
from s56_detector import retained_peaks
from s58_verify import matches_fine
TRUTH=ROOT/'s74-truth.json'
LEDGER=ROOT/'s74-ledger.json'


def table(name,n):
    with (ROOT/('s74-'+name+'.csv')).open(newline='') as f:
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


FLAGS='validR callR hitR validC callC hitC validV callV hitV full spectral covered beyond spread reduced preserved clock'.split()
COUNTS='peaks availableR availableC availableV'.split()
DETAIL='L A F extra rest WR WC WV drop vsV qR qC qV'.split()


def independent_layout(d,c,r,wave,info,audio,ks):
    def taper(x,n):
        # sin squared, evaluated independently of the cosine window.
        m=np.minimum(np.arange(len(x)),np.arange(len(x))[::-1])
        return x*np.sin(.5*np.pi*np.minimum(1.,m/n))**2
    generator=np.random.Generator(np.random.PCG64([26122774,d,100*r+7]))
    generator.uniform(.60,.85)
    sd=generator.uniform(.0030,.0044)*(1.+r*.1)*3
    g=np.random.Generator(np.random.PCG64([26122774,d,40+r]))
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
    if c=='Noise':
        return None
    sign=np.asarray(info[r][1]['labels'])
    if c in ('X','Flat'):
        return sign
    out=np.zeros(30)
    ids=np.asarray(info[r][1]['identity'])
    for a in (-1,1):
        rng=np.random.default_rng([26122774,d,4+a])
        idx=np.flatnonzero(sign==a)
        out[idx[np.argsort(ids[idx])]]=a*rng.permutation(np.arange(1,30,2))/30
    return out


def audit_group(z,i,j,tracks,times,c,q,perms):
    pairs=[tracks[a:a+2] for a in (0,2,4)]
    matches=[match(p) for p in pairs]+[match(tracks)]
    assert matches==z['ready'][i,j].tolist()
    assert [len(t) for t,g in tracks]==z['counts'][i,j].ravel().tolist()
    valid=len(times)==30 and all(len(t)==30 and all(abs(int(u)-v*88200)<=49392000
                for u,v in zip(t,times)) for t,g in tracks)
    row=dict(peaks=sum(len(t) for t,g in tracks),spectral=0,reduced=0,preserved=0,clock=0)
    row.update(dict.fromkeys(DETAIL,-3.))
    mats={}
    for x,(m,name) in enumerate(zip('RCV',('raw','clock','sham'))):
        g=None
        if min(matches) and len(tracks[0][0])>=10:
            obs=[]
            for t,w in tracks:
                p=reference(t,name)
                obs.append(None if p is None else normalized(p@w@p.T))
            g=merge([merge(obs[k:k+2]) for k in (0,2,4)])
        index=(i*7+j)*3+x
        b,e=z['ptr'][index:index+2]
        l,h=z['cuts'][index:index+2]
        assert (g is None)==(b==e)
        if g is not None:
            saved=z['g'][b:e].reshape(g.shape)
            np.testing.assert_allclose(g,saved,atol=1.e-8,rtol=0)
            assert abs(np.linalg.norm(saved)-1.)<1.e-8 and abs(saved.sum(axis=1)).max()<1.e-7
            mats[m]=saved
        labels=cut(g)
        assert labels==z['calls'][l:h].tolist(),(i,j,m)
        ok=valid and m in mats
        row['available'+m]=int(m in mats)
        row['valid'+m]=int(ok)
        row['call'+m]=int(bool(labels))
        if c=='X':
            row['hit'+m]=int(ok and bool(labels) and abs(np.asarray(labels)@q)>=22)
        else:
            row['hit'+m]=int((ok or c=='Noise') and not labels)
    row['full']=int(valid and len(mats)==3)
    null=None
    if not row['validR']:
        return row,null
    q=normalized(q.astype(float)-np.mean(q))
    raw=mats['R']
    left,w,_=np.linalg.svd((raw+raw.T)*.5)
    if min(w[k]-w[k+1] for k in range(4))>1.e-8:
        axes=left[:,:4].T
        power=(axes@q)**2
        f=float(sum(power))
        row.update(spectral=1,L=power[0],A=max(power),F=f,extra=sum(power[1:]),rest=f-max(power))
        null=np.sum((axes@q[perms].T)**2,axis=0)
    if row['full']:
        actual=np.array(times,dtype=np.int64)*88200
        space=reference(actual,'raw')-reference(actual,'clock')
        for m,g in mats.items():
            row['W'+m]=np.trace(space@(g@g.T))
            if c!='Flat':
                row['q'+m]=np.sum(g*np.outer(q,q))
        row['drop']=row['WR']-row['WC']
        row['vsV']=row['WV']-row['WC']
        row['reduced']=int(row['WC']+.1<=min(row['WR'],row['WV']))
        row['preserved']=int(c!='Flat' and row['qC']>=max(.1,row['qR']-.05))
        row['clock']=int(row['reduced'] and (row['preserved'] or c=='Flat'))
    return row,null


def aggregate(rows,perms):
    assert len(rows)==len(perms)==4
    row={k:sum(v[k] for v in rows) for k in COUNTS}
    for k in FLAGS:
        if k not in ('covered','beyond','spread'):
            row[k]=(max if k.startswith('call') else min)(v[k] for v in rows)
    for k in DETAIL:
        nums=[v[k] for v in rows]
        row[k]=sum(nums)/4 if min(nums)>-2.99 else -3.
    row.update(minF=-3.,minExtra=-3.,minRest=-3.,ties=-1,covered=0,beyond=0,spread=0)
    if row['spectral']:
        for k,name in [('minF','F'),('minExtra','extra'),('minRest','rest')]:
            row[k]=min(v[name] for v in rows)
        assert all(len(v)==199 for v in perms)
        row['ties']=sum(int(np.round(min(w),10)>=np.round(row['minF'],10)) for w in zip(*perms))
        row['covered']=int(row['ties']<10 and row['minF']>=.5)
        row['beyond']=int(row['covered'] and row['minExtra']>=.2)
        row['spread']=int(row['beyond'] and row['minRest']>=.2)
    return row


def audit_totals(groups,report):
    table={}
    cross={}
    for key,rows in groups.items():
        a,c=key
        assert len(rows)==24
        entry={k:sum(t[k] for t in rows) for k in FLAGS+COUNTS}
        for k in DETAIL+['minF','minExtra','minRest','ties']:
            vs=[t[k] for t in rows if t[k] not in (-3.,-1)]
            entry[k]=float(np.median(vs)) if vs else None
        compare_fields(entry,report['totals'][a][c])
        table[key]=entry
    for a in ARMS:
        hit={m:np.array([min(groups[a,c][d]['hit'+m] for c in CASES) for d in range(24)]) for m in 'RCV'}
        cross[a]={m:int(np.sum(x)) for m,x in hit.items()}
        for m in 'RV':
            cross[a]['win'+m]=int(np.sum(hit['C']>hit[m]))
            cross[a]['lose'+m]=int(np.sum(hit['C']<hit[m]))
    assert cross==report['cross']
    ok=table['U','Noise']['availableR']==0 and cross['U']['R']>19
    ok=ok and min(table['U',c]['validR'] for c in CASES[:3])>19
    for a in ('T','B'):
        ok=ok and table[a,'X']['validR']>19 and table[a,'X']['hitR']<2
    gates={'control':ok}
    for a in ('H','D'):
        x=cross[a]
        t=table[a,'Flat']
        flags={k:ok and table[a,'X'][k]>19 and t['covered']<2 and t['spectral']>19
               for k in ('covered','beyond','spread')}
        flags['clock']=ok and min(t['clock'],table[a,'X']['clock'])>19
        flags['blind']=ok and x['C']>19 and max(table[a,c]['callC'] for c in CASES[1:])<2
        flags['gain']=flags['blind'] and min(x['winR'],x['winV'])>11 and max(x['loseR'],x['loseV'])<2
        if a=='H':
            gates.update(flags)
        else:
            gates.update({k+'_shared':v and gates[k] for k,v in flags.items()})
    assert gates==report['gates']


def main():
    start=time.process_time()
    seal=json.loads(SEAL.read_text())
    assert seal['prior']==47890 and sha(TRUTH)==seal['truth']
    assert len({v['input'] for v in seal['inputs']})==len({v['codec'] for v in seal['inputs']})==2304
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    ledger=json.loads(LEDGER.read_text())
    assert sha(LOCK)==ledger['lock'] and all(sha(ROOT/k)==v for k,v in ledger['files'].items())
    data=load()
    truth=json.loads(TRUTH.read_text())
    with np.load(PRED,allow_pickle=False) as file:
        z={k:file[k] for k in file.files}
    assert z['ptr'].shape==(8065,) and z['ptr'][0]==0 and z['ptr'][-1]==len(z['g'])
    assert np.all(np.diff(z['ptr'])>=0)
    rec={(int(w['draw']),w['arm'],w['case'],int(w['receiver']),int(w['k'])):w for w in table('records',2688)}
    scenes={(int(w['draw']),w['arm'],w['case']):w for w in table('scenes',672)}
    assert len(rec)==2688 and len(scenes)==672 and len(truth)==2304
    assert CASES==('X','Rank','Flat','Noise') and ARMS==('H','J','D','K','B','U','T')
    assert BASE==(0,64) and SHIFTS==(0,64,27,91)
    assert z['cuts'].shape==(8065,) and z['cuts'][0]==0 and z['cuts'][-1]==len(z['calls'])
    assert np.all(np.diff(z['cuts'])>=0)
    order=np.random.default_rng([26122774,24,74]).permutation(2304).reshape(24,4,2,3,2,2)
    blocks=np.array([order[d,c,k,:,:,r] for d,c,k,r in np.ndindex(24,4,2,2)])
    shuffle=np.random.default_rng([26122774,24,75]).permutation(384)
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
                    i=int(order[d,c,pos%2,ph,pos//2,r])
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
        perms=[]
        for stream in (30,31):
            gen=np.random.Generator(np.random.PCG64([26122774,d,stream]))
            orders=np.tile(np.arange(30),(199,1))
            for v in orders:
                gen.shuffle(v)
            perms.append(orders)
        for case,c in enumerate(CASES):
            for j,a in enumerate(ARMS):
                key=(d,a,c)
                rows=[]
                simulated=[]
                for r in (0,1):
                    q=target(d,r,c,info)
                    for pos in range(2):
                        i=locate[int(order[d,case,pos,0,0,r])]
                        tr=[features[u,a] for u in blocks[shuffle[i]].ravel()]
                        v,randomized=audit_group(z,i,j,tr,info[r][case+1]['samples'],c,q,perms[r])
                        compare_fields(v,rec[key+(r,BASE[pos])])
                        rows.append(v)
                        simulated.append(randomized)
                result=aggregate(rows,simulated)
                compare_fields(result,scenes[key])
                totals[a,c].append(result)
    audit_totals(totals,json.loads((ROOT/'s74-results.json').read_text()))
    assert peak<1.e-7 and fine<1.e-6 and latent<1.e-7 and len(checked)==2304 and len(schedules)==48
    assert phase<1.e-10 and abs(phase-seal['rotation'])<1.e-12
    measures=np.stack(clean)
    print('Clean Ref minimum, target maximum, subband error',measures[:,0].min(),*measures[:,1:].max(axis=0))
    print('PASS 2304 native hashes, 8064 slots, 2688 records, 672 scenes, layout',layout,
          'wave',high,'phase',phase,'centroid',peak,'subband Gram',fine,'latent Gram',latent,
          'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
