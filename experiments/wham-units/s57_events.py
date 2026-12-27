"""S57. Seal clocks and schedules separately from the frozen timing decision."""
from pathlib import Path
import sys,json,hashlib,time
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s56_source import sha,code,CASES,VIEWS,DEN
import s56_source
STEP=1536*16000
N=384
EVENTS=ROOT/'s57-events.jsonl'
PIN=ROOT/'s57-seal.json'
OLD_LEDGER='76aac5707584ea81bfd7df24eb7462b7b147a842242fe7939b66fc1501652834'
OLD_LOCK='65ad5441ef5fae3e9de5205f5c220213046aaf6587fc982d87a52e632b27e68f'
OLD_SEAL='c5ce00515362c90433370c28b3af2e35c672eae0572cb79e519d593f1d5505ec'


def rng(d,k):
    assert 0<=d<=N
    return np.random.default_rng(np.random.SeedSequence([26122757,d,k]))


# Exact copy of S56 schedule body. Only the stream namespace differs.
def schedule(d):
    t=rng(d,0)
    total=int(t.integers(436,480))*16
    left,right=map(int,t.integers(0,2,2))
    extra=t.integers(140,321,2)*16
    start=int(t.integers(34400,38401))
    def scale(u):
        return u*(.14/np.sqrt(np.mean(u*u)))
    def rounded(u):
        assert np.max(abs(u))<.30
        return np.rint(total*(.5+u)).astype(np.int64)
    a=rng(d,1)
    signs=a.permutation(np.repeat([-1,1],7))
    two=scale(.14*signs+a.uniform(-.01,.01,14))
    b=rng(d,2)
    uniform=scale(b.permutation((np.arange(14)+b.random(14))/7-1))
    g=rng(d,3)
    h=int(g.integers(2,6))
    phase=float(g.random())
    off=h+float(g.choice([-1,1]))*float(g.uniform(.10,.49))
    def smooth(freq):
        x=np.sin(2*np.pi*(freq*np.arange(14)/14+phase))
        return scale(np.tanh(4*x))
    osc=rounded(smooth(off))
    bits=2*(osc>=total//2).astype(np.int64)-1
    discrete=scale(.14*bits+rng(d,8).uniform(-.01,.01,14))
    shuffled=osc.copy()
    fallback=[]
    rnd=rng(d,9)
    for sign in (-1,1):
        ix=np.flatnonzero(bits==sign)
        shuffled[ix]=rnd.permutation(osc[ix])
    if np.array_equal(osc,shuffled):
        for sign in (-1,1):
            ix=np.flatnonzero(bits==sign)
            if len(ix) and np.ptp(osc[ix]):
                shuffled[ix]=np.roll(osc[ix],1)
                fallback.append('Permuted')
                break
    # This shared observation admits both source descriptions.
    tie=rng(d,10)
    f=float(tie.choice([3.37,3.63]))
    phi=3*np.pi/4-2*np.pi*(f-3.5)*6.5/14+tie.uniform(-.02,.02)
    y=np.tanh(4*np.sin(2*np.pi*f*np.arange(14)/14+phi))
    s=np.sign(y)
    jitter=.148*y-.14*s
    alt=scale(.14*s+jitter)
    assert (s>0).sum()==7 and np.max(abs(jitter))<.01
    assert abs(alt-scale(y)).max()<1e-14 and np.array_equal(rounded(alt),rounded(scale(y)))
    positions=np.stack([rounded(two),rounded(discrete),rounded(uniform),
                        osc,shuffled,rounded(smooth(h)),rounded(scale(y))])
    gaps=np.stack([positions,total-positions],-1).reshape(7,28)
    seq=rng(d,4).permutation(gaps[0])
    if np.array_equal(seq,gaps[0]):
        seq=np.roll(seq,1)
        fallback.append('Shuffle')
    gaps=np.vstack((gaps,seq))
    assert np.array_equal(np.sort(seq),np.sort(gaps[0])) and not np.array_equal(seq,gaps[0])
    assert np.array_equal(np.sort(osc),np.sort(shuffled)) and not np.array_equal(osc,shuffled)
    assert np.all((positions[[1,3,4]]>=total//2)==(bits>0))
    assert np.array_equal(positions[0]>=total//2,signs>0)
    if left:
        gaps=np.column_stack((np.full(8,extra[0]),gaps))
    if right:
        gaps=np.column_stack((gaps,np.full(8,extra[1])))
    ticks=start+np.column_stack([np.zeros(8,np.int64),np.cumsum(gaps,axis=1)])
    assert np.all(ticks[:7,left:left+29:2]==ticks[0,left:left+29:2])
    assert len(set(ticks[:,-1]))==1 and ticks.min()>32000+192 and ticks.max()<160000-192
    assert np.min(np.diff(ticks,axis=1))>1120
    return ticks,left,((positions[:2]>=total//2).astype(int)).tolist(),fallback


def clocks():
    grids={}
    for i,origin in enumerate((16000,9000)):
        anchor=origin*DEN+768*16000
        first=(32000*DEN-anchor+STEP-1)//STEP
        last=(160000*DEN-1-anchor)//STEP
        assert last-first+1==460-i
        t=anchor+np.arange(last-458,last+1,dtype=np.int64)*STEP
        assert t[-1]<=anchor+STEP*574
        grids['G'+str(i)]=t
        grids['F'+str(i)]=np.arange(t[0],t[-1]+1,STEP//2,dtype=np.int64)
    assert np.all(grids['G0']-grids['G1']==3000000)
    return grids


def nearest(values,t):
    if not len(values):
        return []
    step=int(t[1]-t[0])
    assert np.all(np.diff(t)==step) and t[0]<=values[0]<=values[-1]<=t[-1]
    ix=(values-t[0]+(step-1)//2)//step
    chosen=t[ix]
    assert (np.diff(chosen)>0).all() and np.max(abs(chosen-values))*2<=step
    return chosen.tolist()


def panel(d,prior,grids):
    ticks,left,labels,fallback=(s56_source.schedule if prior else schedule)(d)
    group=[]
    for i,name in enumerate(CASES):
        sm=ticks[i].tolist() if i<8 else []
        x=np.asarray(sm,dtype=np.int64)*DEN
        times=dict(Exact=x.tolist())
        for k in (('G0','G1') if prior else ('G0','G1','F0','F1')):
            times[k]=nearest(x,grids[k])
        group.append(dict(panel='prior' if prior else 'fresh',draw=d,case=name,samples=sm,
                          offset=left if i<7 else -1,labels=labels[i] if i<2 else [],times=times))
    return group,fallback


def inputs():
    def get(n):
        return json.loads((ROOT/n).read_text())
    assert sha(ROOT/'s56-ledger.json')==OLD_LEDGER
    assert sha(ROOT/'s56-locked.json')==OLD_LOCK
    assert sha(ROOT/'s56-seal.json')==OLD_SEAL
    reg,lock,seal=map(get,['s56-ledger.json','s56-locked.json','s56-seal.json'])
    assert reg['lock']==OLD_LOCK and lock['seal']==OLD_SEAL
    for n in ('s56-draws.csv','s56-exact.csv','s56-scores.csv'):
        assert reg['files'][n]==sha(ROOT/n)
    for n in ('s56_source.py','s56_predict.py','s56_score.py','s56_detector.py','s56_order.py'):
        assert seal['scripts'][n]==code(ROOT/n)
    assert seal['truth']==sha(ROOT/'s56-truth.json') and seal['bank']==sha(ROOT/'s56-bank.npz')
    assert lock['predictions']==sha(ROOT/'s56-predictions.json')
    truth=get('s56-truth.json')
    by={(q['draw'],q['case'],q['view']):q for q in truth}
    p=get('s56-predictions.json')
    pred={(q['row'],q['arm']):q for q in p}
    assert len(by)==len(truth)==864 and len(pred)==len(p)==1728
    with np.load(ROOT/'s56-bank.npz',allow_pickle=False) as f:
        return by,pred,f['ticks']


def prior_times(group,original,grids):
    by,pred,ticks=original
    for q in group:
        for i,v in enumerate(VIEWS):
            w=by[q['draw'],q['case'],v]
            assert all(q[k]==w[k] for k in ('samples','offset','labels'))
            row=w['row']
            grid=grids['G'+str(i//2)]
            assert np.array_equal(grid,ticks[row])
            for arm in ('H','A'):
                p=pred[row,arm]
                found=grid[p['peaks']]
                if q['samples']:
                    assert len(found)==len(q['samples'])
                    assert np.all(abs(found-np.array(q['times']['Exact']))<=560*DEN)
                q['times'][arm+str(i)]=found.tolist()


def generate(write):
    by=inputs()
    g=clocks()
    seen=set()
    fall=[]
    total=0
    with EVENTS.open('x' if write else 'r',encoding='ascii',newline='') as out:
        for prior in (True,False):
            for d in range(24 if prior else N):
                group,extra=panel(d,prior,g)
                if prior:
                    prior_times(group,by,g)
                signature=hashlib.sha256(np.array([q['samples'] for q in group[:-1]],dtype='<i8').tobytes()).hexdigest()
                assert signature not in seen
                seen.add(signature)
                if extra:
                    fall.append([group[0]['panel'],d,extra])
                for q in group:
                    line=json.dumps(q,separators=(',',':'))+'\n'
                    if write:
                        out.write(line)
                    else:
                        assert line==out.readline()
                    total+=1
        if not write:
            assert not out.readline()
    assert total==3672 and len(seen)==408
    return dict(events=sha(EVENTS),old_ledger=OLD_LEDGER,scenes=len(seen),fallback=fall,
                scripts={n:code(ROOT/n) for n in ('s57_events.py','s57_score.py','s57_clock.py','s57_count.py')})


def main():
    assert Path(__file__).read_text('utf8').split('def schedule(d):',1)[1].split('def clocks',1)[0].strip()==(
        (ROOT/'s56_source.py').read_text('utf8').split('def schedule(d):',1)[1].split('def render',1)[0].strip())
    if sys.argv[1:]==['--toy']:
        g=clocks()
        group,_=panel(N,False,g)
        assert len(group)==9 and len(group[0]['times'])==5
        x=g['G0']
        assert nearest(np.array([x[0]+STEP//2,x[1]+STEP//2+1]),x)==[x[0],x[2]]
        print('PASS S56 schedule identity and S57 engineering clock tie')
        return
    check=sys.argv[1:]==['--check']
    assert check or (len(sys.argv)==1 and not PIN.exists() and not EVENTS.exists())
    t=time.process_time()
    result=generate(not check)
    if check:
        assert result==json.loads(PIN.read_text())
    else:
        with PIN.open('x') as f:
            json.dump(result,f,indent=2)
    print('PASS event seal',sha(PIN),'CPU',round(time.process_time()-t,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
