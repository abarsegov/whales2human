"""Within-file ordering and sensitivity to file differences in a two-detector rank."""
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import window as w


def patterns(rows,files):
    # Save the least extension of the score range needed for each exact order type.
    allpairs = w.edges(rows,"M",False)
    keys = w.KEYS
    positions = {name:j for j,name in enumerate(files)}
    d = max(max(r[k] for r in rows.values())-min(r[k] for r in rows.values()) for k in keys)
    lim = 2*(d+1)
    direct = {}
    for a,b in product(range(lim+1),repeat=2):
        if a+b>lim:
            continue
        for i,j,k in ((0,1,2),(0,2,1),(1,0,2),(1,2,0),(2,0,1),(2,1,0)):
            s = [0]*3
            s[j],s[k] = a,a+b
            def value(x,key):
                return rows[x][key]+s[positions[rows[x]["source"]]]
            signs = tuple(w.sign(value(p,key)-value(q,key)) for key in keys for p,q in allpairs)
            entry = (max(s),tuple(s))
            direct[signs] = min(direct.get(signs,entry),entry)
    reverse = {}
    for p,q in product(range(-lim,lim+1),repeat=2):
        values = {files[0]:0,files[1]:p,files[2]:q}
        lo,hi = min(values.values()),max(values.values())
        # Keep the square's outer corners, which need not be tested in the first search.
        shifted = {(i,key):r[key]+values[r["source"]] for i,r in rows.items() for key in keys}
        sig = []
        for key in keys:
            order = sorted({shifted[i,key] for i in rows})
            levels = {i:order.index(shifted[i,key]) for i in rows}
            sig.extend(w.sign(levels[i]-levels[j]) for i,j in allpairs)
        entry = (hi-lo,tuple(values[f]-lo for f in files))
        reverse[tuple(sig)] = min(reverse.get(tuple(sig),entry),entry)
    assert direct==reverse
    print("files",*files,"span cap",lim,"order types",len(direct))
    return sorted((v[0],v[1],k) for k,v in direct.items()),allpairs


def signature(sig,edges,mask,y):
    out = []
    for k in (0,1):
        scores = [sig[k*len(edges)+j]*(y[p]-y[q]) for j,(p,q) in enumerate(edges) if (p,q) in mask]
        out.append((sum(scores),sum(int(v!=0) for v in scores)))
    return out


def verdict(sample,y,fixed,records,edges,files):
    mask = w.edges(sample,"M",fixed)
    prior = {i:r["B"] for i,r in sample.items()}
    best = {}
    for cost,shift,sig in records:
        new = signature(sig,edges,mask,y)
        old = signature(sig,edges,mask,prior)
        status = []
        for k,key in enumerate(w.KEYS):
            def val(i):
                r = sample[i]
                return r[key]+shift[files.index(r["source"])]
            for labels,check in ((y,new[k]),(prior,old[k])):
                # Independent recount by considering only the positive-negative pairs.
                scores = [w.sign(val(i)-val(j)) for i in sample if labels[i] for j in sample
                          if not labels[j] and ((i,j) in mask or (j,i) in mask)]
                assert (sum(scores),len(scores)-scores.count(0))==check
            status.append(w.gate(new[k],None if fixed else old[k]))
        if not cost:
            assert status==["pass","pass"]
        conditions = {"one":"fail" in status,"both":status==["fail","fail"],"unsupported":"unknown" in status}
        for key,ok in conditions.items():
            if ok and key not in best:
                best[key] = (cost,shift,new,old,status)
    return best


def main():
    assert __debug__
    rows = {i:r for i,r in w.load().items() if i.startswith("M")}
    files = sorted({r["source"] for r in rows.values()})
    assert len(rows)==7 and len(files)==3
    records,edges = patterns(rows,files)
    local = [(i,j) for i,j in edges if rows[i]["source"]==rows[j]["source"]]
    for i,j in local:
        signs = [w.sign(rows[i][k]-rows[j][k]) for k in ("time",*w.KEYS)]
        assert len(set(signs))==1 and signs[0]!=0
        print("pair",i,j,"time 25 80 signs",*signs,"prior",rows[i]["B"],rows[j]["B"])
    for mode in ("free","single","agreed"):
        for fixed in (False,True):
            for sample,y in w.panels(rows,mode):
                best = verdict(sample,y,fixed,records,edges,files)
                verdicts = tuple(best[k][0] if k in best else "-" for k in ("one","both","unsupported"))
                bits = "".join(str(y[i]) for i in ("M3","M4","M8") if i in y) or "-"
                kept = [(i,j) for i,j in local if i in y and j in y]
                same = w.rank(sample,kept,"time",y)
                print("limit",mode,int(fixed),bits,*verdicts,"local rank and support",*same)
                for k,v in sorted(best.items()):
                    print("witness",mode,int(fixed),bits,k,*v)
    print("two independent enumerations and all anchor recounts agree")


if __name__=="__main__":
    main()
