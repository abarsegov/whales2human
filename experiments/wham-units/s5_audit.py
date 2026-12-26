"""Recompute the S5 decision from saved held-out results without a refit."""
import csv
import json
from pathlib import Path
from statistics import median
from math import isclose

ROOT = Path(__file__).resolve().parent
F = ('switched', 'smooth', 'randomized')
VIEWS = ('same_three', 'earlier', 'receiver', 'added')


def check(ok, name):
    if not ok:
        raise ValueError(name)


def audit():
    data = json.loads((ROOT/'s5-ledger.json').read_text())
    check(tuple(data['families']) == F and len(data['sha256']) == 192, 'input count')
    folds = data['folds']
    check(len(folds)==4, 'fold count')
    for j, item in enumerate(folds):
        check(item['fold']==j and sorted(item['hold'])==list(range(j,16,4)), 'test split')
        check(sorted(item['training'])==[i for i in range(16) if i%4!=j], 'train split')
    results, rows = {}, []
    for method, record in data['projections'].items():
        cm = [[0]*4 for _ in F]
        exact = 0
        group = []
        check([v['i'] for v in record['rows']]==list(range(16)), 'component order')
        for r in record['rows']:
            i = r['i']
            item = dict(method=method, component=i, fold=i%4)
            for f, name in enumerate(F):
                s, curvature = r['S'][f], r['R'][f]
                if s is None:
                    decision = None
                elif s<=.10:
                    decision = 2
                else:
                    decision = 1 if curvature>=.125 else 0
                check(decision==r['pred'][f], 'rule')
                cm[f][decision if decision is not None else 3] += 1
                item['pred_'+name] = decision if decision is not None else '-'
            exact += int(r['pred']==[0,1,2])
            for f, name in enumerate(F):
                item['auc_'+name] = r['auc']['clean'][f]
            for view in VIEWS:
                item['delta_'+view] = r['auc'][view][0]-r['auc'][view][1]
            for f, name in enumerate(F):
                value = None
                if method.endswith(('_decode','_shift')):
                    k = int(method.endswith('_shift'))
                    value = data['reconstruction'][method[0]]['gains'][i][f][k]
                item['gain_'+name] = value
            group.append(item)
        s = record['summary']
        check(cm==s['confusion'] and exact==s['triplets'], 'confusion')
        wins = sum(x['auc_switched']>max(.5,x['auc_smooth'],x['auc_randomized']) for x in group)
        check(wins==s['change']['clean']['wins'], 'wins')
        for f, name in enumerate(F):
            check(isclose(median(x['auc_'+name] for x in group),s['change']['clean']['auc'][f]), 'auc')
        diff = {v:median(x['delta_'+v] for x in group) for v in VIEWS}
        for v in VIEWS:
            check(isclose(diff[v],s['change'][v]['delta']), 'pairing')
        results[method] = dict(classification=min(cm[k][k] for k in range(3))>=13,
                               selectivity=wins>=13,
                               localization=median(x['auc_switched'] for x in group)>=.70,
                               robustness=min(diff[v] for v in VIEWS[1:])>0)
        rows.extend(group)
    for arm in ('H','D'):
        rec = data['reconstruction'][arm]
        counts = [sum(g[f][0]>.10 and g[f][0]>g[f][1] for g in rec['gains']) for f in range(3)]
        check(counts==rec['wins'] and (min(counts[:2])>=13)==rec['accessible'], 'reconstruction')
        for f in range(3):
            for k in range(2):
                check(isclose(median(g[f][k] for g in rec['gains']), rec['median'][f][k]), 'gain')
        for test, ctrl in (('time','perm'),('decode','shift')):
            a,b = arm+'_'+test,arm+'_'+ctrl
            decision = data['decisions'][a]
            check(decision['criteria']==results[a] and decision['control']==results[b], 'criteria')
            check(decision['passed']==(all(results[a].values()) and not all(results[b].values())),
                  'decision')
    check(len(rows)==144 and all(results['spectral'].values()), 'positive control')
    return rows


if __name__=='__main__':
    rows = audit()
    with (ROOT/'s5-table.csv').open('w', encoding='utf8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k:format(v,'.10g') if type(v) is float else v for k,v in row.items()})
    print('S5 ledger arithmetic verified,',len(rows),'rows')
