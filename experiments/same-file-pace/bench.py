"""Rebuild the original benchmark from pinned Git files and find the simultaneous candidate."""
from collections import defaultdict
from contextlib import redirect_stdout
from datetime import datetime,timezone
from decimal import Decimal as D
from hashlib import sha1,sha256
from pathlib import Path
from types import ModuleType
import csv,gzip,io,math,subprocess,tempfile

import numpy as np

BASE = '78a081996c67239df27178f3bed317eab64bed8d'
DIR = 'experiments/next-train-pace/'
TABLE = 'experiments/pace-hours-canada/clear-trains.csv.gz'


def git(path,pin):
    data = subprocess.check_output(['git','show',BASE+':'+path],cwd=Path(__file__).resolve().parents[2])
    assert sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==pin
    return data


def read():
    data = git(TABLE,'c08ba71d87b7ab509b2a9b8bc376e93474f63942')
    assert sha256(data).hexdigest()=='a0cbb036d43407d423218cb950f0feb8206fab4b03dd94fc28235656ee8a4fee'
    code = git(DIR+'score.py','ee385d23ac2e03e72c4d7c5bfdaae41f487d5779')
    checks = git(DIR+'inputs.sha256','bd2fdb156cc9cdbe16dde83aa19c9c0533bfc601')
    p = ModuleType('parent')
    with tempfile.TemporaryDirectory() as d:
        for leaf,buf in [(TABLE,data),(DIR+'inputs.sha256',checks)]:
            path = Path(d)/leaf
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(buf)
        p.__file__ = str(Path(d)/DIR/'score.py')
        exec(compile(code,'score.py','exec'),p.__dict__)
        with redirect_stdout(io.StringIO()):
            roster = p.issues()
    raw = {i:r for i,r in enumerate(csv.DictReader(io.StringIO(gzip.decompress(data).decode())),1)}
    assert len(raw)==19788
    return raw,p,roster


def alternate(rows,scored,col):
    x = np.array([r['x'][col] for r in rows],float)
    y = np.array([r['y'] for r in rows])
    z = np.array([r['x'][col] for r in scored],float)
    # Independent raw-scale regression with one row per feature for ridge.
    # Remove constant features rather than estimate unidentified slopes.
    take = np.ptp(x,axis=0)>0
    x,z = x[:,take],z[:,take]
    n,k = x.shape
    aug = np.column_stack([np.ones(n),x])
    penalty = np.diag(np.r_[0.,np.sqrt(.05*n)*x.std(axis=0)])
    beta = np.linalg.lstsq(np.vstack([aug,penalty]),np.r_[y,np.zeros(k+1)],rcond=None)[0]
    return beta[0]+z@beta[1:]


def fits(p,roster):
    train = [r for r in roster['fit'] if r['B']]
    test = roster['test']
    scored = [r for r in test if r['B']]
    assert (len(roster['fit']),len(train),len(test),len(scored),len({r['B'] for r in scored}))==(4825,2003,8424,4139,2801)
    assert len({r['station'] for r in test})==8
    models = [p.fit(train,j) for j in range(4)]
    losses = []
    for j,(name,(base,beta)) in enumerate(zip(p.NAMES,models)):
        for r in test:
            r[name] = base+p.dot(r['x'][j],beta)
        yhat = np.array([r[name] for r in scored])
        np.testing.assert_allclose(yhat,alternate(train,scored,j),rtol=0,atol=1e-10)
        error = yhat-np.array([r['y'] for r in scored])
        losses.append(float(error@error))
    gains = [100*(1-losses[j+1]/losses[j]) for j in [0,2]]
    assert [round(g,2) for g in gains]==[5.72,4.21]
    print('fit n, test issued, measured, unique B, H-P and R-Q percent',len(train),len(test),len(scored),
          len({r['B'] for r in scored}),*(f'{v:.6f}' for v in gains))
    print('four independent regressions agree within 1e-10 log seconds')
    return models[3]


def eligible(x,y):
    return (abs(D(x['spacing'])-D(y['spacing']))>=1 and
            min(D(x['end']),D(y['end']))-max(D(x['start']),D(y['start']))>=5)


def choose(items,raw):
    ordered = sorted(items,key=lambda k:(D(raw[k]['start']),k))
    a = ordered[0]
    c = next((j for j in ordered[1:] if eligible(raw[a],raw[j])),None)
    # Alternate construction uses integer microseconds and latest start.
    x = raw[a]
    candidates = [(D(raw[j]['start']),j) for j in items if j!=a and
                  abs(int(raw[j]['spacing'].replace('.',''))-int(x['spacing'].replace('.','')))>=1000 and
                  D(raw[j]['start'])+5<=D(x['end']) and D(raw[j]['end'])-D(raw[j]['start'])>=5]
    assert c==min(candidates,default=(None,None))[1]
    return a,c


def align(raw,roster,model):
    files = defaultdict(list)
    for i,x in raw.items():
        files[x['recorder'],x['file']].append(i)
    times = defaultdict(dict)
    chosen = {}
    for (rec,file),items in files.items():
        a,c = choose(items,raw)
        stamp = datetime.strptime(file.split('.')[-2],'%Y%m%dT%H%M%SZ').replace(tzinfo=timezone.utc)
        t = int(stamp.timestamp())-1420070400
        assert t not in times[rec]
        if stamp.year==2016 and stamp.month==7 or t%86400+64>86400:
            continue
        times[rec][t] = a
        chosen[a] = c
    base,beta = model
    rows = roster['test']
    for part in ('fit','test'):
        for r in roster[part]:
            a = r['A']
            index = times[r['rec']]
            t = r['issue']-64
            assert index[t]==a and r['file']==raw[a]['file']
            assert D(raw[a]['spacing'])*1000==r['pulse_us']
            b = min(((u,j) for u,j in index.items() if 1800<=u-t<11160 and
                     abs(D(raw[j]['spacing'])-D(raw[a]['spacing']))>=1),default=(None,None))[1]
            assert b==r['B']
            c = r['C'] = chosen[a]
            if part!='test' or not c:
                continue
            assert raw[c]['file']==raw[a]['file'] and raw[c]['recorder']==r['rec']
            z = math.log(float(raw[c]['pace']))
            r['QC'] = base+math.fsum(v*w for v,w in zip(beta,[*r['x'][3][:-1],z],strict=True))
            change = beta[-1]*(z-r['log_pace'])
            assert abs(r['QC']-r['Q']-change)<1e-12
            r['blend'] = (r['QC']+r['Q'])/2
            if b:
                r['separate'] = abs(D(raw[b]['spacing'])-D(raw[c]['spacing']))>=1
                r['peaks'] = r['strong'] and D(raw[c]['peak'])>=2*D(raw[c]['second'])
                r['contrast'] = change*(2*(r['Q']-r['y'])+change)
    print('all original target IDs checked, all C choices agree')
    print('test issued with C, measured with C, absent B with C, A end above 64',
          sum(bool(r['C']) for r in rows),sum(bool(r['C'] and r['B']) for r in rows),
          sum(bool(r['C'] and not r['B']) for r in rows),sum(D(raw[r['A']]['end'])>64 for r in rows))
    cases = [r for r in rows if r['C'] and r['B']]
    for r in cases:
        for key in ('A','C'):
            r[key+'late'] = D(raw[r[key]]['end'])>64
    print('printed late A and C among matched',*(sum(r[k+'late'] for r in cases) for k in ('A','C')))
    return cases


def cases():
    raw,p,roster = read()
    model = fits(p,roster)
    return align(raw,roster,model)
