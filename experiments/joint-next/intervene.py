"""FL109. Project additional acoustic starts onto the fixed May outcomes."""
from collections import defaultdict
import csv
from decimal import Decimal as D
from hashlib import sha1,sha256
from itertools import product
from math import fsum
from pathlib import Path
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parent))
from joining import acquire
from repairs import tables
from wearers import register
from bouts import transform,transfer,summarize
from may import load_may

SHEET = {'a15':'b19','a16':'b21'}
MODES = {'main':(34,3,46),'separate':(35,5,45),'envelope':(8,0,5),
         'rail-free':(17,0,14),'rivals':(36,5,48)}
HZ = D(60000)


def pinned(path,digest):
    buf = path.read_bytes().replace(b'\r\n',b'\n')
    assert sha1(b'blob '+str(len(buf)).encode()+b'\0'+buf).hexdigest()==digest
    return buf.decode('utf8').splitlines()


def clip(short):
    return 'sw140'+short[0]+'_Coda_'+short[1:]


def evidence(folder,may):
    import xlrd
    pins = pinned(folder/'inputs.sha256','5d75c739a11d11eabafc81965c38331f66c1d88a')
    lookup = {name:sha for sha,name in map(str.split,pins)}
    sheets = {}
    for key in sorted(set(SHEET)|set(SHEET.values())):
        name = clip(key)+'.xls'
        buf = (may/'S04'/name).read_bytes()
        assert sha256(buf).hexdigest()==lookup[name]
        sheets[key] = xlrd.open_workbook(file_contents=buf).sheet_by_index(0)
    data = list(csv.DictReader(pinned(folder/'arrivals.tsv',
                    '94b02e56f7df1d66365b48495139d306b5bdcbca'),delimiter='\t'))
    assert len(data)==39
    for r in data:
        a = r['pair']
        for loc in (a,SHEET[a]):
            number = int(r[loc[0]])
            if number:
                sh = sheets[loc]
                assert 2<=number<=sh.nrows and sh.cell_value(number-1,0)!=''
        src = r['source']
        assert src in (a,SHEET[a]) and r['row']==r[src[0]]
    return data


def reconstruct(data,mode):
    # Check #5095 aggregate counts from nearest neighbours on each side
    # of each view-specific gap. No focal labels are read here.
    n = changed = eligible = 0
    wide,bracket,span = [],[],{}
    for a in SHEET:
        seq = []
        for r in data:
            if r['pair']!=a or r['valid' if mode=='rivals' else 'confirm']!='1':
                continue
            if mode=='rail-free' and int(r['rail']):
                continue
            if mode=='envelope' and not int(r['envelope']):
                continue
            seen = [int(r['a'])!=0,int(r['b'])!=0]
            if mode!='separate':
                key = r['source'],int(r['row'])
                if key==('b19',12):
                    continue
                if key in [('a15',14),('b21',2)]:
                    seen = [True,True]
            seq.append(((int(r['coreA']),int(r['coreB'])),seen))
        seq.sort()
        n += len(seq)
        marked = [D(t[0])/HZ for t,visible in seq if visible[0]]
        if marked:
            span[clip(a)] = min(marked),max(marked)
        for v in (0,1):
            assert all(x[0][v]<y[0][v] for x,y in zip(seq,seq[1:]))
            prior = None
            for j,(times,visible) in enumerate(seq):
                if not visible[v]:
                    if v==0:
                        wide.append((clip(a),D(times[0])/HZ))
                    continue
                if prior is not None and 6000<=times[v]-seq[prior][0][v]<480000:
                    eligible += 1
                    changed += int(j>prior+1)
                    if v==0:
                        bracket.extend((clip(a),D(seq[k][0][0])/HZ) for k in range(prior+1,j))
                prior = j
    assert (n,changed,eligible)==MODES[mode],(mode,n,changed,eligible)
    assert set(bracket)<=set(wide) and len(set(wide))==len(wide)
    return bracket,wide,span


def windows(rows,clips,day):
    values = {}
    for d,p,y,rec,line,_,_ in rows:
        label = y['nominal'][0]
        if d!=day or label is None:
            continue
        marks = clips[rec]
        t = next(a.t for a in marks if a.line==line)+1
        nxt = min((a for a in marks if t<a.t<=t+15),key=lambda r:(r.t,r.line))
        assert 1-nxt.focal==label
        values[rec,line] = t,nxt.t,label,p
    return values


def score(data,pair,overrides):
    l,r = pair
    def gain(p,y):
        return (p[l]-y)**2-(p[r]-y)**2
    return fsum(gain(p,overrides.get(k,y)) for k,(_,_,y,p) in data.items())/len(data)


def stress(candidates,data,pair):
    earliest = defaultdict(list)
    outer = set()
    early = set()
    for i,(rec,u) in enumerate(candidates):
        for k,(t,n,y,p) in data.items():
            if rec!=k[0]:
                continue
            if t-1<=u<=t:
                early.add(i)
            if t<u<n:
                earliest[k].append((u,i))
            if u+D('.010')>t and u-D('.010')<n:
                outer.add(k)
    lo,hi = [],[]
    for k,(t,n,y,p) in data.items():
        a,b = pair
        opts = (0,1) if k in outer else (y,)
        vals = [(p[a]-j)**2-(p[b]-j)**2 for j in opts]
        lo.append(min(vals))
        hi.append(max(vals))
    bounds = fsum(lo)/len(data),fsum(hi)/len(data)
    relevant = sorted({i for v in earliest.values() for t,i in v})
    assert set(earliest)<=outer
    feasible = []
    if len(relevant)<=12:
        for states in product((None,0,1),repeat=len(relevant)):
            labels = dict(zip(relevant,states))
            edits = {}
            for k,order in earliest.items():
                t,n,y,_ = data[k]
                choice = next((labels[i] for u,i in sorted(order) if labels[i] is not None),y)
                times = [(n,y)]
                times.extend((u,v) for h,v in labels.items() for rec,u in [candidates[h]]
                             if v is not None and rec==k[0] and u>t)
                assert sorted(times)[0][1]==choice
                edits[k] = choice
            feasible.append(score(data,pair,edits))
        assert bounds[0]-1e-12<=min(feasible)<=max(feasible)<=bounds[1]+1e-12
    return (len(early),len(relevant),len(earliest),len(outer)),feasible,bounds


def run(source,retag,may,library,folder):
    sys.path.append(str(Path(library).resolve()))
    up = acquire(Path(source))
    path = Path(retag).resolve()
    graph = register(up)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        root = Path(tmp)
        fixed = transform(tables(path,root)['both'])['both']
        rows,g = transfer(up,root,fixed,graph,Path(may))
        _,clips = load_may(up,root,Path(may))
    assert summarize(rows)==(-.00140491,.03220123) and len(rows)==76 and round(g,8)==-.61730328
    a,b = (windows(rows,clips,d) for d in ('140','143'))
    assert (len(a),len(b))==(60,14)
    evidence_rows = evidence(Path(folder),Path(may))
    sheet_names = [clip(k) for k in SHEET]
    assert all(s in clips for s in sheet_names) and all(clip(k) not in clips for k in SHEET.values())
    print('May 20 issued and scored on A15 and A16',
          *[(sum(r[3]==s for r in rows),sum(k[0]==s for k in a)) for s in sheet_names])
    pairs = [('A','B'),('rate','order')]
    for pair in pairs:
        print('reference','-'.join(pair),'%.8f %.8f'%(score(a,pair,{}),score(b,pair,{})))
    for mode in MODES:
        bracket,wide,span = reconstruct(evidence_rows,mode)
        inside = sum(rec in span and span[rec][0]<=t<n<=span[rec][1]
                     for (rec,line),(t,n,y,p) in a.items())
        print(mode,'parent',MODES[mode],'inside A span',inside)
        for name,v in (('link',bracket),('wide',wide)):
            for pair in pairs:
                stats,exact,outer = stress(v,a,pair)
                if pair==pairs[0]:
                    print(name,'candidates',len(v),'early/relevant/issues/expanded',*stats)
                other = score(b,pair,{})
                tx = 'outer only'
                if exact:
                    tx = 'May20 %+.8f %+.8f both %+.8f %+.8f'%(min(exact),max(exact),
                        (min(exact)+other)/2,(max(exact)+other)/2)
                print('-'.join(pair),tx,'May20 expanded %+.8f %+.8f'%outer)
    print('four sheets, five link reconstructions, forecast keys and outcome bounds verified')


if __name__=='__main__':
    run(*sys.argv[1:])
