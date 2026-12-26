"""Audit blinded grouping and masking from private aggregate result directories."""
import json
import math
from pathlib import Path
import sys
from statistics import mean, median


def read(name):
    return json.loads((root/(name+'.json')).read_text())


def check(a, b):
    assert math.isclose(a,b,abs_tol=1e-10)


def clustering(row, detail=False):
    folds = row['folds']
    assert len(folds)==10 and len({f['unit'] for f in folds})==10 and sum(f['n'] for f in folds)==82
    check(mean(f['transfer'] for f in folds),row['primary'])
    check(mean(f['stability'] for f in folds if f['stability'] is not None),row['stability'])
    if detail:
        print('unit n distance k transfer stability matched cue test_counts training_counts training_unit_counts')
        for f in folds:
            print(f['unit'],f['n'],*f['choice'],round(f['transfer'],6),
                  None if f['stability'] is None else round(f['stability'],6),
                  round(f['matched'],6),round(f['cue'],6),f['held_sizes'],f['train_sizes'],f['train_support'])
        for k in ('primary','stability','min_delete','recurring_omitted_primary'):
            print(k,round(row[k],7))
        print('comparisons',sum(f['comparable'] for f in folds),sum(f['possible'] for f in folds))
        print('gates', sorted(row['gates'].items()))


def masking(row, detail=False):
    for mode in ('interpolation','forecast'):
        m=row[mode]
        for d in m['days']:
            rows=[r for r in m['files'] if r['day']==d['day']]
            n=sum(r['bins'] for r in rows)
            assert n==d['bins'] and n%16==0 and sum(r['hits'] for r in rows)==d['hits']
            loss=[sum(r['bins']*r['loss'][j] for r in rows)/n for j in range(3)]
            for u,v in zip(loss,d['loss_own_baseline_augmented']):
                check(u,v)
            check(loss[1]-loss[2],d['gain'])
            if detail:
                print(mode, d['day'], 'files',len(rows),'masks',n//16,'bins',n,'hits',d['hits'],
                      'own pooled augmented gain', *(f'{x:.9f}' for x in (*loss,d['gain'])))
        check(mean(d['gain'] for d in m['days']),m['gain'])
        if detail:
            print(mode,'mean',f"{m['gain']:+.9f}")
    check(row['primary'],row['interpolation']['gain'])
    if detail:
        omit=read('mi_robustness')
        print('gates',sorted(omit['gates'].items()))
        print('deletions file and refit interpolation gain')
        for r in omit['file_deletions_refitted']:
            print(r['file'], None if r['primary'] is None else round(r['primary'],9))


def controls(kind):
    values=[]
    hashes=set()
    for lab,n,seed in [('negative',19,401),('positive',10,501)]:
        vals=[]
        passes=0
        for j in range(n):
            i=seed+j+(200 if kind=='mi' else 0)
            row=read(f'cl-{i}' if kind=='cl' else f'mi_{lab}_{i}')
            hashes.add(row['script_sha256'])
            assert row['seed']==i
            (clustering if kind=='cl' else masking)(row)
            v=row['primary']
            vals.append(v)
            if kind=='cl':
                passes+=int(all(row['gates'].values()))
                print(lab,i,f"{v:+.8f}",'stability',round(row['stability'],6),
                      'failed',','.join(sorted(k for k,b in row['gates'].items() if not b)) or '-')
            else:
                print(lab,i,f"{v:+.9f}",f"forecast {row['forecast']['gain']:+.9f}")
        print(lab,'min median max',*(f'{x:+.9f}' for x in [min(vals),median(vals),max(vals)]))
        if kind=='cl':
            print(lab,'all structural checks',passes)
        values.append(vals)
    neg,pos=values
    above=sum(x>max(neg) for x in pos)
    assert len(hashes)==1
    print('above largest negative',above,'sensitive',above>=8 and median(pos)>max(neg))
    return neg


if __name__=='__main__':
    kind,stage,folder=sys.argv[1:]
    root=Path(folder)
    if stage=='controls':
        controls(kind)
    else:
        record=read('cl-real' if kind=='cl' else 'mi_real')
        (clustering if kind=='cl' else masking)(record,True)
        neg=[read(f'cl-{i+401}' if kind=='cl' else f'mi_negative_{i+601}')['primary'] for i in range(19)]
        rank=(1+sum(x>=record['primary'] for x in neg))/20
        print('rank',rank,'three-family',min(1.,rank*3))
