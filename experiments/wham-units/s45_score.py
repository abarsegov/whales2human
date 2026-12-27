"""S45. Matched and substituted frame effects. Chunk and frame indices stay fixed."""
import csv,json,sys,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s45_fit import NAMES,LOCK,TRAIN,MODEL,predict,sha,code,z
AXES='CZSUHA'
SEAL=ROOT/'s45-seal.json'
DATA=ROOT/'s45-tracks.npz'
LEDGER=ROOT/'s45-ledger.json'


def load():
    s=json.loads(SEAL.read_text())
    f=json.loads(LOCK.read_text())
    assert s['fit']==sha(LOCK) and f['model']==sha(MODEL) and f['training']==sha(TRAIN)
    assert sha(DATA)==s['tracks'] and s['projection_error']<1e-8 and s['energy_error']<1e-12
    assert s['sources']['s45_fit.py']==f['source']
    for name,h in s['sources'].items():
        assert code(ROOT/name)==h,name
    rows=s['ids']
    assert len(rows)==len(set(e['input'] for e in rows))==432
    assert len(set((e['draw'],e['j'],e['v']) for e in rows))==432
    with np.load(DATA,allow_pickle=False) as f:
        return f['tracks'],f['ticks']


def pairs(data):
    y=z(data)
    for d in range(24):
        for a,key in enumerate(AXES):
            effect=[]
            for m in range(9):
                anchors=range(8) if m<8 else (8,)
                values=[]
                for j in anchors:
                    left=y[d,j,0,a]
                    right=y[d,j^m if m<8 else 8,1,a]
                    sync=np.mean(left*right)
                    shift=np.mean(left*np.roll(right,229))
                    values.append(sync-shift)
                    yield 'pairs',dict(draw=d,axis=key,mask=m,j=j,sync=sync,shift=shift,excess=sync-shift)
                effect.append(np.mean(values))
            r=effect
            yield 'effects',dict(draw=d,axis=key,**{'r'+str(i):r[i] for i in range(8)},
                                 noise=r[8],dt=r[0]-r[4],dc=r[0]-r[2],dp=r[0]-r[1],
                                 dcp=r[0]-r[3],only=r[3],gap=r[3]-r[7])


def regression(t):
    model=json.loads(MODEL.read_text())
    for name in NAMES:
        guess=z(predict(t[:,:8,0,5],name,model))
        target=z(t[:,:8,1,0,12:-12])
        assert guess.shape==target.shape==(24,8,435)
        scores=np.mean(guess*target,axis=2)
        shifted=np.mean(guess*target[:,::-1],axis=2)
        for d in range(24):
            for j in range(8):
                yield dict(draw=d,model=name,j=j,matched=scores[d,j],replaced=shifted[d,j])


def decide(effects,pred):
    eff={a:{k:np.array([r[k] for r in effects if r['axis']==a]) for k in list(effects[0])[2:]} for a in AXES}
    def m(x):
        assert len(x)==24 and np.isfinite(x).all()
        return float(np.median(x))
    def n(ok):
        return int(np.count_nonzero(ok))
    def clean(e):
        return m(e['r0'])>=.70 and abs(m(e['noise']))<=.10 and abs(m(e['r7']))<=.10
    a,u,c,s=[eff[k] for k in 'AUCS']
    med={key:{k:m(x) for k,x in arm.items()} for key,arm in eff.items()}
    control_A=clean(a) and m(a['r3'])>=.60 and m(a['dt'])>=.50
    control_U=clean(u) and m(u['dc'])>=.50 and m(u['r1'])>=.60
    wins=n((c['r0']>0)&(c['r0']>s['r0']))
    repeat=clean(c) and wins>=20
    simultaneous=n((c['gap']>=.50)&(c['dt']>=.50))
    loss=m(abs(c['dcp']))
    timing=m(c['r3'])>=.60 and loss<=.15 and simultaneous>=20
    change={k:n(c[k]>=.10) for k in ['dc','dp']}
    depends={k:m(c[k])>=.20 and change[k]>=20 for k in change}
    valid=control_A and control_U and repeat
    regression={}
    draw_table=[]
    for name in NAMES:
        v=np.array([[r['matched'],r['replaced']] for r in pred if r['model']==name]).reshape(24,8,2)
        x,y=v.mean(1).T
        wins_reg=n(x-y>=.40)
        regression[name]=dict(matched=m(x),replaced=m(y),gap=m(x-y),wins=wins_reg,
                              passed=m(x)>=.50 and abs(m(y))<=.10 and wins_reg>=20)
        for i in range(24):
            draw_table.append(dict(draw=i,model=name,matched=x[i],replaced=y[i],gap=x[i]-y[i]))
    out=dict(medians=med,control_A=control_A,control_U=control_U,repeat=repeat,wins=wins,
             valid=valid,timing=valid and timing,simultaneous=simultaneous,absolute_change=loss,counts=change,
             contrast=valid and depends['dc'],phase=valid and depends['dp'],regression=regression)
    return out,draw_table


def save(name,rows):
    p=ROOT/('s45-'+name+'.csv')
    with p.open('x',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    return p


def main():
    start=time.process_time()
    if not __debug__:
        raise ValueError('Assertions required')
    t,_=load()
    data={'pairs':[],'effects':[]}
    for key,row in pairs(t):
        data[key].append(row)
    data['regression']=list(regression(t))
    result,data['predictions']=decide(data['effects'],data['regression'])
    assert list(map(len,data.values()))==[9360,144,576,72]
    files=[save(k,v) for k,v in data.items()]
    path=ROOT/'s45-decisions.json'
    with path.open('x') as f:
        json.dump(result,f,indent=2,allow_nan=False)
    stamp=dict(seal=sha(SEAL),files={p.name:sha(p) for p in files+[path]},cpu=time.process_time()-start)
    with LEDGER.open('x') as f:
        json.dump(stamp,f,indent=2)
    print('Locked summaries',sha(LEDGER))


if __name__=='__main__':
    with threadpool_limits(limits=1):
        main()
