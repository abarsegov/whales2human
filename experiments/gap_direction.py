"""GP-01. python -IB gap_direction.py CU_INPUTS MAY_INPUTS"""
from collections import Counter
from math import log
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import two_click_transfer as ct

S,H = ct.STEP,ct.HZ


def reflect(rows,n):
    out = [ct.Row(r.line,r.wearer,n-1-r.marks[::-1]) for r in rows]
    return sorted(out,key=lambda r:(r.start,r.line))


def clock(data,reverse):
    result = {}
    counts = Counter()
    for key,(n,original) in data.items():
        rows = reflect(original,n) if reverse else original
        if reverse:
            back = reflect(rows,n)
            assert len(back)==len(original)
            for u,v in zip(original,back):
                assert (u.line,u.wearer)==(v.line,v.wearer)
                np.testing.assert_array_equal(u.marks,v.marks)
        own = [p for p in rows if p.wearer]
        other = [p for p in rows if not p.wearer]
        for i,p in enumerate(own):
            q = own[i+1] if i+1<len(own) else None
            nxt = n+1 if q is None else q.start
            counts['anchors'] += 1
            if nxt<=p.end:
                counts['overlap'] += 1
                continue
            if n-p.end<ct.LIMIT:
                counts['short'] += 1
                continue
            counts['full'] += 1
            if q is None:
                counts['terminal'] += 1
            a,b = p.line,q.line if q else None
            ix = (key,b,a) if reverse else (key,a,b)
            assert ix not in result
            ticks = []
            for k in range(1,99):
                c = p.end+k*S
                if nxt<=c:
                    break
                ticks.append((ct.annotation_features(c,p,own[i-1] if i else None,own,other),
                              int(nxt<=c+S)))
            if ticks:
                result[ix] = ticks
            else:
                counts['too_early'] += 1
    print('clock',int(reverse),dict(counts))
    return result


def original_clock(data,common,f,b):
    # No reflected samples in this check. Check the half-open endpoints
    # by marking the two ends of the gap on the source sample clock.
    tested = 0
    for key,a,z in common:
        n,rows = data[key]
        index = {p.line:p for p in rows}
        e,t = index[a].end,index[z].start
        left,right = f[key,a,z],b[key,a,z]
        assert n-e>=ct.LIMIT and t+1>=ct.LIMIT
        assert len(left)==len(right)==min(98,(t-e-1)//S)
        others = [r for r in rows if not r.wearer and len(r.marks)>1]
        for k,((x,hit),(y,back_hit)) in enumerate(zip(left,right),1):
            c,d = e+k*S,t-k*S
            assert hit==back_hit==(c<t<=c+S)==(d-S<=e<d)
            assert x[1]==y[1] and x[2]==y[2]
            assert bool(x[10])==any(r.start>=c-H and r.marks[1]<c for r in others)
            assert bool(y[10])==any(r.end<=d+H and r.marks[-2]>d for r in others)
            assert bool(x[11])==any(r.start>=c-2*H and r.marks[1]<c-H for r in others)
            assert bool(y[11])==any(r.end<=d+2*H and r.marks[-2]>d+H for r in others)
            assert bool(x[12])==any(c-H<=r.start<c for r in rows if not r.wearer)
            assert bool(y[12])==any(d<r.end<=d+H for r in rows if not r.wearer)
            tested += 1
    print('check original timeline gaps and matched ticks',len(common),tested)


def matrix(series,keys):
    X,Y,G,F = [],[],[],[]
    for i,ix in enumerate(keys):
        for x,y in series[ix]:
            X.append(x)
            Y.append(y)
            G.append(i)
            F.append(ix[0])
    return np.asarray(X,float),np.array(Y,float),np.array(G),np.array(F)


def groups(files):
    return {'pool':np.ones(len(files),bool),
            **{d:np.array([ct.DATES[k[:6]]==d for k in files]) for d in sorted(set(ct.DATES.values()))}}


def support(label,mat):
    x,y,g,files = mat
    ok = True
    for d,m in groups(files).items():
        q = x[:,10]>0
        hits = int(y[m].sum())
        warned = int(y[m&q].sum())
        print('support',label,d,'gaps bins hits Q Qhits',
              len(set(g[m])),int(m.sum()),hits,int((q&m).sum()),warned)
        if d!='pool':
            ok &= hits>=20 and warned>=5
    return ok


def score(mat,coef,substitute=None):
    x,y,_,files = mat
    values = {}
    for name,beta in coef.items():
        cols = list(range(10))+ct.ARMS[name]
        z = x[:,cols]@beta
        values[name] = -np.logaddexp(0,(1.-2*y)*z)
    if substitute is not None:
        z = x[:,:10]@coef['Q'][:10]+substitute*coef['Q'][-1]
        values['swap'] = -np.logaddexp(0,(1.-2*y)*z)
    return values


def detail(label,mat,values):
    _,y,_,files = mat
    for name,m in groups(files).items():
        n = int(y[m].sum())
        numbers = [((values[a]-values[b])[m].sum()/n if n else float('nan'))
                   for a,b in [('Q','base'),('P','base'),('D','base'),('Q','D')]]
        print('gain',label,name,'Q P D Q-D',*(f'{v:+.9f}' for v in numbers))


def compare(left,right,coef,label):
    x,y,g,files = left
    assert all(np.array_equal(a,b) for a,b in zip(left[1:],right[1:]))
    f = score(left,coef,right[0][:,10])
    r = score(right,coef,x[:,10])
    detail('matched-fwd-'+label,left,f)
    detail('matched-rev-'+label,right,r)
    fg,rg = f['Q']-f['base'],r['Q']-r['base']
    gap = fg-rg
    swap = .5*((f['Q']-f['swap'])+(r['swap']-r['Q']))
    passed = True
    for d,m in groups(files).items():
        n = int(y[m].sum())
        if not n:
            print('no hits',d)
            return False
        diff = gap[m].sum()/n
        discord = (x[:,10]!=right[0][:,10])&m
        print('contrast',label,d,'forward-reverse swapped discordant bins and hits',
              f'{diff:+.9f}',f'{swap[m].sum()/n:+.9f}',int(discord.sum()),int(y[discord].sum()))
        passed &= diff>=.010 if d=='pool' else diff>0 and fg[m].sum()>0
    loo = []
    for key in sorted(set(files)):
        keep = files!=key
        if not y[keep].sum():
            return False
        loo.append((gap[keep].sum()/y[keep].sum(),key))
    print('deletion',label,'min max',*min(loo),*max(loo))
    return bool(passed and min(loo)[0]>0)


def main(train,may):
    data = {k:(n,rows) for k,n,rows in ct.recordings(may)}
    assert len(data)==17 and sum(len(rows) for n,rows in data.values())==399
    f,b = clock(data,False),clock(data,True)
    common = sorted(set(f)&set(b))
    assert all(None not in ix for ix in common)
    original_clock(data,common,f,b)
    a,z = matrix(f,f),matrix(b,b)
    left,right = matrix(f,common),matrix(b,common)
    assert len(a[1])==3466 and a[1].sum()==166
    support('full-fwd',a)
    support('full-rev',z)
    ok = support('matched-fwd',left) & support('matched-rev',right)
    X,Y,days = ct.training(train)
    for omit in [None,ct.cu.BIG]:
        keep = np.ones(len(X),bool) if omit is None else days!=omit
        coef = {name:ct.cu.fit(X[keep][:,list(range(10))+cols],Y[keep,0])
                for name,cols in ct.ARMS.items()}
        if omit is None:
            orig = score(a,coef)
            gains = [(orig[k]-orig['base']).sum()/166 for k in ['Q','P','D']]
            np.testing.assert_allclose(gains,[.03876251,.07011510,.00699815],rtol=0,atol=1e-7)
            detail('full-fwd',a,orig)
            detail('full-rev',z,score(z,coef))
        lab = omit or 'all'
        verdict = compare(left,right,coef,lab)
        print('decision',lab,'support',bool(ok),'contrast gates',verdict)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
