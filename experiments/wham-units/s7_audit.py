"""Verify S7 composition and decisions from the direction table without reranking."""
import csv
import json
from math import isclose, isfinite
from statistics import median
from pathlib import Path
from itertools import product

BASE = Path(__file__).resolve().parent
GROUP = ('five', 'eight', 'jitter', 'hold', 'diffusion')
ALL = GROUP + ('iid', 'noise')
COLUMNS = ('rank','hit','reverse_rank','reverse_hit','level_rank','level_hit')
ARMS = 'HDP'


def check(valid, what):
    if not valid:
        raise ValueError(what)


def close(x, y):
    check(isclose(x,y,rel_tol=0.,abs_tol=1.e-12),'numeric mismatch')


def main():
    with (BASE/'s7-table.csv').open(encoding='utf8',newline='') as f:
        lines = list(csv.DictReader(f))
    index = {}
    for row in lines:
        j, q, l = (int(row[k]) for k in ('pair','query','library'))
        check({q,l}=={j+8,j+16},'improper pairing')
        key = (j,row['method'],row['family'],int(q>l))
        check(key not in index, 'duplicate direction')
        index[key] = {k:float(row[k]) for k in COLUMNS}
        check(all(isfinite(v) and 0<=v<=1 for v in index[key].values()),'invalid score')
    check(set(index)==set(product(range(8),ARMS,ALL,(0,1))), 'coverage')
    data = json.loads((BASE/'s7-ledger.json').read_text(encoding='utf8'))
    check(set(data['inputs'])=={f'{i}-{g}' for i in range(8,24) for g in ALL}, 'draw IDs')
    check(len({e[k] for e in data['inputs'].values() for k in ('other','original')})==224,
          'duplicate hashes')
    saved = data['summary']
    results = {}
    pairmeans = {}
    for arm in ARMS:
        out = saved['results'][arm]
        for g, k in product(ALL,COLUMNS):
            v = [(index[j,arm,g,0][k]+index[j,arm,g,1][k])/2 for j in range(8)]
            close(median(v),out['family'][g][k])
        order, high, noise = 0,0,0.
        for j in range(8):
            def avg(groups,k):
                return sum(index[j,arm,g,d][k] for g in groups for d in (0,1))/(2*len(groups))
            m = {k:avg(GROUP,k) for k in COLUMNS}
            pairmeans[arm,j] = m
            for k in COLUMNS:
                close(m[k],out['pairs'][j][k])
            random_hits = avg(('iid',),'hit')
            level = avg(('noise',),'rank')
            close(random_hits,out['pairs'][j]['iid_hit'])
            close(level,out['pairs'][j]['noise_rank'])
            noise += level/8
            a = min(m['rank']-.55, m['rank']-m['reverse_rank']-.05)
            b = m['hit']-max(random_hits,m['reverse_hit'])-.02
            check(abs(a)>1e-12 and abs(b)>1e-12,'strict threshold needs review')
            order += int(a>0)
            high += int(b>0)
        for k in COLUMNS:
            close(sum(pairmeans[arm,j][k] for j in range(8))/8,out['structured'][k])
        close(noise,out['noise_mean'])
        passes = order>=7 and .45<=noise<=.55
        results[arm] = dict(ordered=passes,close=passes and high>=7)
        check(order==out['votes'] and high==out['close_votes'],'wrong votes')
        check(all(out[k]==v for k,v in results[arm].items()), 'endpoint')
    wins = 0
    for j in range(8):
        all_higher = True
        for m,k in product('DP',('rank','hit')):
            a = pairmeans['H',j][k]-pairmeans[m,j][k]
            close(a,saved['differences'][m][j][k])
            all_higher &= a>0
        wins += int(all_higher)
    check(wins==saved['better'],'advantage count')
    for name in ('ordered','close'):
        expected = 'pass' if results['H'][name] else 'stop'
        if not results['P'][name]:
            expected = 'inconclusive'
        check(saved['decisions'][name]==expected,'reference decision')
    check(saved['decisions']['increment']==(results['P']['close'] and
          results['H']['close'] and wins>=7),'increment')
    print('S7 audit passed. 336 directions, eight disjoint pairs, 112 input identities.')


if __name__=='__main__':
    main()
