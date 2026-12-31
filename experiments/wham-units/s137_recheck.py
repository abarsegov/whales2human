"""Independent primal refit and loop-based verification of locked contrasts."""
from pathlib import Path
from fractions import Fraction as Q
from itertools import product
import numpy as np
from threadpoolctl import threadpool_limits
import csv,json,sys,time,hashlib,math

ROOT=Path(__file__).resolve().parent
ORDER='HCDURT'
A=range(12)
B=range(30)
C=range(2)
K=math.lcm(*range(1,31))


def read(n):
    return json.loads((ROOT/n).read_bytes())


def sha(n):
    return hashlib.sha256((ROOT/n).read_bytes()).hexdigest()


def records(n):
    with (ROOT/n).open(newline='',encoding='ascii') as f:
        return list(csv.DictReader(f))


def expect(row,**data):
    assert row=={k:str(v) for k,v in data.items()},(row,data)


def rng(*ix):
    return np.random.Generator(np.random.PCG64([261231136,*ix]))


def check_signals(side):
    stem=('s131-','s135-')[side]
    rows=records(stem+'detectors.csv')
    bank=np.zeros((24,2,2,2),dtype=int)
    assert len(rows)==576 and len({(v['slot'],v['detector']) for v in rows})==576
    with np.load(ROOT/(stem+'events.npz'),allow_pickle=False) as z:
        for row in rows:
            key=int(row['slot'])
            t=z[str(key)+'_'+row['detector']]
            assert len(t)==int(row['count'])
            if row['panel']=='N':
                assert row['eligible']=='0'
                continue
            assert len(t)==30 and row['eligible']=='1'
            bank[int(row['draw']),'BI'.index(row['panel']),int(row['record']),int(row['ms'])//30]=key
    ids=np.random.default_rng([[261231131,261231135][side],24,91]).permutation(288)
    assert np.array_equal(bank,ids.reshape(24,3,2,2)[:,:2].transpose(0,1,3,2))
    return bank


def normalized(x):
    s=np.sqrt(np.einsum('ij,ij->i',x,x))
    return np.divide(x,s[:,None],out=np.zeros_like(x),where=(s!=0)[:,None])


def features(side,family,ids,edited):
    blocks={'H':['H','HS'],'D':['D','DS'],'U':['U'],'T':['wh']}[family]
    vals=[]
    with np.load(ROOT/('s131-events.npz' if side==0 else 's135-events.npz'),allow_pickle=False) as z:
        for key in blocks:
            x=np.stack([z[str(i)+'_'+key] for i in ids.flat]).astype(float).reshape(192,30,-1)
            if side:
                with np.load(ROOT/'s137-events.npz',allow_pickle=False) as z2:
                    changed=np.stack([z2[str(i)+'_'+key] for i in edited.flat]).reshape(288,30,-1)
                x=np.concatenate((x,changed),axis=0)
            if family=='T':
                x/=1411200*1000
            else:
                x=x-x.sum(1,keepdims=True)/30
                power=np.dot(x[:96].ravel(),x[:96].ravel())/(96*30)
                x=x/np.sqrt(power*len(blocks))
            vals.append(x)
    arr=np.concatenate(vals,axis=2)
    full=arr.reshape(-1,2,2,2,30,arr.shape[-1])
    if family=='T':
        return {'T':full[12:]}
    tr=np.add(full[:12,:,:,0],full[:12,:,:,1]).reshape(1440,-1)*.5
    held=full[12:].reshape(-1,full.shape[-1])
    coefficients=np.linalg.solve(np.eye(tr.shape[1])+tr.T@tr,tr.T)
    projected=normalized(held@coefficients)
    pack=lambda u:u.reshape(len(full)-12,2,2,2,30,-1)
    output={family:pack(projected)}
    if family=='H':
        output['C']=pack(normalized(held))
        which=np.arange(1440).reshape(48,30)
        if side:
            gen=rng(1)
            for perm in which:
                gen.shuffle(perm)
        output['R']=pack(projected[:,which.ravel()])
    return output


def refit(data):
    ids=list(map(check_signals,C))
    edited=np.random.Generator(np.random.PCG64([261231137,24,91])).permutation(288)
    edited=edited.reshape(36,2,2,2).transpose(0,1,3,2)
    archived=np.load(ROOT/'s136-matrices.npy',allow_pickle=False)
    worst=0.
    for family in 'HDUT':
        left,right=[features(k,family,ids[k],edited) for k in C]
        for m in left:
            a,b=left[m],right[m]
            im=ORDER.index(m)
            for c,r,j in product(C,repeat=3):
                inv1=np.argsort(rng(2,0,c,r,1-j).permutation(360))
                inv2=np.argsort(rng(2,1,c,r,j).permutation(360))
                ref=archived[im,c,r,1-j][np.ix_(inv1,inv2)].diagonal().reshape(12,30)
                for i in range(36):
                    obs=data[im,i,c,r,j]
                    assert np.array_equal(ref[i//3],obs[:,0,0])
                    for u,v in product(C,repeat=2):
                        x=a[i//3,c,abs(v-r),1-j]
                        y=b[(12+i if u else i//3),c,r,j]
                        val=-np.abs(x-y).ravel() if m=='T' else np.einsum('ij,ij->i',x,y)
                        err=np.abs(val-obs[:,u,v]/100000)
                        assert np.isfinite(err).all() and err.max()<=5.1e-6
                        worst=max(worst,float(err.max()))
        del left,right,a,b
    return worst


def limit(n):
    return Q(1) if n<=18 else Q(18**36,n**n*(36-n)**(36-n))


def aggregate(rows,ms=(0,1)):
    h=w=d=l=before=after=fromhome=tohome=reversals=0
    for site in rows:
        change=local=0
        for r,j in product(C,ms):
            a,b,left,right=site[r,j]
            w+=1
            before+=int(a>0)
            after+=int(b>0)
            fromhome+=int(a<0)
            tohome+=int(b<0)
            reversals+=int(a<0<b)
            change+=b-a
            local+=2*(b-a)-left-right
        h+=int(change>0 and local>0)
        d+=change
        l+=local
    return dict(sites=len(rows),views=w,hits=h,delta=d/(200000*w),
                neighbors=(2*d-l)/(400000*w),local=l/(400000*w),home_before=fromhome,
                home_after=tohome,donor_before=before,donor_after=after,reversals=reversals)


def verify(data):
    positions=records('s137-positions.csv')
    summary=records('s137-summary.csv')
    views=records('s137-views.csv')
    assert (len(positions),len(summary),len(views))==(432,12,48)
    verdict={}
    for c,p in enumerate('BI'):
        tests={}
        for a,m in enumerate(ORDER):
            rows=[]
            for i,x in enumerate(data[a,:,c]):
                draw,s=12+i//3,i%3
                gen=np.random.Generator(np.random.PCG64([261231137,draw,s]))
                t=int(gen.integers(3+8*s,11+8*s))
                line={}
                for r,j in product(C,repeat=2):
                    def pair(k):
                        old,new=x[r,j,k].tolist()
                        return old[1]-old[0],new[1]-new[0]
                    def shift(k):
                        u,v=pair(k)
                        return v-u
                    line[r,j]=(*pair(t),shift(t-1),shift(t+1))
                rows.append(line)
                expect(positions[72*a+36*c+i],draw=draw,stratum=s,site=t,method=m,
                       panel=p,part='site',**aggregate([line]))
            total=aggregate(rows)
            tests[m]=total
            expect(summary[a*2+c],method=m,panel=p,part='all',**total,upper=float(limit(total['hits'])))
            sub=[aggregate(rows[:18]),aggregate(rows[18:]),aggregate(rows,[0]),aggregate(rows,[1])]
            for j,label in enumerate(['first','last','0ms','30ms']):
                expect(views[a*8+4*c+j],method=m,panel=p,part=label,**sub[j])
            if m=='H':
                stable=all(min(rec['delta'],rec['local'])>0 for rec in sub)
        u=tests['U']
        n=tests['H']['hits']
        flags=dict(usable=u['hits']>=19 and min(u['local'],u['delta'])>0,stable=stable,
                   bound=40*limit(n)<=1,controls=all(n>tests[z]['hits'] for z in ('T','R')))
        verdict[p]=dict(**flags,success=all(flags.values()))
    verdict['joint']=all(v['success'] for v in verdict.values())
    assert verdict==read('s137-gates.json')


def main():
    tic=time.process_time()
    ledger=read('s137-ledger.json')
    assert ledger['match']==sha('s137-match.json')
    assert all(sha(k)==v for k,v in ledger['outputs'].items())
    lock=read('s137-match.json')
    assert sha('s137-similarity.npy')==lock['similarity']
    data=np.load(ROOT/'s137-similarity.npy',allow_pickle=False)
    assert data.shape==(6,36,2,2,2,30,2,2)
    err=refit(data)
    verify(data)
    print('PASS S137 primal refit, all',data.size,'scores, sites and gates, max distance',err,
          'CPU',round(time.process_time()-tic,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
