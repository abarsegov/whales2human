"""Independent S92 reconstruction. No imports from the scoring or locking programs."""
import csv, itertools, json, sys, time, hashlib, math
from pathlib import Path
from fractions import Fraction
import numpy as np
from scipy.special import betaincinv
ROOT=Path(__file__).resolve().parent
ARMS='HDJKULWA'
CLOCKS=['Own','Common']
CASES=['Free','Held','Burst']
MODES=['Same','Shift']
TAGS=['A2','Q8','A0','A1','B0','B1','Ratio','Minus','Plus']
DIR=TAGS[2:6]


def gen(d,s):
    return np.random.Generator(np.random.PCG64([26123090 if d<20 or (d,s)==(24,91) else 26123191,d,s]))


def reconstruct(d):
    g=gen(d,1)
    parity=g.integers(2)
    slots=[]
    for sign in (-1,1):
        options=[(x,y) for x,y in itertools.product(range(2),repeat=2)]
        special=sign==2*parity-1
        keep=[pair for pair in options if (pair[0]==pair[1])==special]
        omit=keep[g.integers(2)]
        for x,y in options:
            for _ in range(3 if (x,y)==omit else 4):
                slots.append((sign,x,1-x,y,1-y))
    order=g.permutation(30)
    sign,*labels=np.array(slots)[order].T
    assert (labels[0]==labels[2]).sum()==15 and len(set(sign))==2
    for direction in (-1,1):
        assert sorted(sum((sign==direction)&(labels[0]==x)&(labels[2]==y)) for x,y in options)==[3,4,4,4]
    t=gen(d,2)
    times=[int(t.integers(35000,36501))]
    for interval in t.integers(2850,3251,29):
        times.append(times[-1]+int(interval))
    return dict(sign=sign.tolist(),roles=np.array(labels).tolist(),samples=times)



def sha(name):
    return hashlib.sha256((ROOT/name).read_bytes()).hexdigest()


def load(name):
    return json.loads((ROOT/name).read_text())


def lines(name):
    with (ROOT/name).open(newline='') as stream:
        return list(csv.DictReader(stream))


def exact(x,y):
    a=Fraction.from_float(float(x))
    b=Fraction.from_float(float(y))
    return round((b-a)*100000000/(b+a)) if a+b else 0


def compute(mat,raw,roles):
    # Explicitly enumerate both permutations and the true candidate in each direction.
    wins=np.zeros((2,4,30),int)
    pair=np.zeros((2,30),int)
    scaled=np.zeros_like(wins)
    orient=np.zeros_like(wins)
    effects=np.zeros((3,2,30),int)
    for pos,slot in np.ndindex(2,30):
        v=mat[pos,slot]
        f=raw[pos,slot]
        mask=roles[:2,slot,None]==roles[2:,slot]
        pair[pos,slot]=np.sign(v[~mask].sum()-v[mask].sum())
        effects[:,pos,slot]=[v.trace()-v[::-1].trace(),v[1].sum()-v[0].sum(),
                              v[:,1].sum()-v[:,0].sum()]
        for side in range(2):
            for j in range(2):
                obs=v.T[j] if side else v[j]
                values=f.T[j] if side else f[j]
                target=(mask.T if side else mask)[j].argmax()
                i=side*2+j
                wins[pos,i,slot]=np.sign(obs[1-target]-obs[target])
                scaled[pos,i,slot]=exact(*values)
                orient[pos,i,slot]=1-2*target
    effects[0]*=-1
    alt=np.empty((2,4,30),int)
    sham=alt.copy()
    for i in range(30):
        training=slice(15,30) if i<15 else slice(0,15)
        total=scaled[:,:,training].sum(2)
        alt[:,:,i]=np.sign(15*scaled[:,:,i]-total)*orient[:,:,i]
        sham[:,:,i]=np.sign(15*scaled[:,:,i]+total)*orient[:,:,i]
    ratio=np.sign(scaled)*orient
    votes=[pair,wins.reshape(8,30),*wins.transpose(1,0,2)]
    votes.extend([v.reshape(8,30) for v in (ratio,alt,sham)])
    good=np.all(pair==1,axis=0)
    # Classify obstacles from the individual decisions, not the margin identities.
    block_c=(wins[:,:2,:]!=1).any((0,1))
    block_r=(wins[:,2:,:]!=1).any((0,1))
    assert np.all(~(wins==1).all((0,1))|good)
    losses=dict(Conly=int(sum(good&block_c&~block_r)),Ronly=int(sum(good&block_r&~block_c)),
                Both=int(sum(good&block_c&block_r)),changed=int((wins!=ratio).sum()))
    return effects,scaled,votes,losses


def low(n):
    return float(betaincinv(n,25-n,.05)) if n else 0.


def measure(v):
    credit=2*(v==1).sum(1)+(v==0).sum(1)
    shared=int((v==1).all(0).sum())
    return int(credit.sum()),shared,int(min(credit/60)>=.75 and shared/30>=.5),credit


def check_inputs():
    assert sha('s91-ledger.json')=='6e21ebdda7e7cf87bc3e0e5203e1b61be78af49f159856e3f7bebd445b57a6e8'
    old=load('s91-ledger.json')
    assert sha('s91-lock.json')==old['lock'] and sha('s91-truth.json')==old['truth']
    assert all(sha(n)==v for n,v in old['files'].items())
    s=load('s91-lock.json')
    for key,ext in [('preflight','json'),('scores','npz'),('seal','json')]:
        assert sha(f's91-{key}.{ext}')==s[key]
    ledger=load('s92-ledger.json')
    mark=load('s92-lock.json')
    assert sha('s92-lock.json')==ledger['lock'] and sha('s92-arrays.npz')==mark['arrays']
    assert all(sha(n)==v for n,v in {**ledger['files'],**mark['code'],**mark['sources']}.items())


def rowkey(r):
    return (int(r['draw']),r['arm'],r['clock'],r['case'],r['mode'])


def check_details():
    truth=load('s91-truth.json')['settings']
    assert [reconstruct(d) for d in range(24)]==truth
    earlier=[lines(f's91-{k}.csv') for k in ('assignment','query')]
    rows={rowkey(r):r for n in ('own','common') for r in lines('s92-'+n+'.csv')}
    assert len(rows)==len(earlier[0])==len(earlier[1])==2016
    with np.load(ROOT/'s91-scores.npz',allow_pickle=False) as f:
        data,values,counts=f['q'],f['val'],f['counts']
    with np.load(ROOT/'s92-arrays.npz',allow_pickle=False) as f:
        e,r=f['effects'],f['ratio']
    assert e.shape==(2016,3,2,30) and r.shape==(2016,2,4,30)
    for ix,old in enumerate(zip(*earlier)):
        key=rowkey(old[0])
        d,a,w,c,p=key
        assert key==rowkey(old[1])
        dst=rows[key]
        selector=(d,ARMS.index(a),CLOCKS.index(w),CASES.index(c))
        placements=[(0,0),(1,1)] if p=='Same' else [(0,1),(1,0)]
        q,raw=[np.array([v[selector][j,k] for j,k in placements]) for v in (data,values)]
        result=compute(q,raw,np.array(truth[d]['roles']))
        assert np.array_equal(e[ix],result[0]) and np.array_equal(r[ix],result[1])
        detector=0 if a in ['H','D','W'] else 1
        assert np.all(counts[d,detector,:3]==30)
        noise=int(counts[d,detector,3].min()>=30)
        assert int(dst['noise'])==noise
        for t,z in zip(TAGS,result[2]):
            pts,joint,ok,credit=measure(z)
            assert (pts,joint,ok)==tuple(int(dst[t+'_'+suffix]) for suffix in ['points','joint','ok'])
            if t in ('A2','Q8'):
                previous=old[int(t=='Q8')]
                assert list(credit)==[int(previous['q'+str(i)]) for i in range(len(z))]
                assert [joint,ok,noise,1,int((z==0).sum())]==[int(previous[k]) for k in ('same','passed','noise','complete','ties')]
        assert all(int(dst[k])==v for k,v in result[3].items())
    return rows


def verify_summary(rows):
    data=lines('s92-summary.csv')
    assert len(data)==84
    unique=set()
    for v in data:
        k=tuple(v[n] for n in ('arm','clock','case','mode'))
        assert k not in unique
        unique.add(k)
        g=[rows[(j,)+k] for j in range(24)]
        for t in TAGS:
            z=8 if t in ('Q8','Ratio','Minus','Plus') else 2
            assert abs(float(v[t+'rate'])-sum(int(x[t+'_points'])/(z*60) for x in g)/24)<1.e-12
            assert abs(float(v[t+'joint'])-sum(int(x[t+'_joint']) for x in g)/720)<1.e-12
            assert int(v[t+'pass'])==sum(int(x[t+'_ok']) for x in g)
        for name in ['changed','Conly','Ronly','Both','noise']:
            assert int(v[name])==sum(int(x[name]) for x in g)
        for label,chunk in [('all',g),('fresh',g[20:]),('early',g[:20])]:
            a,m,q,x=[sum(int(d[t+'_ok']) for d in chunk for t in keys)/len(keys)
                     for keys in (['A2'],DIR,['Q8'],['Minus'])]
            assert [float(v[label+p]) for p in 'AMQX']==[a,m,q,x]
            assert float(v[label+'gap'])==a-m and float(v[label+'cost'])==m-q


def verify_gates(rows):
    full=load('s92-gates.json')
    clean={}
    for a in ARMS:
        clean[a]=True
        for w,p in itertools.product(CLOCKS[:1 if a in 'WA' else 2],MODES):
            fake=[rows[d,a,w,'Burst',p] for d in range(24)]
            for name in ['noise']+[t+'_ok' for t in TAGS]:
                if sum(int(z[name]) for z in fake)>1:
                    clean[a]=False
    assert clean==full['clean']
    def calibrate(extra):
        checks=['A2_ok','Q8_ok']+(['Minus_ok'] if extra else [])
        return sum(all(rows[d,'U',w,c,m][t]=='1' for w,c,m,t in itertools.product(CLOCKS,CASES[:2],MODES,checks)) for d in range(24))
    n1=calibrate(False)
    n2=calibrate(True)
    assert (n1,n2)==(full['calibration'],full['correctedCalibration']) and low(20)>.5
    for a in ARMS:
        gate=full['details'][a]
        clocks=CLOCKS[:1 if a in 'WA' else 2]
        for c in CASES[:2]:
            robust=set(range(24))
            for p in MODES:
                item=gate[c+p]
                counts=[0,0,0]
                good=[]
                rescued=[]
                for d in range(24):
                    ok=[True]*4
                    for w in clocks:
                        v=rows[d,a,w,c,p]
                        def rate(tag):
                            return int(v[tag+'_points'])/(120 if tag=='A2' else 480)
                        if v['A2_ok']=='0': ok[0]=False
                        if sum(int(v[k+'_ok']) for k in DIR)>2: ok[1]=False
                        if rate('A2')-rate('Q8')<.05-1.e-12: ok[2]=False
                        if v['Minus_ok']=='0' or rate('Minus')-max(rate(k) for k in ['Q8','Ratio','Plus'])<.05-1.e-12:
                            ok[3]=False
                    for j in range(3): counts[j]+=int(ok[j])
                    if all(ok[:3]): good.append(d)
                    if ok[-1]: rescued.append(d)
                robust.intersection_update(rescued)
                assert counts==[item[k] for k in ('passA','fewQ','gain')]
                assert good==item['joint'] and rescued==item['rescueDraws']
                assert abs(low(len(good))-item['lower'])<1.e-12 and abs(low(len(rescued))-item['rescueLower'])<1.e-12
                assert item['advantage']==(clean[a] and clean['U'] and min(n1,len(good))>=20)
                assert item['rescue']==(clean[a] and clean['U'] and min(n2,len(rescued))>=20)
            assert gate[c+'Both']==dict(count=len(robust),robust=clean[a] and clean['U'] and min(n2,len(robust))>=20)
    assert full['diagnostic']==full['details']['H']['HeldSame']['advantage']


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required')
    start=time.process_time()
    check_inputs()
    rows=check_details()
    verify_summary(rows)
    verify_gates(rows)
    print('PASS reconstructed 120960 slot matrices, 2016 rows, 84 summaries and every gate CPU',round(time.process_time()-start,3))
