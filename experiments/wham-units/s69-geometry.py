"""Post-lock S69 description of continuous similarities and binary proposals."""
from pathlib import Path
import sys,json,csv,time
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s69_predict import load,matrices,combine,project,LOCK,SEAL,PRED,sha
from s69_source import BASE


def off(g):
    # Remove diagonal and additive row/column effects on off-diagonal entries.
    h=g.copy()
    np.fill_diagonal(h,0.)
    n=len(h)
    r=h.sum(axis=1)/(n-2)
    h=h-r[:,None]-r[None,:]+r.sum()/(n-1)
    np.fill_diagonal(h,0.)
    assert np.max(abs(h.sum(axis=0)))<1.e-8
    return h/np.linalg.norm(h)


def fraction(t,y):
    z=np.exp(2j*np.pi*(t*44100%(768*16000))/(768*16000))
    a=np.stack((z.real,z.imag,(z*z).real,(z*z).imag),axis=1)
    q,r=np.linalg.qr(a-a.mean(axis=0))
    assert np.linalg.matrix_rank(r)==4
    explained=float(np.linalg.norm(q.T@y)**2)
    b=np.linalg.lstsq(a-a.mean(axis=0),y,rcond=None)[0]
    assert abs(explained-(1-np.linalg.norm(y-(a-a.mean(axis=0))@b)**2))<1e-9
    return explained


def compare(group):
    grams,spaces,labels,local=zip(*group)
    def relative(i):
        g,h=grams[0],grams[i]
        sim=float(np.sum(g*h))
        assert abs(sim-(1.-.5*np.sum((g-h)**2)))<1e-9
        cross=float(np.sum(off(g)*off(h)))
        p,q=spaces[0],spaces[i]
        y,z=labels[0],labels[i]
        overlap=float((p*q).sum()/np.sqrt(np.trace(p)*np.trace(q)))
        # Descriptive signed score difference. Search need not be globally optimal.
        regret=float(.5*(y@(p-q)@y + z@(q-p)@z))
        assert abs(regret-.5*(y@p@y-z@p@z+z@q@z-y@q@y))<1e-9
        change=float(min(np.sum(y*z<0),np.sum(y*z>0))/30)
        return np.array([sim,cross,overlap,regret,change])
    return np.r_[relative(1),.5*(relative(2)+relative(3)),np.mean(local)]


def analysis():
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    ledger=json.loads((ROOT/'s69-ledger.json').read_text())
    assert ledger['lock']==sha(LOCK) and all(sha(ROOT/n)==h for n,h in ledger['files'].items())
    truth=ROOT/'s69-truth.json'
    assert sha(truth)==json.loads(SEAL.read_text())['truth']
    truth=json.loads(truth.read_text())
    data=load()
    ps=json.loads(PRED.read_text())['rows']
    names=['G','off','P','gap','change']
    columns=[k+'_'+i for i in ('near','shift') for k in names]+['local_fit']
    with (ROOT/'s69-tests.csv').open(newline='') as f:
        rows={(int(z['draw']),z['arm'],z['case'],int(z['receiver'])):z for z in csv.DictReader(f) if z['mode']=='Space'}
    groups={}
    for p in ps:
        a=p['arm']
        if p['mode']!='Space' or a not in 'HDU':
            continue
        info=truth[p['base']]
        if info['case']=='Noise':
            continue
        key=info['draw'],a,info['case'],info['receiver']
        assert int(rows[key]['usable'])
        t=np.asarray(info['samples'])
        assert len(t)==30
        ok,g=combine([matrices(data,i)[a] for i in p['rows']])
        space,r=project(g,'Space')
        assert ok and r==p['rank'] and r>0
        y=np.asarray(p['labels'],float)
        y-=y.mean()
        y/=np.linalg.norm(y)
        assert abs(y@space@y-p['score'])<1.e-9
        groups[key,info['shift']]=(g,space,y,fraction(t,y))
    result={}
    for a in 'HDU':
        result[a]={}
        for c in ('Ref','X','Rank','Flat'):
            draws=[]
            for d in range(24):
                both=[]
                for v in range(2):
                    key=(d,a,c,v)
                    numbers=compare([groups[key,b] for b in BASE])
                    assert abs(float(rows[key]['n'])-numbers[4])<1.e-10
                    assert abs(float(rows[key]['f'])-numbers[9])<1.e-10
                    both.append(numbers)
                draws.append(np.mean(both,axis=0))
            values=np.stack(draws)
            med=dict(zip(columns,np.median(values,axis=0).tolist()))
            result[a][c]=dict(median=med,more_similar_near=int(sum(values[:,0]>values[:,5])),
                              off_more_similar_near=int(sum(values[:,1]>values[:,6])))
    return dict(ledger=sha(ROOT/'s69-ledger.json'),totals=result)


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Require assertions and optional --check')
    begin=time.process_time()
    with threadpool_limits(limits=1):
        obj=analysis()
    path=ROOT/'s69-geometry.json'
    if sys.argv[1:]:
        old=json.loads(path.read_text())
        assert old['ledger']==obj['ledger']
        for a,v in obj['totals'].items():
            for c,z in v.items():
                saved=old['totals'][a][c]
                for k,x in z['median'].items():
                    assert abs(x-saved['median'][k])<1.e-8
                for k in ('more_similar_near','off_more_similar_near'):
                    assert z[k]==saved[k]
    else:
        with path.open('x') as f:
            json.dump(obj,f,indent=2,allow_nan=False)
    print('PASS S69 descriptive similarities, CPU',round(time.process_time()-begin,3))
