"""FL180. Select one common target by both spacings and symmetrize current features."""
from bisect import bisect_left
from collections import Counter,defaultdict
from datetime import datetime
from decimal import Decimal as D
from pathlib import Path
import math,sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from bench import read,fits,align
from compare import interval,report


def common(base,update,x,y,a,c):
    def predict(model,features):
        intercept,beta = model
        return intercept+math.fsum(v*w for v,w in zip(beta,features,strict=True))
    def mixed(model,extra):
        return (predict(model,x+extra)+predict(model,y+extra))/2
    return mixed(base,[]),mixed(update,[a]),mixed(update,[c])


def symmetric(x,y,v,w):
    return common((0.,[1.]),(1.,[1.,2.]),[x],[y],v,w)


def chronicle(raw):
    groups = defaultdict(dict)
    origin = datetime(2015,1,1)
    for j,row in raw.items():
        stamp = datetime.strptime(row['file'].split('.')[-2],'%Y%m%dT%H%M%SZ')
        t = int((stamp-origin).total_seconds())
        if stamp<datetime(2016,8,1) or t%86400+64>86400:
            continue
        rec = groups[row['recorder']]
        rec[t] = min((D(row['start']),j),rec.get(t,(D('Infinity'),)))
    return {name:(sorted(d),{k:v[1] for k,v in d.items()}) for name,d in groups.items()}


def target(raw,times,ids,t,a,c):
    u,v = D(raw[a]['spacing']),D(raw[c]['spacing'])
    start,stop = bisect_left(times,t+1800),bisect_left(times,t+11160)
    for k in times[start:stop]:
        j = ids[k]
        s = D(raw[j]['spacing'])
        if min(abs(s-u),abs(s-v))>=1:
            return j


def profile(row,features):
    values = features.copy()
    s = int(row['spacing'].replace('.',''))/1000
    values[12:16] = [s,s*s,float(row['level']),float(row['noise'])]
    return values


def build():
    assert symmetric(3.,5.,1.,2.)==(4.,7.,9.)
    assert symmetric(5.,3.,2.,1.)==(4.,9.,7.)
    raw,p,roster = read()
    q = fits(p,roster)
    align(raw,roster,q)
    base = p.fit([r for r in roster['fit'] if r['B']],2)
    rec = chronicle(raw)
    flow,rows = Counter(),[]
    for r in roster['test']:
        if not r['C']:
            continue
        a,c = r['A'],r['C']
        t = r['issue']-64
        times,ids = rec[r['rec']]
        assert a==ids[t]
        j = target(raw,times,ids,t,a,c)
        assert j==target(raw,times,ids,t,c,a)
        def pulse(i):
            return int(raw[i]['spacing'].replace('.',''))
        alt = min(((m,k) for m,k in ids.items() if 1800<=m-t<11160 and
                   abs(pulse(k)-pulse(a))>=1000 and abs(pulse(k)-pulse(c))>=1000),default=(None,None))[1]
        assert j==alt
        x = profile(raw[a],r['x'][2])
        z = profile(raw[c],r['x'][2])
        assert x==r['x'][2]
        va,vc = r['log_pace'],math.log(float(raw[c]['pace']))
        h,qa,qc = common(base,q,x,z,va,vc)
        assert (h,qc,qa)==common(base,q,z,x,vc,va)
        assert abs(qa-qc-q[1][-1]*(va-vc))<1e-12
        if r['B'] is None:
            assert j is None
            flow['originally_missing']+=1
            continue
        assert (j==r['B'])==r['separate']
        if j is None:
            flow['lost']+=1
            continue
        original = j==r['B']
        flow['retained' if original else 'replaced']+=1
        y = math.log(float(raw[j]['pace']))
        peaks = all(D(raw[k]['peak'])>=2*D(raw[k]['second']) for k in (a,c,j))
        ontime = all(D(raw[k]['end'])<64 for k in (a,c))
        rows.append(dict(r,issue=t+65,B=j,target=raw[j]['file'],y=y,R=h,Q=qa,QC=qc,
                         blend=(qa+qc)/2,old=original,allpeaks=peaks,before=ontime,
                         contrast=(vc-va)*q[1][-1]*(qc+qa-2*y)))
    print('C eligible, retained replaced lost originally_missing',sum(flow.values()),
          *(flow[k] for k in ('retained','replaced','lost','originally_missing')))
    assert sum(flow.values())==226 and flow['retained']==90 and flow['originally_missing']==48
    return rows


def main():
    rows = build()
    print('panel n distinct_B stations weeks, QA* QC* blend savings vs R* (%), D (pp), MAE ms R* QA* QC* blend')
    ga,d = report('all',rows)
    first = {}
    for r in sorted(rows,key=lambda r:r['issue']):
        first.setdefault(r['B'],r)
    earliest = report('earliest',list(first.values()))
    prior = report('same_90',[r for r in rows if r['old']])
    report('replaced',[r for r in rows if not r['old']])
    report('strong',[r for r in rows if r['allpeaks']])
    report('strict',[r for r in rows if r['before']])
    sites = sorted({r['station'] for r in rows})
    omit = [report('drop'+str(k),[r for r in rows if r['station']!=k])[1] for k in sites]
    bounds = [interval(rows,k) for k in (1,4)]
    if len(rows)<100 or len({r['week'] for r in rows})<20 or len(sites)<4:
        verdict = 'insufficient matched support'
    elif d<=0:
        verdict = 'fixed A advantage failed'
    elif d>=1 and ga>0 and all(lo>0 for lo,hi in bounds) and min(*omit,earliest[1],prior[1])>0:
        verdict = 'exploratory A advantage'
    else:
        verdict = 'A advantage inconclusive'
    print('decision',verdict)
    print('all target, predictor swap, and independent selection checks passed')


if __name__=='__main__':
    main()
