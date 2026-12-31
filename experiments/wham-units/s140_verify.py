"""Direct refit and independent decomposition from saved cells. No simulator test labels."""
from pathlib import Path
from itertools import product
import math,sys,time
import numpy as np
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from s139_verify import sha,read,rows,check,generator,kernel,solve
ORDER='HDUW'
FIELDS=['grid','peak','interaction','observed','fixed0','fixed30','midpoint']


def validate():
    ledger=read('s140-ledger.json')
    assert sha('s140-lock.json')==ledger['lock'] and len(ledger['outputs'])==6
    assert all(sha(k)==v for k,v in ledger['outputs'].items())
    lock=read('s140-lock.json')
    assert sha('s140-cell-lock.json')==lock['cells'] and lock['methods']==ORDER
    assert sha('s140-predictions.npy')==lock['predictions'] and sha('s140-scales.npz')==lock['scales']
    base=read('s140-cell-lock.json')
    assert sha('s140-cells.npz')==base['cells'] and len(base['chunks'])==24
    assert all(sha(k)==v for k,v in {**base['code'],**base['inputs']}.items())
    assert sha('s139-ledger.json')=='2e28c699c786b43f071f0aa85e6f657f3bc9f289c35de206a98d8160ac7e31a5'
    pred=np.load(P/'s140-predictions.npy',allow_pickle=False)
    assert pred.shape==(4,2,12,2,2,30,2,3) and np.isfinite(pred).all()
    return pred


def training(family,scales):
    method='U' if family=='W' else family
    seq=np.random.Generator(np.random.PCG64([261231131,24,91])).permutation(288)
    slots=seq.reshape(24,3,2,2)[:12,:2].transpose(2,0,1,3)
    parts=[]
    means=[]
    sizes=[]
    with np.load(P/'s131-events.npz',allow_pickle=False) as z:
        for kind in ([method,method+'S'] if method!='U' else ['U']):
            q=np.concatenate([z[str(v)+'_'+kind] for v in slots.flat])
            mu=q.sum(axis=0)/len(q)
            size=math.sqrt(np.einsum('ij,ij->',q-mu,q-mu)/len(q))
            means.append(mu)
            sizes.append(size)
            parts.append((q-mu)/size)
    assert np.max(abs(scales[family+'_mean']-np.array(means)))<=1.e-7
    assert np.max(abs(scales[family+'_scale']-np.array(sizes)))<=1.e-7
    label=np.array([[generator(d,r) for r in range(2)] for d in range(12)])
    y=np.tile(label.transpose(0,2,1,3).ravel(),2)
    x=np.hstack(parts)/math.sqrt(len(parts))
    assert len(x)==len(y)==2880
    bias,w=solve(x,y)
    offset=np.concatenate(means)
    units=np.repeat(sizes,len(offset)//len(sizes))*math.sqrt(len(parts))
    return offset,units,x,bias,w


def refit(v,info):
    _,_,x,bias,coeff=info
    flat=v.reshape(-1,v.shape[-1])
    y=np.empty(len(flat))
    for lo in range(0,len(flat),720):
        y[lo:lo+720]=bias+kernel(flat[lo:lo+720],x)@coeff
    return y.reshape(v.shape[:-1])


def vote(g,m):
    if g<=1.e-7 and m<=1.e-7:
        return 'zero'
    if g/2>=m:
        return 'grid'
    if m/2>=g:
        return 'peak'
    return 'mixed'


def contrasts(x):
    # Return RMS by draw from the alternative parameterization using diagonal and crossed changes.
    q=x.reshape(60,2,3,-1)
    p=q[:,1,1]-q[:,0,0]
    r=q[:,1,0]-q[:,0,1]
    a=q[:,1,0]-q[:,0,0]
    b=q[:,1,1]-q[:,0,1]
    terms=[(p+r)*.5,(p-r)*.5,b-a,p,a,b,q[:,1,2]-q[:,0,2]]
    return [math.sqrt(np.einsum('ij,ij->',t,t)/60) for t in terms]


def inspect(x,tag,draws,summary,repeat=False):
    values=[contrasts(v) for v in x]
    votes=[]
    for d,v in enumerate(values):
        votes.append(vote(v[0],v[1]))
        rr=next(draws)
        if repeat:
            assert rr['larger']==votes[-1]
        else:
            check(rr,**tag,draw=12+d,**dict(zip(FIELDS[:4],v[:4])),larger=votes[-1])
    overall=[math.sqrt(math.fsum(a*a for a in col)/12) for col in zip(*values)]
    m=vote(overall[0],overall[1])
    label=m if m in ('grid','peak') and votes.count(m)>9 else 'unresolved'
    line=next(summary)
    if repeat:
        assert line['result']==label
    else:
        check(line,**tag,**dict(zip(FIELDS,overall)),grid_draws=votes.count('grid'),
              peak_draws=votes.count('peak'),result=label)
    return label


def flags(values):
    a,b,e,c,d,f=values.ravel().tolist()
    old=abs(d-a)>=.5
    x=abs(c-a)>=.5
    y=abs(d-b)>=.5
    persist=old and x and y and (c-a)*(d-a)>0 and (d-b)*(d-a)>0
    return (old,x,y,x and y,abs(f-e)>=.5,persist,old and not x and not y,
            not old and (x or y),not old and x and y)


def timing(t):
    saved=rows('s140-timing.csv')
    assert len(saved)==8
    for k,(s,p,q) in enumerate(product(range(2),repeat=3)):
        seq=t[s,:,p,...,q,:].reshape(-1,2)
        v=[abs(int(b)-int(a))/1411200 for a,b in seq]
        check(saved[k],source='AF'[s],panel='BI'[p],detector=('wh','ac')[q],n=720,
              moved=sum(x!=0 for x in v),mean=math.fsum(v)/720,
              rms=math.sqrt(math.fsum(x*x for x in v)/720),maximum=max(v))


def audit(z,scale,locked):
    records={k:rows('s140-'+k+'.csv') for k in ('draws','summary','gaps','paired')}
    assert list(map(len,records.values()))==[384,32,16,8]
    earlier={(r['method'],r['panel']):int(r['placement']) for r in rows('s139-summary.csv')}
    old=np.load(P/'s139-predictions.npy',allow_pickle=False)
    timing(z['peaks'])
    verdict={}
    worst=0.
    names=['original','fixed0','fixed30','both','midpoint','persistent','lost','new_any','new_both']
    for a,m in enumerate(ORDER):
        info=training(m,scale)
        values=(z[m]-info[0])/info[1]
        output=refit(values,info)
        assert np.isfinite(output).all()
        err=float(np.max(abs(output-locked[a])))
        assert err<=1.e-7
        worst=max(worst,err)
        if m in 'UW':
            assert np.max(abs(output[...,0,:]-output[...,1,:]))<=1.e-7
            assert np.max(abs(values[...,0,:,:]-values[...,1,:,:]))<=1.e-7
        if m!='W':
            for side,i in product(range(2),repeat=2):
                assert np.max(abs(output[side,...,i,i]-old[a,...,2*side+i]))<=1.e-7
        blocks={'vector':[],'ms':[]}
        for b,p in enumerate('BI'):
            glist=[]
            for s,label in enumerate('AF'):
                tag=dict(method=m,panel=p,source=label)
                group=4*a+2*b+s
                for k,(domain,v) in enumerate([('vector',values[s,:,b]),('ms',locked[a,s,:,b])]):
                    row=group*2+k
                    pick=lambda:(iter(records['draws'][12*row:12*row+12]),iter([records['summary'][row]]))
                    blocks[domain].append(inspect(v,dict(**tag,domain=domain),*pick()))
                    if domain=='ms':
                        inspect(output[s,:,b],tag,*pick(),repeat=True)
                seen=[]
                for cell,other in zip(locked[a,s,:,b].reshape(720,2,3),output[s,:,b].reshape(720,2,3)):
                    assert flags(cell)==flags(other)
                    seen.append(flags(cell))
                glist.append(np.asarray(seen))
                check(records['gaps'][group],**tag,n=720,**dict(zip(names,np.sum(glist[-1],axis=0))))
            merged=np.logical_or(*glist).sum(axis=0)
            if m!='W':
                assert merged[0]==earlier[m,p]
            check(records['paired'][2*a+b],method=m,panel=p,n=720,
                  **{names[k]:merged[k] for k in (0,3,4,5)})
        for domain,labels in blocks.items():
            verdict[m+'_'+domain]=labels[0] if len(set(labels))==1 else 'unresolved'
        del values,output
    assert verdict==read('s140-gates.json')
    return worst


def main():
    start=time.process_time()
    locked=validate()
    with np.load(P/'s140-cells.npz',allow_pickle=False) as z,np.load(P/'s140-scales.npz',allow_pickle=False) as scale:
        err=audit(z,scale,locked)
    print('PASS S140 direct refit, 69120 predictions, every draw, gap and decision, max difference',
          err,'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
