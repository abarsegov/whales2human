"""S81. Exercise both locks, tables and independent audit on a sparse engineering fixture."""
from pathlib import Path
import csv,sys,runpy,itertools,tempfile,json
import numpy as np
from threadpoolctl import threadpool_limits
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import s81_distance as local
import s81_compare as comp
import s81_score as score
from s81_predict import axis,geometry
from s81_source import parameters,sha,ARMS,CASES
from s81_witness import gram


def exercise(root):
    assert root.resolve().parent==HERE.resolve() and root.name.startswith('s81_temp_')
    audit=runpy.run_path(str(HERE/'s81-geometry-check.py'))['main']
    audit.__globals__.update(ROOT=root,parameters=lambda d,r:parameters(24,r))
    for obj in [local,comp]:
        for name,v in list(vars(obj).items()):
            if isinstance(v,Path) and (v==HERE or v.parent==HERE):
                setattr(obj,name,root if v==HERE else root/v.name)
    comp.parameters=lambda d,r:parameters(24,r)
    def put(name,val):
        with (root/('s81-'+name+'.json')).open('x') as f:
            json.dump(val,f)
    truth=[]
    records=[]
    scenes=[]
    gs=[]
    co=[]
    rng=np.random.default_rng(71081)
    for d,c in itertools.product(range(24),CASES):
        temp={}
        for r in (0,1):
            rank=parameters(24,r)[1][2]
            order=np.argsort(parameters(24,0)[1][2])[np.argsort(np.argsort(rank))]
            truth.append(dict(draw=d,case=c,receiver=r,identity=order.tolist()))
            for a,m in itertools.product(ARMS,score.MODES):
                ok=(d==0 or (d==1 and r==0) or (d==2 and a=='D' and c=='Match')) and c!='Noise'
                x=rank if c!='Reverse' else np.sign(rank)-rank
                if ok:
                    y=x[:,None] if c in score.LINEAR else rng.normal(size=(30,7))
                    g=gram(y)
                    u=axis(g,geometry(g)[2])
                    assert len(u)==30
                else:
                    g=u=np.empty(0)
                gs.append(g.ravel())
                co.append(u)
                v=dict.fromkeys(score.COUNT+score.FLAGS,0)
                v.update(dict.fromkeys(score.DETAIL,-3.))
                v.update(arm=a,mode=m,case=c,receiver=r,draw=d,valid=int(ok))
                score.order_stats(v,u,order,rank,c)
                records.append(v)
                temp.setdefault((a,m),[]).append(v)
        scenes.extend(score.scene(d,c,a,m,v) for (a,m),v in temp.items())
    def ptr(seq):
        return np.r_[0,np.cumsum([len(t) for t in seq])]
    np.savez(local.PRED,groups=np.arange(576).reshape(576,1,1),ptr=ptr(gs),g=np.concatenate(gs),
             coord=np.concatenate(co),candidate_ptr=ptr(co))
    put('truth',truth)
    put('seal',dict(truth=sha(comp.TRUTH),scripts={'s81_witness.py':local.code(HERE/'s81_witness.py')}))
    (root/'s81_witness.py').write_bytes((HERE/'s81_witness.py').read_bytes())
    put('locked',dict(seal=sha(local.SEAL),predictions=sha(local.PRED)))
    local.main(False)
    original,pairs=score.summarize(scenes,records)
    put('results',original)
    files={}
    for name,rows in [('pairs',pairs),('scenes',scenes),('records',records)]:
        path=root/('s81-'+name+'.csv')
        with path.open('x',newline='') as f:
            out=csv.DictWriter(f,[k for k in rows[0] if not k.startswith('_')],extrasaction='ignore')
            out.writeheader()
            out.writerows(rows)
        files[path.name]=sha(path)
    put('ledger',dict(lock=sha(local.LOCK),files=files))
    local.main(True)
    comp.main(False)
    comp.main(True)
    audit()
    result=json.loads(comp.RESULT.read_text())
    assert result['cross']['H']['V4']['order']==1 and not result['decision']['control']
    assert result['totals']['U']['V4']['Reverse']['compatible']==27405
    print('PASS S81 engineering fixture, all rows and sparse pairs')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1),tempfile.TemporaryDirectory(dir=HERE,prefix='s81_temp_') as td:
        exercise(Path(td))
