"""Independent S82 panel checker. Stand-ins only when executed directly."""
from itertools import product
from statistics import median
import math
P=(76,78,79,80)
A='HJDKBUT'
M=('K4','V4')
R=('axis','full')
C=('Rank','Match','Flat','Burst','Noise')
F=('accuracy','direct','both','nullOK','pass','margin','diff','gain','repeatGain')


def integer(x,lo,hi):
    assert type(x) is int and lo<=x<=hi, ('integer',x,lo,hi)


def med(x):
    return median(x) if x else None


def derive(rows):
    assert type(rows) is list
    ix={}
    for r in rows:
        assert type(r) is dict
        assert type(r['panel']) is int and r['panel'] in P
        assert type(r['arm']) is str and len(r['arm'])==1 and r['arm'] in A
        assert r['mode'] in M and r['method'] in R and r['case'] in C
        integer(r['draw'],0,23)
        integer(r['complete'],0,1)
        integer(r['ordered'],0,1)
        integer(r['available'],0,2)
        if r['complete']:
            assert r['available']==2
            t=r['total']
            assert type(t) in (int,float) and math.isfinite(t) and 0<=t<=4060 and 2*t==int(2*t)
            integer(r['agree'],0,4060)
            assert not r['ordered'] or t>=2424
        else:
            assert r['ordered']==0 and r['total']==-3 and r['agree']==-1
        k=tuple(r[n] for n in ('panel','arm','mode','method','draw','case'))
        assert k not in ix,('duplicate',k)
        ix[k]=r
    assert len(ix)==4*7*2*2*24*5
    for p,a,m,d,c in product(P,A,M,range(24),C):
        x=ix[p,a,m,'axis',d,c]
        y=ix[p,a,m,'full',d,c]
        assert (x['available'],x['complete'])==(y['available'],y['complete'])
    out={}
    for p,a,m,h in product(P,A,M,R):
        def row(d,c,readout=h):
            return ix[p,a,m,readout,d,c]
        ac=di=bo=ma=0
        dif,gains,reps=[],[],[]
        for d in range(24):
            r=row(d,'Rank')
            match=row(d,'Match')
            ok=bool(r['complete'] and r['ordered'])
            direct=bool(r['complete'] and match['complete'] and r['agree']>=2030 and r['agree']-match['agree']>=406)
            ac+=ok
            di+=direct
            bo+=ok and direct
            if r['complete'] and match['complete']:
                dif.append(r['agree']-match['agree'])
                if h=='full':
                    axis=row(d,'Rank','axis')
                    g=r['total']-axis['total']
                    rep=r['agree']-axis['agree']
                    gains.append(g)
                    reps.append(rep)
                    ma+=ok and direct and g>=203 and rep>=203
        null=all(sum(row(d,c)['complete'] for d in range(24))>=20 and sum(row(d,c)['ordered'] for d in range(24))<=1 for c in ('Match','Flat','Burst'))
        out[p,a,m,h]=dict(accuracy=ac,direct=di,both=bo,nullOK=int(null),margin=ma,diff=med(dif),gain=med(gains) if h=='full' else 0,repeatGain=med(reps) if h=='full' else 0)
        out[p,a,m,h]['pass']=int(null and bo>=20)
    control=True
    for p,h in product(P,R):
        control &= bool(out[p,'U','V4',h]['pass'])
        control &= all(ix[p,'U','V4',h,d,'Noise']['available']==0 for d in range(24))
        for a in 'BT':
            control &= out[p,a,'V4',h]['both']<=1
            control &= all(sum(ix[p,a,'V4',h,d,c]['complete'] for d in range(24))>=20 for c in ('Rank','Match'))
    decision=dict(control=bool(control))
    for a in 'HD':
        full=all(out[p,a,'V4','full']['pass'] for p in P)
        axis=all(out[p,a,'V4','axis']['pass'] for p in P)
        loss=full and all(not out[p,a,'V4','axis']['pass'] and out[p,a,'V4','full']['margin']>=20 for p in P)
        decision[a]=dict(full=bool(control and full),axis=bool(control and axis),loss=bool(control and loss))
    decision['shared']={k:decision['H'][k] and decision['D'][k] for k in ('full','axis','loss')}
    return out,decision


def check(rows,summaries,decision):
    expected,wanted=derive(rows)
    assert type(summaries) is list and len(summaries)==112
    seen=set()
    for s in summaries:
        key=tuple(s[k] for k in ('panel','arm','mode','method'))
        assert type(s['panel']) is int and key in expected and key not in seen
        seen.add(key)
        for f in F:
            v=s[f]
            if f in ('nullOK','pass'):
                integer(v,0,1)
            elif f in ('accuracy','direct','both','margin'):
                integer(v,0,24)
            else:
                assert v is None or type(v) in (int,float) and math.isfinite(v)
            assert v==expected[key][f],('summary',key,f,v,expected[key][f])
    assert type(decision['control']) is bool
    for a in ('H','D','shared'):
        assert all(type(v) is bool for v in decision[a].values())
    assert decision==wanted
    return True


def standins():
    rows=[]
    for p,a,m,h,d,c in product(P,A,M,R,range(24),C):
        complete=int(c!='Noise')
        ordered=int(c=='Rank' and a not in 'BT' and (h=='full' or a=='U'))
        rows.append(dict(panel=p,arm=a,mode=m,method=h,draw=d,case=c,complete=complete,available=2*complete,ordered=ordered,total=(2800 if ordered else 2500) if complete else -3,agree=(2300 if ordered else 1800) if complete else -1))
    return rows


def selftest():
    rows=standins()
    out,dec=derive(rows)
    assert dec==dict(control=True,H=dict(full=True,axis=False,loss=True),D=dict(full=True,axis=False,loss=True),shared=dict(full=True,axis=False,loss=True))
    summaries=[dict(zip(('panel','arm','mode','method'),k),**v) for k,v in out.items()]
    assert check(rows,summaries,dec)
    summaries[0]['both']+=1
    try:
        check(rows,summaries,dec)
    except AssertionError:
        pass
    else:
        raise AssertionError('corrupt summary accepted')
    for r in rows:
        if r['arm']=='U' and r['mode']=='K4' and r['case']=='Noise':
            r['available']=1
    assert derive(rows)[1]['control']
    for r in rows:
        if r['panel']==76 and r['arm']=='U' and r['mode']=='V4' and r['case']=='Noise':
            r['available']=1
    dec=derive(rows)[1]
    assert not dec['control'] and not any(v for a in ('H','D','shared') for v in dec[a].values())
    rows=standins()
    for threshold in (2203,2206):
        for r in rows:
            if r['arm']=='H' and r['mode']=='V4' and r['method']=='full' and r['case']=='Rank':
                r['agree']=threshold
        out,dec=derive(rows)
        assert out[76,'H','V4','full']['direct']==(0 if threshold==2203 else 24)
        assert dec['H']['loss']==(threshold==2206)
    rows.append(dict(rows[0]))
    try:
        derive(rows)
    except AssertionError:
        pass
    else:
        raise AssertionError('duplicate accepted')
    print('PASS panel gate witnesses')


if __name__=='__main__':
    selftest()
