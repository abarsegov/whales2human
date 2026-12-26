"""Fixed S6 inference and scoring. No audio access and no parameter search."""
from pathlib import Path
import sys
import json
import hashlib
import csv
from collections import Counter
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s5_probe import temporal, regularize, require
from s6_source import NAMES
from unit_controls import component
from threadpoolctl import threadpool_limits
import numpy as np
from scipy import linalg
from sklearn.metrics import adjusted_rand_score

CACHE = ROOT/'s6_cache'
MODELS = ('H_time','D_time','H_decode','D_decode','direct')
EXACT = {'five':5,'eight':8}
TARGET = dict(five='5',eight='8',hold='hold',jitter='hold',diffusion='diffusion',
              iid='none',noise='none')
DYNAMIC = dict(five='jump',eight='jump',hold='jump',jitter='jump',
               diffusion='diffusion',iid='none',noise='none')
LOCK = {'s6_collect.py':'1aa5d539e52f4f46d936c98dfa28e116c4e8f314dc6971dd7903a1da4dab5229',
        's6_source.py':'a5b13002117e3aebb737710f887de55c51f63e7177a3eb59735ac87f59a26f95',
        's5_probe.py':'ec56f75c5603396a18dfdfd8eaf9239fc9fddbb3f31535a7e86129c8c2dac2c7',
        'unit_controls.py':'ee0ebf7bb9759ae1e60fff1f6f47ab314eded5193a540dc5723ed5a7c28591be'}


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def verify():
    for name, digest in LOCK.items():
        require(sha((ROOT/name).read_text(encoding='utf8').encode())==digest, name)
    entries = json.loads((CACHE/'complete.json').read_text(encoding='utf8'))
    expected = [(i,n) for i in range(24) for n in (('hold',) if i<8 else NAMES)]
    require([(r['i'],r['name']) for r in entries]==expected, 'incomplete study')
    matches, hashes = {}, {}
    for r in entries:
        i, name = r['i'], r['name']
        file = CACHE/f'{i:02d}-{name}.npz'
        require(r==json.loads(file.with_suffix('.json').read_text()), 'stamp')
        require(r['code']==LOCK['s6_collect.py'], 'version')
        require(matches.setdefault(i,r['matched'])==r['matched'], 'unmatched')
        require(sha(file.read_bytes())==r['sha256'], 'damaged cache')
        hashes[i,name]=r['sha256']
    require(len(set(matches.values()))==24, 'duplicate draws')
    require(len({r['input'] for r in entries})==120, 'duplicate waveform')
    return hashes


def inputs(i,name):
    with np.load(CACHE/f'{i:02d}-{name}.npz',allow_pickle=False) as data:
        out = {k:data[k].astype(np.float64) for k in ('H','D','P')}
    for k,d in [('H',1280),('D',32),('P',2)]:
        require(out[k].shape==(8,40,d) and np.isfinite(out[k]).all(), k)
    return out


def calibrate():
    records = [inputs(i,'hold') for i in range(8)]
    y = np.concatenate([r['P'] for r in records]).reshape(-1,2)
    ym = y.mean(0)
    models, summary = {}, {}
    for arm in ('H','D'):
        windows = np.concatenate([r[arm] for r in records])
        x = windows.reshape(-1,windows.shape[-1])
        xm = x.mean(0)
        x = x-xm
        gram = x.T@x/len(x)
        beta = linalg.solve(regularize(gram), x.T@(y-ym)/len(x), assume_a='pos')
        centered = windows-windows.mean(1,keepdims=True)
        rows = centered.reshape(-1,centered.shape[-1])
        weights, eigen = temporal(centered, rows.T@rows/len(rows))
        models[arm] = (xm, weights, beta, ym)
        summary[arm] = dict(eigen=eigen, examples=len(x),
                            digest=sha(b''.join(v.tobytes() for v in models[arm])))
    return models, summary


def project(values, models):
    out = {'direct':values['P']}
    for arm,(xm,w,beta,ym) in models.items():
        x = values[arm]-xm
        out[arm+'_time'] = x@w
        out[arm+'_decode'] = x@beta+ym
    return out


def predict(x):
    require(x.shape==(8,40,2) and np.isfinite(x).all(), 'bad projection')
    z = x[:,:,0] + 1j*x[:,:,1]
    norms = np.abs(z)
    if norms.min()<=1e-12:
        return dict(c=None,d=None,products=[],dynamic='abstain',call='abstain'), None
    z = z/norms
    step = z[:,1:]*np.conj(z[:,:-1])
    c = float(step.real.mean())
    d = float((step**2).real.mean())
    dynamics = 'none' if c<=.35 else ('diffusion' if d<=(c+c**4)/2 else 'jump')
    products = []
    for k in range(3,13):
        a,b = (z**k).reshape(2,-1).mean(axis=1)
        products.append(float((a*b.conjugate()).real))
    require(np.isfinite([c,d,*products]).all(), 'nonfinite statistic')
    call, labels = dynamics, None
    if dynamics=='jump':
        call = 'hold'
        for k, similarity in enumerate(products,3):
            if similarity>.16:
                phase = np.angle((z**k).mean())/k
                labels = np.floor((np.angle(z)-phase)*k/(2*np.pi)+.5).astype(int)%k
                call = str(k)
                break
    return dict(c=c,d=d,products=products,dynamic=dynamics,call=call), labels


def freeze_predictions(models):
    reports = []
    for i in range(8,24):
        for name in NAMES:
            vectors = project(inputs(i,name),models)
            for method in MODELS:
                pred, labels = predict(vectors[method])
                reports.append((i,name,method,pred,labels))
    return reports

def score_all(reports, hashes):
    truth = {}
    for i in range(8,24):
        for name,k in EXACT.items():
            file = CACHE/f'{i:02d}-{name}.npz'
            require(sha(file.read_bytes())==hashes[i,name], 'truth file changed')
            with np.load(file,allow_pickle=False) as data:
                ids = data['truth']
            require(ids.shape==(8,40) and ids.dtype.kind in 'iu'
                    and ids.min()>=0 and ids.max()<k, 'invalid truth')
            truth[i,name] = ids
    rows = []
    for i,name,method,pred,labels in reports:
        row = dict(i=i,family=name,method=method,**pred)
        row.update(dynamics_ok=pred['dynamic']==DYNAMIC[name], call_ok=pred['call']==TARGET[name],
                   ari=None, f1=None)
        if name in EXACT:
            row.update(ari=0.,f1=0.)
            if row['call_ok']:
                ids = truth[i,name]
                row.update(ari=float(adjusted_rand_score(ids.ravel(),labels.ravel())),
                           f1=float(component(labels,ids)['f1']))
        rows.append(row)
    return rows


def summarize(rows):
    decision = {}
    for method in MODELS:
        families = {}
        for name in NAMES:
            group = [r for r in rows if r['method']==method and r['family']==name]
            require([r['i'] for r in group]==list(range(8,24)), 'incomplete')
            def med(key):
                values = [r[key] for r in group if r[key] is not None]
                return float(np.median(values)) if values else None
            families[name] = dict(calls=dict(Counter(r['call'] for r in group)),
                                  dynamics=sum(r['dynamics_ok'] for r in group),
                                  correct=sum(r['call_ok'] for r in group),
                                  c=med('c'),d=med('d'),ari=med('ari'),f1=med('f1'))
        dynamics = all(v['dynamics']>=13 for v in families.values())
        count = all(v['correct']>=13 for name,v in families.items() if name!='jitter')
        recovery = all(families[n]['ari']>=.5 and families[n]['f1']>=.6 for n in EXACT)
        recurrence = count and recovery
        distinction = recurrence and families['jitter']['correct']>=13
        decision[method] = dict(families=families,dynamics=dynamics,
                                recurrence=recurrence,exact=distinction)
    return decision


def export(rows, path):
    with path.open('x',encoding='utf8',newline='') as file:
        writer=csv.writer(file,lineterminator='\n')
        writer.writerow(['draw','family','method','c','d','dynamics','call','ari','f1',
                         *[f'product{k}' for k in range(3,13)]])
        def num(x):
            return format(x,'.12g') if x is not None else ''
        for r in rows:
            products = r['products'] or [None]*10
            writer.writerow([r['i'],r['family'],r['method'],num(r['c']),num(r['d']),
                             r['dynamic'],r['call'],num(r['ari']),num(r['f1']),
                             *map(num,products)])


def main():
    ledger = ROOT/'s6-ledger.json'
    table = ROOT/'s6-table.csv'
    require(not ledger.exists() and not table.exists(), 'existing run')
    hashes = verify()
    models, fit_info = calibrate()
    frozen = freeze_predictions(models)
    rows = score_all(frozen, hashes)
    result = dict(calibration=fit_info,summary=summarize(rows),rows=rows,
                  inputs={f'{i}-{name}':v for (i,name),v in hashes.items()})
    payload = json.dumps(result,allow_nan=False,indent=2)
    with ledger.open('x', encoding='utf8') as file:
        file.write(payload+'\n')
    export(rows,table)
    print('Verified',len(hashes),'inputs. Scored',len(rows),'held-out method records.')


if __name__=='__main__':
    with threadpool_limits(limits=2), np.errstate(invalid='raise',divide='raise',over='raise'):
        main()
