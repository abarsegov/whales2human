"""Blind evaluation. Use with python -I, one thread per process. No scores sent to the author."""
import sys, json, hashlib, time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np

D = Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from hu_worlds import world, EVENTS, RECS
from hu_detector import detect


def auc(value, tag):
    yes, no = value[tag], np.sort(value[~tag])
    if not len(yes) or not len(no):
        return np.nan
    sides = sum(np.searchsorted(no,yes,side=side) for side in ('left','right'))
    return sides.sum() / (2.*len(yes)*len(no))


def local(groups, pred, labels):
    features = []
    for group,hints,truth in zip(groups,pred,labels,strict=True):
        allscores = []
        for r,s,y in zip(group,hints,truth,strict=True):
            for t,v,z in zip(r,s,y,strict=True):
                if len(t)<12:
                    continue
                pos = z[2:-2]
                if not pos.any() or pos.all():
                    continue
                allscores.append((auc(np.asarray(v)[2:-2],pos),auc(np.diff(t)[1:-2],pos)))
        if allscores:
            features.append([*np.mean(allscores,axis=0),len(allscores)])
        else:
            features.append([0.,0.,0])
    return features


def model(groups):
    for g in groups:
        for a,b in g:
            a.flags.writeable = b.flags.writeable = False
    scores, pred = detect(groups)
    scores = np.asarray(scores)
    assert scores.shape==(10,3) and np.isfinite(scores).all()
    for g,h in zip(groups,pred,strict=True):
        for stream,pair in zip(g,h,strict=True):
            for t,v in zip(stream,pair,strict=True):
                assert np.shape(v)==t.shape and np.isfinite(v).all()
    return scores.tolist(), pred


def one(job):
    key,family,phase,level,i = job
    seed = np.random.SeedSequence([key,ord(family),ord(phase),level,i])
    arm = phase if phase in 'DCL' else 'N'
    data,truth,sham,share,n = world(seed,family,arm,level)
    res = {}
    score,pred = model(data)
    res[phase]=score
    if arm=='D':
        res['local'] = local(data,pred,truth)
    if arm=='L':
        assert all(len(x[0])==len(y[0]) and len(x[1])==len(y[1])
                   for g,h in zip(data,sham) for x,y in zip(g,h))
        # A swapped B event can appear in observed A. Replacements preserve membership.
        drift = 0
        for g,h in zip(data,sham,strict=True):
            for r,s in zip(g,h,strict=True):
                for x,y in zip(r,s,strict=True):
                    if not np.array_equal(x,y):
                        from collections import Counter
                        drift += (Counter(x)-Counter(y)).total()
        assert drift <= share*sum(EVENTS)+1e-6
        res['S']=model(sham)[0]
        if level==3:
            reverse = tuple(tuple((b,a) for a,b in g) for g in data)
            res['R']=model(reverse)[0]
    return dict(family=family,phase=phase,level=level,i=i,share=share,n=n,results=res)


def jobs(key,stage):
    if stage=='cal':
        info=[('K',0,199)]
    elif stage=='null':
        info=[('N',0,120)]
    else:
        assert stage in 'DCL' and len(stage)==1
        info=[(stage,k,60) for k in (1,2,3)]
    for p,l,n in info:
        for i in range(n):
            for f in 'AB':
                yield (key,f,p,l,i)


def execute(stage,workers,root,key):
    now=time.monotonic()
    saved = root/(stage+'.jsonl')
    spec = list(jobs(key,stage))
    rows=[]
    if saved.exists():
        rows=[json.loads(x) for x in saved.read_text().splitlines()]
        assert [(r['family'],r['phase'],r['level'],r['i']) for r in rows]==[x[1:] for x in spec[:len(rows)]]
    assert len(rows)<len(spec)
    with ProcessPoolExecutor(max_workers=workers) as pool, saved.open('a',encoding='ascii',newline='\n') as f:
        for i,row in enumerate(pool.map(one,spec[len(rows):],chunksize=2),len(rows)+1):
            f.write(json.dumps(row,separators=(',',':'),allow_nan=False)+'\n')
            if i % 40 == 0:
                f.flush()
                print(stage,i,round(time.monotonic()-now,1),flush=True)
    print(stage,len(spec),hashlib.sha256(saved.read_bytes()).hexdigest()[:16],flush=True)
