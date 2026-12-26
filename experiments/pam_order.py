"""PO-02/03. File-order probes evaluated strictly across calendar blocks."""
import csv
from pathlib import Path
import sys
from collections import defaultdict, Counter

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from pam_tables import check


def read(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def indices(x):
    return np.unique(x,return_inverse=True)[1].reshape(-1)


def package(root,seconds):
    days=read(root/"days.csv")
    book={(d["source"],d["day"].replace("-","")):d for d in days if int(d["seconds"])==seconds}
    name={30:"30secDataset.csv",240:"4minDataset.csv"}[seconds]
    data=read(root/name)
    src,lab,suf,calendar=[],[],[],[]
    cells=defaultdict(list)
    for i,r in enumerate(data):
        source,date,suffix=r["FileName"].rsplit("_",2)
        assert source==r["Dataset"] and suffix.endswith(".wav")
        src.append(source)
        lab.append(int(r["Label"]))
        suf.append(suffix[:-4])
        cells[source,date].append(i)
        calendar.append(book[source,date])
    assert set(cells)==set(book)
    fold,alt=[np.array([int(d[k]) for d in calendar]) for k in ("fold","alt")]
    blocks=indices([d["block"] for d in calendar])
    y=np.array(lab)
    rank=np.empty((2,len(data)),int)
    ties=0
    for k,members in cells.items():
        n=len(members)
        ties+=n-len({suf[i] for i in members})
        pos=int(book[k]["pos"])
        assert y[members].sum()==pos and n-pos==int(book[k]["neg"])
        for j,order in enumerate((members,sorted(members,key=lambda i:(suf[i],i)))):
            rank[j,order]=((2*np.arange(n)+1)*5)//n
        for code in (fold,alt):
            assert len(set(code[members]))==1
    for b in set(blocks):
        for code in (fold,alt):
            assert len(set(code[blocks==b]))==1
    return np.array(src),blocks,list(cells.values()),np.array([fold,alt]),rank,y,ties


def forecast(s,fold,x,y):
    # Within each forecast use the other five folds. No counts based on validation/test labels.
    st=indices(s)
    key=st*10+x
    n=(st.max()+1)*10
    weight=np.bincount(fold*n+key,minlength=n*7).reshape(7,n)
    pos=np.bincount(fold*n+key,weights=y,minlength=n*7).reshape(7,n)
    def total(table):
        return table.sum(0)[None,:]-table-np.roll(table,-1,axis=0)
    count,hit=total(weight),total(pos)
    def bysrc(z):
        return z.reshape(7,-1,10).sum(2)
    prior=(1+bysrc(hit))/(2+bysrc(count))
    p0=prior[fold,st]
    pred=(hit[fold,key]+10*p0)/(count[fold,key]+10)
    assert ((pred>0)&(pred<1)).all()
    return p0,pred,bysrc(count)[fold,st]


def auc(pos,neg):
    # Small number of rank bins in each cell, including the half-tie contribution.
    return (np.sum(pos*(np.cumsum(neg)-.5*neg))/(pos.sum()*neg.sum()))


def aggregate(src,b,cells,y,p0,p,avail):
    delta=(y-p0)**2-(y-p)**2
    a=defaultdict(list)
    mixed=0
    for m in cells:
        labels=y[m]
        if 0<labels.sum()<len(m):
            prob,ix=np.unique(p[m],return_inverse=True)
            w=np.bincount(ix,weights=labels,minlength=len(prob))
            a[b[m[0]]].append(auc(w,np.bincount(ix)-w))
            mixed+=1
    freq=np.bincount(b)
    per=np.bincount(b,weights=delta)/freq
    print("Brier source,rank,gain,block gain",*(f"{v:+.8f}" for v in
          [np.mean((y-p0)**2),np.mean((y-p)**2),delta.mean(),per.mean()]))
    print("mixed cells,blocks,block AUC",mixed,len(a),f"{np.mean([np.mean(z) for z in a.values()]):.8f}")
    biggest=np.argmax(freq)
    print("largest block size, gain without",max(freq),f"{delta[b!=biggest].mean():+.8f}")
    study=np.array([s.split("_")[0] for s in src])
    print("study,files,unsupported,own gain,others gain")
    for s in sorted(set(study)):
        use=study==s
        print(s,sum(use),sum(avail[use]==0),f"{delta[use].mean():+.8f}",f"{delta[~use].mean():+.8f}")


def run(root,shuffle):
    check(root)
    rng=np.random.default_rng(26122607)
    for sec in (240,30):
        src,b,cells,folds,features,y,ties=package(root,sec)
        print("seconds files blocks cells ties",sec,len(src),len(set(b)),len(cells),ties)
        if not shuffle:
            for key,f in zip(("fold","alt"),folds):
                for tag,x in zip(("order","suffix"),features):
                    print(sec,key,tag)
                    aggregate(src,b,cells,y,*forecast(src,f,x,y))
            continue
        # Preserve all date and source frequencies, same permutations for both predictors.
        null=np.repeat(y[None,:],499,axis=0)
        for ix in cells:
            null[:,ix]=rng.permuted(null[:,ix],axis=1)
            assert np.all(null[:,ix].sum(1)==y[ix].sum())
        for tag,x in zip(("order","suffix"),features):
            def score(v):
                base,p,_=forecast(src,folds[0],x,v)
                return np.mean((v-base)**2-(v-p)**2)
            actual=score(y)
            dist=np.array([score(v) for v in null])
            count=int(sum(dist>=actual-1e-13))
            print(sec,tag,"observed",f"{actual:+.8f}","exceed",count,"of 499","rank",
                  f"{(count+1)/500:.3f}","shuffled 2.5 50 97.5",np.percentile(dist,[2.5,50,97.5]).round(7))


if __name__=="__main__":
    assert sys.argv[1] in ("held","shuffle")
    run(Path(sys.argv[2]),sys.argv[1]=="shuffle")
