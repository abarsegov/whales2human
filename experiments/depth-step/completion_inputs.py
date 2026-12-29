"""FL36. Authenticate the full FL30 prediction panel without imputing an outcome."""
import hashlib
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from fit import Panel, predict, means, saving
from roster import tables, assemble, sample, digest, support


def forecasts():
    rows,_ = assemble(tables())
    train,obs,allrows = sample(rows,0),sample(rows,1),sample(rows,1,True,False)
    reference=(HERE/"roster.txt").read_text().splitlines()
    for tag,group in [("scored",train),("scored",obs),("current",allrows)]:
        assert " ".join(map(str,(tag,*support(group),digest(group)))) in reference
    assert (len(train),len(obs),len(allrows))==(1007,1898,2423)
    assert support(obs)[2]==316 and support(allrows)[2:]==(329,35,23)
    known=np.array([r["y"] is not None for r in allrows])
    assert digest([r for r in allrows if r["y"] is not None])==digest(obs)
    training=Panel(train)
    def with_values(value):
        p=Panel([dict(r,y=r["y"] if r["y"] is not None else value) for r in allrows])
        return p,predict(training,p)
    p,(o,f,_,beta)=with_values(np.nan)
    q,(u,v,_,gamma)=with_values(-987654.321)
    assert np.isnan(p.y[~known]).all() and np.all(np.isfinite(q.y))
    assert beta==gamma and np.array_equal(o,u) and np.array_equal(f,v)
    assert np.all(np.isfinite(np.r_[o,f,p.y[known]]))
    err=np.stack([p.y-o,p.y-f],axis=1)
    mse=means(p,err**2,known)
    assert f"{saving(mse)*100:+.6f}%"=="+0.860908%"
    assert f"{mse[0]-mse[1]:+.8f}"=="+15.72728729"
    return rows,p,o,f,known


def signature(p,o,f):
    b="".join(f"{u:.6f}|{v:.6f}\n" for u,v in zip(o,f,strict=True))
    return hashlib.sha256((digest(p.rows)+"\n"+b).encode()).hexdigest()


def main():
    _,p,o,f,k=forecasts()
    print("predictions",signature(p,o,f))
    for name,mask in [("all",k|~k),("observed",k),("missing",~k)]:
        print(name,int(mask.sum()),"files",len(set(p.file[mask])),"blocks",len(set(p.block[mask])),
              "weight",f"{p.w[mask].sum():.10f}")
    print("records with no observed depth at next minute",len(set(p.file)-set(p.file[k])))
    print("changed all missing labels, predictions and slope identical")
    mse=means(p,np.stack([p.y-o,p.y-f],axis=1)**2,k)
    print("measured-only scoring",f"{mse[0]-mse[1]:+.8f}",f"{saving(mse)*100:+.6f}%")


if __name__=="__main__":
    main()
