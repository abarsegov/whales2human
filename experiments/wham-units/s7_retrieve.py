"""S7. Paired receiver measurement on verified S6 simulation draws."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k] = '1'
from pathlib import Path
import json
import csv
import time
import sys
from statistics import mean, median
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import numpy as np
from threadpoolctl import threadpool_limits
from s6_collect import CACHE, LOCKS, band, direct, record, sha, NAMES, require
from s7_rank import evaluate

EXTRACTOR = '1aa5d539e52f4f46d936c98dfa28e116c4e8f314dc6971dd7903a1da4dab5229'
METHODS = ('H','D','P')
STRUCT = ('five','eight','hold','diffusion','jitter')
FIELDS = ('rank','hit','reverse_rank','reverse_hit','level_rank','level_hit')


def check_time(start):
    if time.monotonic()-start>900:
        raise TimeoutError('S7 time budget')


def read_and_replay(start):
    for name, expected in {**LOCKS, 's6_collect.py':EXTRACTOR}.items():
        require(sha((ROOT/name).read_text(encoding='utf8').encode())==expected, name)
    previous = json.loads((ROOT/'s6-ledger.json').read_text(encoding='utf8'))['inputs']
    index = json.loads((CACHE/'complete.json').read_text())
    saved = {(v['i'],v['name']):v for v in index if v['i']>=8}
    require(len(saved)==112, 'missing test draws')
    values, nuisance, hashes = {}, {}, {}
    for i in range(8,24):
        for name in NAMES:
            check_time(start)
            entry = saved[i,name]
            path = CACHE/f'{i:02d}-{name}.npz'
            require(entry==json.loads(path.with_suffix('.json').read_text()), 'stamp')
            require(entry['code']==EXTRACTOR and
                    sha(path.read_bytes())==entry['sha256']==previous[f'{i}-{name}'], 'cache')
            with np.load(path,allow_pickle=False) as data:
                values[i,name] = {k:data[k] for k in METHODS}
            # Only the receiver samples and the nuisance digest are used.
            r = record(name,i)
            require(nuisance.setdefault(i,r['matched_digest'])==r['matched_digest']
                    ==entry['matched'], 'draw mismatch')
            a,b = r['a'],r['b']
            original = np.stack([band(w) for w in np.concatenate((a[:4],b[4:]))])
            other = np.stack([band(w) for w in np.concatenate((b[:4],a[4:]))])
            require(sha(original.tobytes())==entry['input'], 'replay hash')
            require(np.array_equal(direct(original),values[i,name]['P']), 'power replay')
            values[i,name]['other'] = direct(other)
            for key,d in (('H',1280),('D',32),('P',2),('other',2)):
                x = values[i,name][key]
                require(x.shape==(8,40,d) and np.isfinite(x).all(), 'invalid array')
            hashes[f'{i}-{name}'] = dict(cache=entry['sha256'],original=entry['input'],
                                        other=sha(other.tobytes()))
    require(len(set(nuisance.values()))==16, 'duplicate draws')
    require(len({v[k] for v in hashes.values() for k in ('original','other')})==224,
            'duplicate input')
    print('checked 112 draws and opposite measurements',flush=True)
    return values, hashes


def retrieve(data,start):
    rows = []
    for j in range(8):
        i = 8+j
        for name in NAMES:
            for query,library in ((i,i+8),(i+8,i)):
                q = data[query,name]
                lib = data[library,name]
                for method in METHODS:
                    check_time(start)
                    out = evaluate(q[method][:4],lib[method][4:],q['other'][:4],lib['other'][4:])
                    row = dict(pair=j,query=query,library=library,family=name,method=method,
                               **out['shape'],level_rank=out['level']['rank'],level_hit=out['level']['hit'])
                    require(all(0<=row[k]<=1 for k in FIELDS),'invalid score')
                    rows.append(row)
        print('pair',j,'seconds',round(time.monotonic()-start,1),flush=True)
    return rows


def average(group):
    return {k:mean(x[k] for x in group) for k in FIELDS}


def summarize(rows):
    results, paired = {}, {}
    for method in METHODS:
        stats, pairs = {}, []
        for name in NAMES:
            values = []
            for j in range(8):
                group = [r for r in rows if r['method']==method and r['family']==name and r['pair']==j]
                require(len(group)==2, 'missing direction')
                value = average(group)
                paired[method,name,j] = value
                values.append(value)
            stats[name] = {k:median(x[k] for x in values) for k in FIELDS}
        for j in range(8):
            m = average([paired[method,name,j] for name in STRUCT])
            m['iid_hit'] = paired[method,'iid',j]['hit']
            m['noise_rank'] = paired[method,'noise',j]['rank']
            m['order'] = m['rank']>.55 and m['rank']-m['reverse_rank']>.05
            m['closeness'] = m['hit']-m['reverse_hit']>.02 and m['hit']-m['iid_hit']>.02
            pairs.append(m)
        noise = mean(v['noise_rank'] for v in pairs)
        votes = sum(x['order'] for x in pairs)
        close_votes = sum(x['closeness'] for x in pairs)
        ordered = votes>=7 and .45<=noise<=.55
        close = ordered and close_votes>=7
        results[method] = dict(family=stats,pairs=pairs,structured=average(pairs),
                               noise_mean=noise,votes=votes,close_votes=close_votes,
                               ordered=ordered,close=close)
    differences = {}
    for other in ('D','P'):
        differences[other] = [{f:a[f]-b[f] for f in ('rank','hit')} for a,b in
                              zip(results['H']['pairs'],results[other]['pairs'])]
    better = sum(all(differences[m][j][k]>0 for m in ('D','P') for k in ('rank','hit'))
                 for j in range(8))
    decisions = {}
    for gate in ('ordered','close'):
        decisions[gate] = ('inconclusive' if not results['P'][gate] else
                           ('pass' if results['H'][gate] else 'stop'))
    decisions['increment'] = (decisions['close']=='pass' and better>=7)
    return dict(results=results,differences=differences,better=better,decisions=decisions)


def main():
    start = time.monotonic()
    ledger = ROOT/'s7-ledger.json'
    table = ROOT/'s7-table.csv'
    require(not ledger.exists() and not table.exists(), 'existing results')
    data, hashes = read_and_replay(start)
    rows = retrieve(data,start)
    require(len(rows)==336,'row count')
    summary = summarize(rows)
    payload = json.dumps(dict(summary=summary,inputs=hashes,seconds=time.monotonic()-start),
                         indent=2,allow_nan=False)
    require(len(payload.encode())<90*2**20,'file budget')
    check_time(start)
    with ledger.open('x',encoding='utf8') as f:
        f.write(payload+'\n')
    with table.open('x',encoding='utf8',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print('S7 complete,',len(rows),'direction scores')


if __name__=='__main__':
    with threadpool_limits(limits=1), np.errstate(invalid='raise',divide='raise',over='raise'):
        main()
