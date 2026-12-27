"""Check S70 inputs and reconstruct the locked similarities from the stored features."""
import sys,csv,json,time,hashlib
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s70_source import render,parameters,crop,sha,CASES,SHIFTS,ARMS
from s70_predict import load,SEAL,LOCK,PRED
from s70_clean_check import verify
from s69_clocks import derive_clock,verify_clock,verify_crops
from s61_audit import native
from s70_bands import clean_check
from scipy.signal import fftconvolve
from s56_detector import retained_peaks
from s58_verify import matches_fine
TRUTH=ROOT/'s70-truth.json'
LEDGER=ROOT/'s70-ledger.json'


def table(name,n):
    with (ROOT/('s70-'+name+'.csv')).open(newline='') as f:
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
    points=np.array(times,dtype=np.int64)//88200+s-16000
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
    ok.append(match(tracks[0]+tracks[2]+tracks[3]))
    expected.append(merge([expected[q] for q in (0,2,3)]) if ok[4] else None)
    valid.append(valid[0] and valid[2] and valid[3])
    assert z['ready'][i,j].tolist()==ok
    result=[]
    present=False
    for k,g in enumerate(expected):
        loc=35*i+5*j+k
        u,v=z['ptr'][loc:loc+2]
        assert (g is None)==(u==v)
        if g is not None:
            present=True
            saved=z['g'][u:v].reshape(g.shape)
            np.testing.assert_allclose(saved,g,atol=1.e-8,rtol=0)
            assert abs(np.linalg.norm(saved)-1.)<1.e-8 and abs(saved.sum(axis=1)).max()<1.e-7
            # Use the verified lock for subsequent scores at 10-decimal ties.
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


def clock_record(gs,rec):
    rs=[residual(x) for x in gs[:4]]
    out=dict(available=0,near=-2.,sides=-2.,delta=-2.,hit=0)
    if all(v is not None for v in rs):
        n,l,r=[float(rs[0][I,J]@v[I,J]) for v in rs[1:]]
        avg=(l+r)*.5
        out=dict(available=1,near=n,sides=avg,delta=n-avg,hit=int(n>=avg+.05))
    compare_fields(out,rec)
    return out


def shuffled(d,signs):
    gen=np.random.Generator(np.random.PCG64([26122770,d,30]))
    first=np.array([gen.permutation(np.arange(30)) for _ in range(199)])
    gen=np.random.Generator(np.random.PCG64([26122770,d,31]))
    second=[]
    for _ in range(199):
        order=np.arange(30)
        for group in (np.where(signs<0)[0],np.where(signs>0)[0]):
            order[group]=group[gen.permutation(len(group))]
        second.append(order)
    perm=np.array([first,second])
    assert np.all(signs[perm[1]]==signs)
    return perm[:,:,I],perm[:,:,J]


BOUNDARIES=[]


def transfer(m1,m2,where,perm,record,panel):
    x,y=residual(m1),residual(m2)
    if x is None or y is None:
        assert np.all(panel==-2.)
        result=dict(valid=0,full=-2.,score=-2.,excess=-2.,reach=-1,extra=-2.,within=-1,hit=0,grade=0)
    else:
        full=float(np.trace(m1@m2[np.ix_(where,where)]))
        # Score upper triangles only, indexing B directly by its native slots.
        source=x[I,J]
        score=float(source@y[where[I],where[J]])
        s,t=perm
        controls=y[where[s],where[t]]@source
        np.testing.assert_allclose(controls,panel,atol=1.e-9,rtol=0)
        excess,extra=np.mean(score-controls,axis=1)
        reach,within=np.sum(np.round(controls,10)>=np.round(score,10),axis=1)
        # When two accumulation orders straddle a rounding boundary,
        # require direct agreement on the original stored 10-decimal inputs.
        if reach!=int(record['reach']) or within!=int(record['within']):
            assert np.max(abs(controls-panel))<1e-12 and abs(score-float(record['score']))<1.e-12
            BOUNDARIES.append((record['draw'],record['arm'],record['case'],record['view']))
            reach,within=np.sum(np.round(panel,10)>=np.round(float(record['score']),10),axis=1)
        passed=excess>=.1 and reach<10
        result=dict(valid=1,full=full,score=score,excess=excess,reach=reach,extra=extra,within=within,
                    hit=int(passed),grade=int(passed and extra>=.05 and within<10))
    compare_fields(result,record)
    return result


def summary(group,report):
    def agg(rows,counts,stats,valid):
        total={k:sum(int(v[k]) for v in rows) for k in counts}
        for k in stats:
            a=[float(v[k]) for v in rows if v[valid]]
            total[k]=float(np.median(a)) if a else None
        return total
    totals={}
    for key,items in group.items():
        a,c=key
        assert len(items)==24
        scene,base,pool=zip(*items)
        values=agg(scene,('quiet','present','available','clock','paired','gain','loss'),('near','sides','delta'),'available')
        stats=report['totals'][a][c]
        compare_fields(values,stats)
        for name,rows in (('base',base),('pool',pool)):
            sums=agg(rows,('valid','hit','grade'),('full','score','excess','extra'),'valid')
            compare_fields(sums,stats[name])
            if name=='pool':
                values.update(sums)
        totals[key]=values
    def good(a,c,k='hit'):
        return totals[a,c][k]>19
    def null(a,c,k='hit'):
        return good(a,c,'valid') and totals[a,c][k]<2
    def clock(a):
        return good(a,'X','clock') and good(a,'Flat','clock')
    controls=all((good('B','Ref'),good('U','Ref'),good('U','X'),good('U','Rank'),good('U','Rank','grade'),
                  null('U','X','grade'),null('B','X'),null('T','X'),null('U','Flat')))
    def x(a):
        return controls and good(a,'Ref') and good(a,'X') and null(a,'Flat')
    def rank(a):
        return controls and good(a,'Rank') and good(a,'Rank','grade') and null(a,'X','grade') and null(a,'Flat')
    assert report['gates']==dict(clock=clock('H'),clock_shared=clock('H') and clock('D'),controls=controls,
          transfer=x('H'),transfer_shared=x('H') and x('D'),grade=rank('H'),grade_shared=rank('H') and rank('D'),
          pooling=x('H') and good('H','X','gain') and totals['H','X']['loss']<2)


def main():
    start=time.process_time()
    seal=json.loads(SEAL.read_text())
    assert seal['prior']==36754 and sha(TRUTH)==seal['truth']
    assert len({v['input'] for v in seal['inputs']})==len({v['codec'] for v in seal['inputs']})==1920
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    ledger=json.loads(LEDGER.read_text())
    assert sha(LOCK)==ledger['lock'] and all(sha(ROOT/k)==v for k,v in ledger['files'].items())
    data=load()
    truth=json.loads(TRUTH.read_text())
    with np.load(PRED,allow_pickle=False) as file:
        z={k:file[k] for k in file.files}
    assert z['ptr'].shape==(8401,) and z['ptr'][0]==0 and z['ptr'][-1]==len(z['g'])
    assert np.all(np.diff(z['ptr'])>=0)
    panel=np.load(ROOT/'s70-panels.npy',allow_pickle=False)
    assert panel.shape==(1680,2,199)
    def name(w):
        return int(w['draw']),w['arm'],w['case']
    rec={name(w)+(w['view'],):(w,panel[j]) for j,w in enumerate(table('records',1680))}
    clocks={name(w)+(int(w['receiver']),):w for w in table('clock',1680)}
    scenes={name(w):w for w in table('scenes',840)}
    assert len(rec)==len(clocks)==1680 and len(scenes)==840
    order=np.random.default_rng([26122770,24,70]).permutation(1920).reshape(24,5,8,2)
    bundles=np.array([[order[d,c,j::4,r] for j in range(4)] for d,c,r in np.ndindex(24,5,2)])
    shuffle=np.random.default_rng([26122770,24,71]).permutation(240)
    assert np.array_equal(bundles[shuffle],data['bundles']) and np.array_equal(bundles[shuffle],z['bundles'])
    locate={int(q[0,0]):i for i,q in enumerate(bundles[shuffle])}
    group={(a,c):[] for a in ARMS for c in CASES}
    high=peak=fine=0.
    pairs=0
    clean=[]
    for d in range(24):
        wave,info,_=render(d)
        high=max(high,verify(d,wave,info))
        clean.append(clean_check(d,wave))
        lo,hi,err=clean[-1]
        assert lo>159 and max(hi,err)<.01
        features={}
        for c,r in np.ndindex(5,2):
            audio=np.stack([crop(wave,c,r,s) for s in SHIFTS])
            pairs+=verify_crops(audio)
            for k,s in enumerate(SHIFTS):
                i=int(order[d,c,k,r])
                assert truth[i]==dict(row=i,draw=d,case=CASES[c],receiver=r,shift=s,**info[r][c])
                ticks=data['ticks'][i]
                assert verify_clock(s,ticks)
                x=audio[k]
                assert hashlib.sha256(x.tobytes()).hexdigest()==seal['inputs'][i]['input']
                times,b=native(x,ticks,16000-s)
                assert list(times)==part(data,'native',i).tolist()
                peak=max(peak,float(np.max(abs(b-part(data,'B',i)),initial=0)))
                u=subbands(x,times,s)
                fine=max(fine,float(np.max(abs(u.ravel()-part(data,'U',i)),initial=0)))
                raw=data['tracks'][i]
                p=retained_peaks(raw,ticks)
                found=part(data,'times',i)
                assert len(p)==len(found)
                assert all(matches_fine(raw,ticks,j,int(u))[0] for j,u in zip(p,found))
                for a in ARMS:
                    features[i,a]=readout(data,i,a)
        signs=np.array(info[0][1]['labels'])
        perm=shuffled(d,signs)
        where=np.array([info[1][1]['identity'].index(j) for j in range(30)])
        assert np.array_equal(signs,np.array(info[1][1]['labels'])[where])
        for case,c in enumerate(CASES):
            for j,a in enumerate(ARMS):
                key=(d,a,c)
                signals=[]
                measured=[]
                noise_free=True
                exists=False
                for r in range(2):
                    i=locate[int(order[d,case,0,r])]
                    tr=[[features[q,a] for q in row] for row in bundles[shuffle[i]]]
                    noise_free=noise_free and all(len(t)==0 for pair in tr for t,g in pair)
                    gs,present=verify_bundle(z,i,j,tr,info[r][case]['samples'])
                    exists=exists or present
                    signals.append(gs)
                    measured.append(clock_record(gs,clocks[key+(r,)]))
                outcomes=[]
                for k,view in ((0,'base'),(4,'pool')):
                    outcomes.append(transfer(signals[0][k],signals[1][k],where,perm,*rec[key+(view,)]))
                valid=all(q['available'] for q in measured)
                paired=all(q['valid'] for q in outcomes)
                change=(outcomes[1]['excess']-outcomes[0]['excess']) if paired else 0.
                result=dict(quiet=int(noise_free),present=int(exists),available=int(valid),paired=int(paired),
                            clock=int(all(t['hit'] for t in measured)),gain=int(change>=.05),loss=int(change<=-.05))
                for k in ('near','sides','delta'):
                    result[k]=(measured[0][k]+measured[1][k])/2 if valid else -2.
                compare_fields(result,scenes[key])
                group[a,c].append((result,*outcomes))
    summary(group,json.loads((ROOT/'s70-results.json').read_text()))
    assert peak<1.e-7 and fine<1.e-6 and pairs==6720
    measures=np.stack(clean)
    print('Clean Ref minimum, target maximum, subband error',measures[:,0].min(),*measures[:,1:].max(axis=0))
    print('Rounding boundary comparisons',len(BOUNDARIES))
    print('PASS 1920 native hashes, 6720 overlaps, 8400 matrix slots, 668640 shuffled entries, 840 draw rows,',
          'wave',high,'centroid',peak,'subband Gram',fine,'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
