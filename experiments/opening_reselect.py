"""RD-03. Run python -I opening_reselect.py DATA_ROOT LEDGER_DIR. Requires openpyxl."""
import hashlib
import io
import math
import runpy
import sys
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from decimal import Decimal as D
from itertools import accumulate, pairwise
from pathlib import Path
from statistics import fmean
from openpyxl import load_workbook

if not __debug__:
    raise RuntimeError("Run with assertions")
with redirect_stdout(io.StringIO()):
    ref = runpy.run_path(str(Path(__file__).with_name("opening_repair.py")))
root,s,alt,calls,day,role,t,end,quality,vector = [
    ref[x] for x in ('root','s','alt','calls','day','role','t','end','quality','vector')]
original = {k:v[2] for k,v in ref['base'].items()}
gap = {i:vector(s[i]) for i in day}
short = {i:[p for p,x in enumerate(g,1) if 0<x<D('0.000008')] for i,g in gap.items()}
short = {i:p for i,p in short.items() if p}
before = '2015-03-02'


def trace():
    path = root/'alternate/Shane_Annotations.xlsx'
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d'
    desired = {s[i]['codaNUM2018'] for i in ref['targets']}
    book = load_workbook(path,read_only=True,data_only=True)
    found = defaultdict(list)
    try:
        cells = book['AllCodas'].iter_rows(values_only=True)
        names = next(cells)
        for line,row in enumerate(cells,2):
            if str(row[0]) in desired:
                found[str(row[0])].append((line,dict(zip(names,row,strict=True))))
    finally:
        book.close()
    pulse_counts = Counter()
    for i,j in ref['targets'].items():
        x = s[i]
        matches = found[x['codaNUM2018']]
        if len(matches)!=1:
            print('workbook',i,'matches',len(matches))
            continue
        line,y = matches[0]
        n = int(x['nClicks'])
        seconds = ['Duration']+['ICI'+str(p) for p in range(1,n)]
        pulses = ['IPI'+str(p) for p in range(1,n+1)]
        meta = (y['Tag']==x['Tag'] and y['REC']==x['REC'] and y['nClicks']==n
                and y['TsTo']==float(x['TsTo']))
        same_time = all(y[k] is not None and abs(float(y[k])-float(x[k]))<=1e-7 for k in seconds)
        same_pulse = all(y[k] is not None and abs(float(y[k])-float(x[k]))<=1e-4 for k in pulses)
        residual = D(alt[j]['Duration'])-sum(vector(alt[j]))
        difference = sum(D(str(y['ICI'+str(p)])) for p in short[i])-residual
        print('workbook',i,line,'metadata times pulses residual',
              meta,same_time,same_pulse,abs(difference)<=D('0.0000001'))
        if not (meta and same_time and same_pulse):
            continue
        for p,(left,right) in enumerate(pairwise(pulses),1):
            a,b = y[left],y[right]
            group = 'tiny' if p in short[i] else 'remaining'
            pulse_counts[group,'total'] += 1
            if a==b and a>0 and a!=65535:
                pulse_counts[group,'same'] += 1
    for group in ('tiny','remaining'):
        print('equal positive non-sentinel',group,pulse_counts[group,'same'],'of',pulse_counts[group,'total'])


def index(table):
    d = defaultdict(list)
    for i,x in table.items():
        d[x.get('Tag') or x['REC'][:6],D(x['TsTo'])].append(i)
    return {v[0]:k for k,v in d.items() if len(v)==1}


def audit():
    unique = index(s)
    backup = {k:i for i,k in index(alt).items()}
    links = {i:backup[unique[i]] for i in short if i in unique and unique[i] in backup}
    same = {i for i,j in links.items() if gap[i]==vector(alt[j])}
    cleared = {i for i,j in links.items()
               if [g for p,g in enumerate(gap[i],1) if p not in short[i]]==vector(alt[j])}
    assert not same & cleared
    print('selected rows',len(day),'short gaps',sum(map(len,short.values())),
          'calls by multiplicity',sorted(Counter(map(len,short.values())).items()))
    print('short calls per day',sorted(Counter(day[i] for i in short).items()))
    print('unique links / same originally / same on omission',len(links),len(same),len(cleared))
    return cleared


def edit(i,drop,preserve):
    g = gap[i]
    if not drop:
        return g
    if preserve:
        times = [v for p,v in enumerate(accumulate(g,initial=D(0))) if p not in drop]
        return [v-u for u,v in pairwise(times)]
    return [v for p,v in enumerate(g,1) if p not in drop]


def choose(lines,drop,preserve):
    # Rebuild the lagged roles in one pass. Quality is checked only after selection.
    ties = Counter(t[i] for i in lines)
    past = defaultdict(list)
    value,clean,result = {},{},{}
    for b in sorted(lines,key=lambda i:(t[i],i)):
        g = edit(b,drop.get(b),preserve)
        if len(g)<3 or min(g[:3])<=0:
            continue
        value[b] = fmean(math.log(float(v)) for v in g[:3])
        q,m = quality[b],s[b]
        n = int(m['nClicks'])-len(drop.get(b,()))
        clean[b] = (ties[t[b]]==1 and int(m['nClicks'])<=41 and len(g)+1==n
                    and min(g)>0 and abs(sum(g)-D(m['Duration']))<=D('0.0001')
                    and m['Focal']==('1.0' if role[b]==1 else '0.0')
                    and q['motion']=='ok' and q['dual_credit']=='0')
        same = past[role[b]]
        b0 = same[-1] if same else None
        a = max((ids[-1] for r,ids in past.items() if r!=role[b] and ids),
                key=lambda i:(t[i],i),default=None)
        same.append(b)
        if b0 is None or a is None or len(past[role[a]])<2:
            continue
        a0 = past[role[a]][-2]
        c = b,b0,a,a0
        if not all(clean[i] for i in c):
            continue
        if t[a]<end[b0] or t[b]-end[b0]>180 or t[b]-t[a]>120 or t[a]-end[a0]>180:
            continue
        if any(end[i]>t[j] for i,j in pairwise(sorted(c,key=t.get))):
            continue
        x = value[b]-value[b0]
        result[c] = abs(x)-abs(x-(value[a]-value[a0])/4)
    return result


def merge(table,n,lo,hi,mult):
    lower,upper,count = table.get(n,(math.inf,-math.inf,0))
    table[n] = min(lower,lo),max(upper,hi),count+mult


def combine(state,local):
    updated = {}
    for n,(lo,hi,m) in state.items():
        for nn,(l,h,c) in local.items():
            merge(updated,n+nn,lo+l,hi+h,m*c)
    return updated


def cases(drop,preserve):
    out = {}
    for lines in calls.values():
        out.update(choose(lines,drop,preserve))
    return out


def mean(c):
    return fmean(c.values()) if c else math.nan


def panel(data,omit):
    return {c:v for c,v in data.items() if not omit or day[c[0]]!=before}


def summarize(new,omit):
    old = panel(original,omit)
    new = panel(new,omit)
    shared = old.keys() & new.keys()
    ot = {c[0] for c in old}
    nt = {c[0] for c in new}
    print(' n / lost / added / different history',len(new),len(ot-nt),len(nt-ot),len(ot&nt)-len(shared))
    print(' gain / shared n old new',round(mean(new),9),len(shared),
          round(fmean(old[c] for c in shared),9),round(fmean(new[c] for c in shared),9))
    changed = {c for c in old.keys()|new.keys() if old.get(c)!=new.get(c)}
    print(' altered or unshared tuples per day',sorted(Counter(day[c[0]] for c in changed).items()))


def sweep(preserve,reference):
    state = [{0:(0.,0.,1)} for _ in range(2)]
    bits = [0,0]
    for label,lines in sorted(calls.items()):
        edits = [(i,p) for i in sorted(lines) for p in short.get(i,())]
        if len(edits)>18:
            print('range blocked by key with',len(edits),'positions')
            return
        local = {}
        for mask in range(1<<len(edits)):
            drop = defaultdict(set)
            for b,(i,p) in enumerate(edits):
                if mask&(1<<b):
                    drop[i].add(p)
            group = choose(lines,drop,preserve)
            total = math.fsum(group.values())
            merge(local,len(group),total,total,1)
        for k in (0,1):
            if k and label[0]==before:
                continue
            state[k] = combine(state[k],local)
            bits[k] += len(edits)
    for k in (0,1):
        states = state[k]
        count = sum(mult for lo,hi,mult in states.values())
        assert count==2**bits[k]
        lo = min(a/n for n,(a,b,m) in states.items() if n)
        hi = max(b/n for n,(a,b,m) in states.items() if n)
        for data in reference:
            subset = panel(data,k)
            n = len(subset)
            total = math.fsum(subset.values())
            assert states[n][0]-1e-10<=total<=states[n][1]+1e-10
        print('omit March 2',bool(k),'bits',bits[k],'choices',count,
              'n',min(states),max(states),'gain range',round(lo,9),round(hi,9),
              'nonnegative',hi>=0,'reaches .02',hi>=.02)


trace()
confirmed = audit()
for preserve in (True,False):
    print('preserve mark times',preserve)
    plain = cases({},preserve)
    assert plain.keys()==original.keys() and max(abs(plain[c]-original[c]) for c in plain)<1e-10
    exact = cases({i:short[i] for i in confirmed},preserve)
    full = cases(short,preserve)
    for name,result in (('S01 supported',exact),('all short',full)):
        for omit in (False,True):
            print(name,'omit March 2',omit)
            summarize(result,omit)
    sweep(preserve,(plain,exact,full))
