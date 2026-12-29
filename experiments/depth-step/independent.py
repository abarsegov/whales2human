"""Independent FL30 reconstruction. Run from the repository root.

Only the immutable input manifest and tables are used. --keys-only never fits.
"""
import argparse
import csv
import gzip
import hashlib
import io
import json
import math
import subprocess
from collections import defaultdict
from pathlib import Path

TREE = '5fe5c07a9e9255d59b8215a760015a361a9e8531'
BASE = 'experiments/whale-minutes/'
RECORDERS = ('BLE2017-501', 'BLE2018-384', 'BLE2018-508', 'BLE2019-705')


def read_inputs(manifest):
    tables = {}
    entries = [line.split() for line in Path(manifest).read_text().splitlines() if line.strip()]
    if len(entries) != 14:
        raise ValueError('Expected exactly 14 inputs')
    for expected, path in entries:
        data = subprocess.check_output(['git', 'show', TREE + ':' + path])
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError('SHA256 mismatch: ' + path)
        if path.endswith('.gz'):
            data = gzip.decompress(data)
        tables[path.removeprefix(BASE)] = list(csv.DictReader(io.StringIO(data.decode('utf-8'))))
    return tables


def num(row, name):
    value = row.get(name, '')
    return float(value) if value else None


def valid(row):
    return row is not None and float(row['clicks']) >= 15 and all(
        num(row, field) is not None for field in ('bearing', 'height', 'interval', 'loud'))


def separated(left, right):
    b1, h1, b2, h2 = [math.radians(float(row[field])) for row, field in
                        ((left, 'bearing'), (left, 'height'), (right, 'bearing'), (right, 'height'))]
    dot = math.sin(h1)*math.sin(h2) + math.cos(h1)*math.cos(h2)*math.cos(b1-b2)
    return dot <= math.cos(math.radians(15))


def build(tables):
    kinds = {(r['recorder'], r['day']): r['kind'] for r in tables['days.csv']}
    issues = []
    for rec in RECORDERS:
        recordings = {r['recording']: r for r in tables['recordings/'+rec+'.csv.gz']
                      if float(r['fit'] or 0) >= 70 and kinds.get((rec, r['recording'][:8]), 'other') != 'other'}
        tracks = {(r['recording'], int(r['whale'])): r for r in tables['whales/'+rec+'.csv.gz']
                  if float(r['steady'] or 0) >= 60 and 0.5 <= float(r['uneven'] or 0) < 10}
        minutes = {}
        by_time = defaultdict(list)
        for r in tables['minutes/'+rec+'.csv.gz']:
            file, whale, minute = r['recording'], int(r['whale']), int(r['minute'])
            key = (file, whale, minute)
            if key in minutes:
                raise ValueError('Duplicate minute')
            minutes[key] = r
            if file in recordings and (file, whale) in tracks and valid(r):
                t = 60*(minute+1)
                if float(tracks[file, whale]['first'])+150 <= t:
                    by_time[file, minute].append(whale)
        for (file, m), whales in sorted(by_time.items()):
            t = 60*(m+1)
            if m < 1 or t+60 > float(recordings[file]['seconds']):
                continue
            for b in sorted(whales):
                now = minutes[file, b, m]
                prev = minutes.get((file, b, m-1))
                if not valid(prev):
                    continue
                peers = tuple(sorted(a for a in whales if a != b
                                     and num(minutes[file, a, m], 'depth') is not None
                                     and separated(now, minutes[file, a, m])))
                if not peers:
                    continue
                a = sum(float(minutes[file, p, m]['depth']) for p in peers)/len(peers)
                depth = num(now, 'depth')
                future = minutes.get((file, b, m+1), {})
                target = num(future, 'depth')
                own = None
                if depth is not None:
                    previous = num(prev, 'depth')
                    sec = int(file[9:11])*3600+int(file[11:13])*60+int(file[13:15])+t
                    own = [depth, depth-previous if previous is not None else 0,
                           int(previous is None)]
                    own += [float(row[f]) for row in (prev, now)
                            for f in ('interval', 'clicks', 'loud', 'height')]
                    own += [len(peers), math.sin(2*math.pi*sec/86400), math.cos(2*math.pi*sec/86400)]
                issues.append(dict(rec=rec, file=file, m=m, b=b, peers=peers, a=a,
                                   depth=depth, target=target, own=own,
                                   train=int(file[:4]) <= 2018, lag=None))
    issues.sort(key=lambda r: (r['rec'], r['file'], r['m'], r['b']))
    history = defaultdict(list)
    for r in issues:
        prior = history[r['rec'], r['file'], r['b'], r['peers']]
        for p in reversed(prior):
            if p['m'] <= r['m']-2:
                r['lag'] = p['a']
                break
        prior.append(r)
    return issues


def keyhash(rows):
    text = ''.join(f"{r['rec']}|{r['file']}|{r['m']}|{r['b']}|" +
                   ','.join(map(str,r['peers']))+'\n' for r in
                   sorted(rows, key=lambda r:(r['rec'],r['file'],r['m'],r['b'])))
    return hashlib.sha256(text.encode()).hexdigest()


def summarize(issues):
    for training, label in ((True,'train'),(False,'later')):
        rows = [r for r in issues if r['train'] == training]
        observed = [r for r in rows if r['target'] is not None]
        current = [r for r in rows if r['depth'] is not None]
        scored = [r for r in current if r['target'] is not None]
        print(json.dumps(dict(split=label, parent=len(rows), parent_observed=len(observed),
                              current=len(current), scored_current=len(scored),
                              current_missing_outcome=len(current)-len(scored),
                              lag_scored=sum(r['lag'] is not None for r in scored),
                              parent_keys_sha256=keyhash(rows), scored_current_keys_sha256=keyhash(scored))))


def score(issues):
    import numpy as np
    rows = [r for r in issues if r['depth'] is not None and r['target'] is not None]
    train = [r for r in rows if r['train']]
    later = [r for r in rows if not r['train']]

    def weights(rr):
        counts = defaultdict(int)
        for r in rr:
            counts[r['rec'],r['file']] += 1
        return np.array([1/counts[r['rec'],r['file']] for r in rr])

    def design(rr, full, lag=False):
        return np.asarray([r['own'] + ([r['lag'] if lag else r['a']] if full else []) for r in rr])

    y = np.array([r['target']-r['depth'] for r in train])
    w = weights(train)
    predictions = {}
    for full, name in ((False,'O'),(True,'F')):
        x = design(train, full)
        mean = np.average(x,axis=0,weights=w)
        sd = np.sqrt(np.average((x-mean)**2,axis=0,weights=w))
        keep = sd > 0
        def transform(z):
            return np.column_stack([np.ones(len(z)), ((z-mean)[:,keep]/sd[keep])])
        z = transform(x)
        coef, residuals, rank, singular = np.linalg.lstsq(z*np.sqrt(w[:,None]),y*np.sqrt(w),rcond=None)
        if rank != z.shape[1]:
            raise ValueError('Rank loss in '+name)
        predictions[name] = transform(design(later, full)) @ coef
        if full:
            lag_rows = [r for r in later if r['lag'] is not None]
            lag_prediction = transform(design(lag_rows,True,True)) @ coef
            slope = coef[-1]/sd[-1] if keep[-1] else 0
            print(json.dumps(dict(A_coefficient=float(slope))))
    target = np.array([r['target']-r['depth'] for r in later])
    predictions['repeat'] = np.zeros(len(later))
    mse = {k:float(np.average((p-target)**2,weights=weights(later))) for k,p in predictions.items()}
    print(json.dumps(dict(primary_S=1-mse['F']/mse['O'],RMSE={k:math.sqrt(v) for k,v in mse.items()})))
    mask = np.array([r['lag'] is not None for r in later])
    lag_losses = {k:float(np.average((p[mask]-target[mask])**2,weights=weights(lag_rows))) for k,p in predictions.items()}
    lag_losses['earlier'] = float(np.average((lag_prediction-target[mask])**2,weights=weights(lag_rows)))
    print(json.dumps(dict(lag_n=len(lag_rows),lag_advantage=1-lag_losses['F']/lag_losses['earlier'],
                          lag_RMSE={k:math.sqrt(v) for k,v in lag_losses.items()})))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--manifest',default='experiments/depth-step/inputs.txt')
    parser.add_argument('--keys-only',action='store_true')
    args = parser.parse_args()
    issues = build(read_inputs(args.manifest))
    summarize(issues)
    if not args.keys_only:
        score(issues)


if __name__ == '__main__':
    main()
