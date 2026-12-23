"""CT-04. python -IB transfer_sound.py CU_DATA MAY_DATA."""
from pathlib import Path
from math import log
import sys
import numpy as np
import soundfile as sf

sys.path.insert(0,str(Path(__file__).resolve().parent))
from two_click_transfer import (training,transfer,recordings,cu,STEP,LIMIT,HZ,DATES)
from pulse_reset import detect,pairs


def flag(a,b,c,e):
    # a and b are sample indices for frame closures, not frame starts.
    j = np.searchsorted(a,max(c-HZ,e+HZ//40+1))
    return j<len(a) and b[j]<c


def markers(p):
    a,b,_ = pairs(p)
    ok = np.array([(i,j) for i,j in zip(p,p[1:]) if i>=610 and 50<=j-i<=300],
                  dtype=int).reshape(-1,2)
    np.testing.assert_array_equal(np.column_stack([a,b]),ok)
    return a*60,b*60


def sound(root,x,z,files):
    out = []
    prefix = 0
    for name,frames,rows in recordings(root):
        signal,rate = sf.read(root/'S04'/(name+'.flac'),dtype='int16')
        assert signal.ndim==1 and len(signal)==frames and rate==HZ
        _,p = detect(signal)
        a,b = markers(p)
        own = [r for r in rows if r.wearer]
        other = [r for r in rows if not r.wearer and len(r.marks)>=2]
        starts = np.array([r.start for r in other],int)
        second = np.array([r.marks[1] for r in other],int)
        first = len(out)
        cuts = []
        for j,anchor in enumerate(own):
            e = anchor.end
            if frames-e<LIMIT:
                continue
            nxt = own[j+1].start if j+1<len(own) else frames+1
            for k in range(1,99):
                c = e+k*STEP
                if c>=nxt:
                    break
                i = len(out)
                assert name==files[i] and abs(x[i,1]-np.log1p(k*.3))<1e-12
                assert (nxt<=c+STEP)==z[i]
                qualified = (starts>=c-HZ)&(second<c)
                assert qualified.any()==(x[i,10]>0)
                restricted = (qualified & (starts>e+HZ//40)).any()
                pair = flag(a,b,c,e)
                older = flag(a,b,c-HZ,e)
                out.append((restricted,pair,older))
                cuts.append((c,e,pair))
        if cuts:
            # Replay the first flagged prefix if possible, otherwise a middle cutoff.
            c,e,result = next((r for r in cuts if r[2]),cuts[len(cuts)//2])
            _,q = detect(signal[:c])
            np.testing.assert_array_equal(q,p[60*p<=c])
            assert flag(*markers(q),c,e)==result
            prefix += 1
        print('audio',name,'bins',len(out)-first,'prefix checked',bool(cuts),flush=True)
    assert len(out)==len(x) and prefix==len(set(files))
    print('check prefixes',prefix,'bins',len(out))
    return np.array(out,int).T


def contest(train,y,day,x,z,files,flags,omit):
    keep = day!=omit
    base = x[:,:10]@cu.fit(train[keep,:10],y[keep])
    beta = cu.fit(train[keep,:11],y[keep])
    def ll(v):
        return -np.logaddexp(0,(1-2*z)*v)
    def improvement(bit):
        return ll(x[:,:10]@beta[:10]+bit*log(2)*beta[10])-ll(base)
    q = x[:,10]>0
    gated,audio,older = flags.astype(bool)
    gains = np.column_stack([improvement(f) for f in [q,gated,audio,older]])
    assert (gated<=q).all()
    removed = gated&~audio
    added = audio&~gated
    change = gains[:,2]-gains[:,1]
    assert (change[~(removed|added)]==0).all()
    dates = np.array([DATES[f[:6]] for f in files])
    groups = {'pooled':np.ones(len(z),bool)}
    groups.update({d:d==dates for d in sorted(set(dates))})
    passed = True
    for key,m in groups.items():
        targets = int(z[m].sum())
        v = gains[m].sum(0)/targets
        print('gain',omit,key,'Q gated audio older',*[f'{s:.9f}' for s in v])
        if omit is None:
            if key=='pooled':
                assert abs(v[0]-.038762508)<1e-8
                passed &= v[2]>=v[0]/2 and v[2]>v[3]
            passed &= v[2]>0
            for label,f in [('Q',q),('gated',gated),('audio',audio),
                            ('both',audio&q),('removed',removed),('added',added)]:
                print('flags',key,label,'bins',sum(m&f),'hits',int(z[m&f].sum()))
            terms = [change[m&f].sum() for f in [removed,added]]
            assert abs(sum(terms)-change[m].sum())<1e-10
            print('check',key,'nats gate, remove, add',gains[m,1].sum()-gains[m,0].sum(),*terms)
        elif key=='pooled':
            passed &= v[2]>0
    loo = []
    for file in sorted(set(files)):
        m = files!=file
        loo.append((gains[m,2].sum()/z[m].sum(),file))
    print('range',omit,'audio after deletion',*min(loo),*max(loo))
    return passed and (omit is not None or min(loo)[0]>0)


def main(train_root,may_root):
    x,z,files,_ = transfer(may_root)
    flags = sound(may_root,x,z[:,0],files)
    train,y,days = training(train_root)
    ok = [contest(train,y[:,0],days,x,z[:,0],files,flags,d) for d in [None,cu.BIG]]
    print('decision main, refit, pass',*map(bool,ok),all(ok))


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
