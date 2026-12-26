"""One S9 evaluation, with choices written before period replay."""
import os
for _name in ('MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[_name]='1'
from pathlib import Path
import csv
import hashlib
import json
import sys
import time
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import numpy as np
from threadpoolctl import threadpool_limits
from s9_pick import embed, pick

ARMS=('H','D','P')
MODES=('shape','level')
VIEWS=('clean','earlier','receiver','added')
Q=np.array([2,12,22])
LIB=np.array([5,6,7,8,9,15,16,17,18,19])
CACHE=ROOT/'s4_cache'
CHOICES=ROOT/'s9-choices.npz'
LEDGER=ROOT/'s9-ledger.json'
TABLE=ROOT/'s9-table.csv'
COLLECT='70f009af703ea99e824871e1fe6d72a9608b15baafe47a36226fd448ba735f5d'
SOURCE='7bc1dfdc1fb1c928d248ba033fc1206f25885a0d147da597a30e5b6c5a01369e'


def check(ok,reason):
    if not ok:
        raise ValueError(reason)


def digest(x):
    return hashlib.sha256(x).hexdigest()


def verify():
    previous=json.loads((ROOT/'s4-local.json').read_text())['cache_sha256']
    check(len(previous)==192,'wrong prior ledger')
    check(np.min(np.abs(Q[:,None]-LIB[None,:]))*64000-7000>=160000,'context overlap')
    nuisance=[]
    for i in range(16):
        matched=set()
        for f in range(3):
            for v in VIEWS:
                p=CACHE/f'f{f}-i{i:02d}-{v}.npz'
                stamp=json.loads(p.with_suffix('.json').read_text())
                check(stamp['implementation']==COLLECT,'collector')
                check((stamp['i'],stamp['f'],stamp['view'])==(i,f,v),'identity')
                check(digest(p.read_bytes())==stamp['digest']==previous[f'{f}:{i}:{v}'],'digest')
                matched.add(stamp['matched'])
        check(len(matched)==1,'nuisance mismatch')
        nuisance.append(matched.pop())
    check(len(set(nuisance))==16,'duplicate')
    return nuisance,previous


def fetch(i,f,v):
    with np.load(CACHE/f'f{f}-i{i:02d}-{v}.npz',allow_pickle=False) as data:
        index=np.arange(25) if v=='clean' else Q
        check(np.array_equal(data['positions'],index),'wrong view offsets')
        x={'H':data['H'],'D':data['D']}
        power=np.exp(data['I'][:,:,:4].astype(np.float64))
    x['P']=(power[:,:,:2]-power[:,:,2:])/np.maximum(power.sum(-1,keepdims=True),1e-12)
    for arm,d in zip(ARMS,(1280,32,2)):
        check(x[arm].shape==(len(index),40,d) and np.isfinite(x[arm]).all(),arm)
    return x


def mask(weights):
    check(np.allclose(weights.sum(-1),1),'invalid top weights')
    bits=1<<np.arange(weights.shape[-1])
    return np.sum((weights>0)*bits,axis=-1,dtype=np.uint16)


def choose(start):
    phase=np.zeros((16,3,2,3,4,3,33),dtype=np.uint16)
    copies=np.zeros((16,3,2,3,3,3,33),dtype=np.uint16)
    same=np.zeros((16,3,2,2,3,3,33),dtype=np.uint16)
    moved=np.zeros_like(same)
    for i in range(16):
        # Exclude all unused clean positions. No truth, period, y or oracle.
        raw=[[fetch(i,f,v) for v in VIEWS] for f in range(3)]
        for a,arm in enumerate(ARMS):
            blocks=[]
            for f in range(3):
                clean=raw[f][0][arm]
                windows=np.concatenate([clean[Q],*[r[arm] for r in raw[f][1:]],clean[LIB]])
                blocks.append(embed(windows))
            for k,mode in enumerate(MODES):
                for f in range(3):
                    b=blocks[f][mode]
                    phase[i,a,k,f]=mask(pick(b[:12],b[12:])).reshape(4,3,33)
                    copies[i,a,k,f]=mask(pick(b[3:12],b[:3])).reshape(3,3,33)
                for j in range(3):
                    # Both directions have the same library ordering.
                    q=np.concatenate([blocks[f][mode][3+j:12:3] for f in range(2)])
                    for out,t in ((same,j),(moved,(j+1)%3)):
                        c=np.stack([blocks[f][mode][t] for f in range(2)])
                        out[i,a,k,:,:,j,:]=mask(pick(q,c)).reshape(2,3,33)
            del blocks,b,q,c
        del raw
        check(time.monotonic()-start<900,'budget')
        if (i+1)%4==0:
            print('fixed choices',i+1,round(time.monotonic()-start,1),flush=True)
    with CHOICES.open('xb') as fp:
        np.savez(fp,phase=phase,copy=copies,same=same,moved=moved)
    return digest(CHOICES.read_bytes())


def recover_periods(nuisance):
    text=(ROOT/'s4_source.py').read_text(encoding='utf8')
    check(digest(text.encode())==SOURCE,'generator changed')
    from s4_source import record
    periods=[]
    for i in range(16):
        r=record(0,i)
        raw=r['centers'].tobytes()+r['bga'].tobytes()+r['bgb'].tobytes()
        fingerprint=digest(raw+np.array([r['period'],r['offset']]).tobytes())
        check(fingerprint==nuisance[i],'incorrect period')
        periods.append(r['period'])
        del r
    return periods


def unpack(bits,n):
    check((bits>0).all() and (bits<(1<<n)).all(),'out of range mask')
    positive=(bits[...,None]&(1<<np.arange(n)))>0
    return positive/positive.sum(axis=-1,keepdims=True)


def phase_target(p):
    mod=((Q[:,None]-LIB)*64000)%p
    dist=np.minimum(mod,p-mod)
    rank=((dist[:,:,None]<dist[:,None,:]).sum(axis=-1)
          +.5*((dist[:,:,None]==dist[:,None,:]).sum(axis=-1)-1))/9.
    return rank,20*dist<=p


def tabulate(periods,frozen):
    check(digest(CHOICES.read_bytes())==frozen,'choices changed')
    with np.load(CHOICES,allow_pickle=False) as x:
        choices={k:unpack(x[k],n) for k,n in [('phase',10),('copy',3),('same',2),('moved',2)]}
    rows=[]
    for i,p in enumerate(periods):
        ranks,hits=phase_target(p)
        for a,arm in enumerate(ARMS):
            for k,mode in enumerate(MODES):
                for f in range(3):
                    for j,v in enumerate(VIEWS):
                        sel=choices['phase'][i,a,k,f,j]
                        r=dict(draw=i,arm=arm,mode=mode,view=v,family=f,
                               rank=float((sel*ranks[:,None]).sum(-1).mean()),
                               hit=float((sel*hits[:,None]).sum(-1).mean()),
                               chance=float(hits.mean()),copy=None,same=None,moved=None)
                        if j:
                            c=choices['copy'][i,a,k,f,j-1]
                            r['copy']=float((c*np.eye(3)[:,None]).sum(-1).mean())
                            if f<2:
                                for task in ('same','moved'):
                                    w=choices[task][i,a,k,f,j-1]
                                    r[task]=float(w[:,:,f].mean())
                        rows.append(r)
    return rows

def summarize(rows):
    at={(r['draw'],r['arm'],r['mode'],r['view'],r['family']):r for r in rows}
    check(len(at)==len(rows)==1152,'row count')
    report={}
    for arm in ARMS:
        report[arm]={}
        for mode in MODES:
            views={}
            for view in VIEWS:
                def series(f,col):
                    return np.array([at[i,arm,mode,view,f][col] for i in range(16)])
                placebo=series(2,'rank')
                null=float(placebo.mean())
                values=dict(random_rank=null,opportunity=float(series(2,'chance').mean()))
                for f,name in enumerate(('switched','smooth')):
                    rank,hit=series(f,'rank'),series(f,'hit')
                    delta=rank-placebo
                    n=int(((rank>.55)&(delta>.05)).sum())
                    passed=(n>=13 and np.median(delta)>0 and hit.mean()>values['opportunity']+.05
                            and .45<=null<=.55)
                    values[name]=dict(rank=float(rank.mean()),hit=float(hit.mean()),
                                      med_delta=float(np.median(delta)),votes=n,passed=bool(passed))
                if view!='clean':
                    copy=np.mean([series(f,'copy') for f in range(3)],axis=0)
                    same,moved=[np.mean([series(f,key) for f in range(2)],axis=0)
                                for key in ('same','moved')]
                    n=int((copy>.75).sum())
                    m=int(((same>.60)&(same-moved>.05)).sum())
                    values.update(copy=float(copy.mean()),copy_votes=n,copy_pass=n>=13,
                                  same=float(same.mean()),moved=float(moved.mean()),
                                  mark_votes=m,mark_pass=m>=13)
                views[view]=values
            report[arm][mode]=views
    return report


def main():
    start=time.monotonic()
    check(not any(f.exists() for f in (TABLE,LEDGER,CHOICES)), 'existing results')
    nuisance,prior=verify()
    frozen=choose(start)
    print('all masks frozen',frozen,flush=True)
    periods=recover_periods(nuisance)
    rows=tabulate(periods,frozen)
    data=dict(choices_sha256=frozen,periods=periods,inputs=prior,summary=summarize(rows),
              seconds=time.monotonic()-start)
    payload=json.dumps(data,indent=2,allow_nan=False)
    check(len(payload.encode())+CHOICES.stat().st_size<90*2**20,'size')
    check(time.monotonic()-start<900,'timeout')
    with TABLE.open('x',encoding='utf8',newline='') as fp:
        writer=csv.DictWriter(fp,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    with LEDGER.open('x',encoding='utf8') as fp:
        fp.write(payload+'\n')
    print('S9 complete',len(rows),'rows',flush=True)


if __name__=='__main__':
    with threadpool_limits(limits=1), np.errstate(over='raise',invalid='raise',divide='raise'):
        main()
