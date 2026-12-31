"""S126 independent audit from native scene order and per-event votes."""
from pathlib import Path
from fractions import Fraction
from itertools import product
import sys,time,hashlib
import numpy as np
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
import s112_verify as old
from s125_verify import retrieve,load
from s99_source import scene

PRIOR='5fef19e0425f348b45bdad253abbd815a805f8e842e5ba5998c537573f734450'
METHODS='HABRTU'


def check():
    log=old.read('s126-ledger.json')
    assert log['lock']==old.sha('s126-lock.json')
    lock=old.read('s126-lock.json')
    assert lock['prior']==PRIOR==old.sha('s125-ledger.json')
    assert [len(x) for x in [log['outputs'],lock['sources'],lock['code'],lock['files']]]==[5,7,5,3]
    for k,v in {**log['outputs'],**lock['files'],**lock['sources'],**lock['code']}.items():
        assert old.sha(k)==v,k
    prior,y,training=retrieve()
    for fold,p in enumerate(training['splits']):
        sl=slice(12*fold,12+12*fold)
        h=prior['vote'][sl,3]
        assert p['h']==(1 if np.sum(h*y[sl,3])>=0 else -1)
        assert p['u']==(1 if np.sum(prior['four'][sl,3]*y[sl,3]*(h!=0))>=0 else -1)
    source=old.read('s99-truth.json')
    pins=old.read('s99-preflight.json')
    idx=np.ravel(source['index'])
    assert len(set(idx))==480 and len(pins['layouts'])==240
    assert [(i,x['different'],x['worst']) for i,x in enumerate(pins['layouts']) if x['different'] or x['worst']]==[(63,1,2.**-51)]
    from reference.wham_clock import codec_input
    converted=set()
    # Independently align converted buffers, keeping edge packets fixed.
    def reorder(vec,shift):
        blocks=vec.reshape(1000,441)
        return np.vstack([blocks[29+shift:681+shift],blocks[1:18],blocks[981:998],
                          blocks[:1],blocks[18:29+shift],blocks[681+shift:981],blocks[998:]])
    seen=set()
    for d,r in product(range(24),range(2)):
        data,meta,_=scene(d,r)
        assert meta==source['settings'][d][r]
        for c,pair in enumerate(data):
            place=20*d+4*c+r
            for k,wave in enumerate(pair):
                ref=pins['pairs'][idx[place+2*k]][0]
                assert hashlib.sha256(memoryview(wave)).hexdigest()==ref
                seen.add(ref)
            inputs=[codec_input(w) for w in pair]
            for k,vec in enumerate(inputs):
                key=hashlib.sha256(memoryview(vec)).hexdigest()
                assert key==pins['pairs'][idx[place+2*k]][1]
                converted.add(key)
            left,right=reorder(inputs[0],0),reorder(inputs[1],3)
            cells=left!=right
            assert np.all(np.nextafter(left[cells],right[cells])==right[cells])
            delta=abs(left-right)
            assert delta.max()<=1e-7 and pins['layouts'][10*d+2*c+r]==dict(
                different=int(cells.sum()),worst=float(delta.max()))
            a,b=pair
            rebuilt=a.copy()
            rebuilt[4800:5280]=0
            rebuilt[5280:109280]=a[4800:108800]
            assert np.array_equal(rebuilt,b) and np.all(a[108800:109280]==0)
    assert len(seen)==len(converted)==480
    assert lock['alignment']==dict(native=480,central=240,noise_pairs=48,aligned_samples=104000,
                                   shift_samples=480,rate=16000,archived_layouts=240,converted=480,changed=1,maximum=2.**-51)
    return y,training,idx


def recreate(y,training,ids):
    x=load('s122-ranks.npy')
    old_rank=load('s121-ranks.npy')
    f=load('s126-strength.npy')
    q=load('s126-choices.npy')
    status=load('s126-status.npy')
    assert f.shape==(2,2,*y.shape) and q.shape==(2,6,*y.shape) and status.shape==(2,*y.shape)
    def agree(v):
        return v[0] if len(set(v))==1 else 0
    def pick(a,b,u,v):
        return a if u>v else b if u<v else 0
    previous=load('s125-call.npy')
    for d,c,r in product(range(24),range(4),range(2)):
        orient,ac=[training['splits'][int(d<12)][name] for name in ('h','u')]
        rows=ids[[20*d+4*c+r,20*d+4*c+2+r]]
        b=x[1:4][:,rows].astype(np.int64)
        phases=old_rank[4,0,rows]
        bands=old_rank[3,0,rows]
        for m in [0,1]:
            size=1 if m==0 else 3
            signs=[]
            strength=[]
            for j in range(2):
                ranks=b[:size,j]
                values=np.sign(ranks).T
                signs.append([orient*agree(v) for v in values])
                strength.append([min(abs(int(v))*(11521 if i==0 else 23041)
                                     for i,v in enumerate(arr)) for arr in ranks.T])
            for t in range(30):
                at=(d,c,r,t)
                a,l=signs[0][t],signs[1][t]
                first,last=strength[0][t],strength[1][t]
                assert list(f[(m,slice(None),*at)])==[first,last]
                mask=0 if 0 in (a,l) else (1 if a==l else -1)
                assert status[(m,*at)]==mask
                if m:
                    assert previous[at]==(a if mask==1 else 0)
                k=(t+15)%30
                seq=[pick(a,l,first,last),a,l,pick(a,l,strength[0][k],strength[1][k]),
                     pick(a,l,*abs(phases[:,t])),ac*agree(np.sign(bands[:,t]))]
                assert list(q[(m,slice(None),*at)])==seq
    return status,q


def exact(wins):
    return sum(sum(z)>=wins for z in product((0,1),repeat=12))/4096


def verify_tables(y,status,choice):
    events,counts,draws,tests=[iter(old.get('s126-'+tag+'.csv')) for tag in ['events','choices','draws','tests']]
    gates={}
    for m,name in enumerate('FV'):
        passed={a:[] for a in 'HRTU'}
        for split,rows in [('both',range(24)),('0',range(12,24)),('1',range(12))]:
            for group,ids in [('I',[3]),('GS',[0,2]),('G',[0]),('S',[2]),('C',[1])]:
                if split!='both' and group not in ('I','GS'):
                    continue
                key=dict(readout=name,split=split,panel=group)
                pos={a:[0,0,0] for a in METHODS}
                values={a:[] for a in METHODS}
                n0=n1=na=nb=p0=p1=0
                for d in rows:
                    grades={a:0 for a in METHODS}
                    diff=0
                    for rest in product(ids,range(2),range(30)):
                        at=(d,*rest)
                        outcome=int(status[(m,*at)])
                        v=choice[(m,slice(None),*at)]
                        if outcome==1:
                            n0+=int(v[1]==y[at])
                            n1+=int(v[1]!=y[at])
                        elif outcome==0:
                            na+=1
                        else:
                            diff+=1
                            nb+=1
                            p0+=int(v[0]==v[1])
                            p1+=int(v[0]==v[2])
                            for a,z in zip(METHODS,v):
                                pts=1 if z==0 else (2 if z==y[at] else 0)
                                pos[a][pts]+=1
                                grades[a]+=pts
                    if split!='both':
                        old.verify(next(draws),**key,draw=d,conflicts=diff,**grades)
                        for a,g in grades.items():
                            values[a].append(g)
                n=len(rows)*len(ids)*60
                assert n0+n1+na+nb==n
                agree=n0+n1
                new=agree+p0+p1
                old.verify(next(events),**key,events=n,agreed=agree,agreed_errors=n1,conflicts=nb,
                           unavailable=na,pick_a=p0,pick_b=p1,pick_none=nb-p0-p1,coverage=agree/n,
                           accuracy=n0/agree if agree else None,net=(n0-n1)/n,new_coverage=new/n,
                           new_accuracy=(n0+pos['H'][2])/new if new else None,
                           new_net=(n0-n1+pos['H'][2]-pos['H'][0])/n)
                for a,(bad,tie,good) in pos.items():
                    assert bad+tie+good==nb
                    old.verify(next(counts),**key,choice=a,correct=good,wrong=bad,tied=tie,
                               score=(good+.5*tie)/nb if nb else None)
                if split=='both':
                    continue
                for a,b in product('HRTU','AB'):
                    dv=np.subtract(values[a],values[b])
                    wins=int(np.count_nonzero(dv>0))
                    losses=int(np.count_nonzero(dv<0))
                    gain=Fraction(int(dv.sum()),2*nb) if nb else None
                    p=exact(wins)
                    ok=nb>=60 and Fraction(sum(values[a]),2*nb)>=Fraction(3,5) and gain>=Fraction(1,20) and p<=.025
                    passed[a].append(ok)
                    old.verify(next(tests),**key,choice=a,reference=b,wins=wins,losses=losses,
                               ties=12-wins-losses,gain=float(gain) if nb else None,p=p,passed=int(ok))
        assert all(len(v)==8 for v in passed.values())
        joint={a:all(v) for a,v in passed.items()}
        controls=joint['U'] and not (joint['T'] or joint['R'])
        gates[name]=dict(choices=joint,controls=controls,primary=controls and joint['H'])
    assert all(next(t,None) is None for t in [events,counts,draws,tests])
    assert old.read('s126-gates.json')==dict(readouts=gates,replace_consensus=False,
                                              temporal_claim=False,unit_claim=False)


def main():
    tic=time.process_time()
    y,training,ids=check()
    status,q=recreate(y,training,ids)
    verify_tables(y,status,q)
    assert old.MAXERR<=1e-8
    print('PASS S126 audit of 480 hashes, 240 pairs, every selection and draw test. Worst',
          old.MAXERR,'CPU',round(time.process_time()-tic,2))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(1):
        main()
