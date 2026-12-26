#!/usr/bin/env python3
"""Bounded verifier for the locked S10 synthetic scoring table."""

import csv
import json
import math
from hashlib import sha256
from pathlib import Path
from statistics import median


ARMS = ("H", "D", "E")
TEST_CASES = ("repeat", "receiver", "earlier", "shuffle", "regular", "smooth", "noise")
POSITIVE = ("repeat", "receiver", "earlier")
NEGATIVE = ("shuffle", "regular", "smooth", "noise")
FIELDS = ("draw", "case", "arm", "peak", "baseline", "prominence", "threshold",
          "called", "length", "starts", "truth", "accurate", "iou")


BASE = Path(__file__).resolve().parent


def check(ok, message):
    if not ok:
        raise ValueError(message)


def iou(a, b):
    lo, hi = max(a[0], b[0]), min(a[1], b[1])
    inter = max(0, hi - lo)
    union = (a[1] - a[0]) + (b[1] - b[0]) - inter
    return inter / union


def main():
    table = BASE/'s10-table.csv'
    sealed = BASE/'s10-choices.json'
    ledger = json.loads((BASE/'s10-ledger.json').read_text())
    check(ledger['choices_sha256']==sha256(sealed.read_bytes()).hexdigest(), 'seal')
    check(ledger['table_sha256']==sha256(table.read_bytes()).hexdigest(), 'table')
    proposals = json.loads(sealed.read_text())
    with table.open(encoding='utf-8',newline='') as stream:
        reader = csv.DictReader(stream)
        check(reader.fieldnames==list(FIELDS), 'schema')
        rows = list(reader)
    expected = {(a,'shuffle',d) for a in ARMS for d in range(19)} | {
        (a,c,d) for a in ARMS for c in TEST_CASES for d in range(19,35)}
    check(len(rows)==len(proposals)==len(expected), 'size')
    by_key, truth = {}, {}
    for row, orig in zip(rows,proposals):
        a,c,d = row['arm'],row['case'],int(row['draw'])
        check((a,c,d)==(orig['arm'],orig['case'],orig['draw']), 'proposal identity')
        for k in ('peak','baseline','prominence','threshold','called','length'):
            check(float(row[k])==orig[k] and math.isfinite(orig[k]), k)
        check(orig['prominence']==orig['peak']-orig['baseline'], 'prominence')
        check(orig['prominence']>=0 and orig['called']==int(orig['prominence']>orig['threshold']),
              'declaration')
        starts = list(map(int,row['starts'].split()))
        length = int(row['length'])
        check(12<=length<=28 and len(starts)==4 and starts==orig['starts']
              and all(0<=s<=40-length for s in starts), 'intervals')
        if c in POSITIVE:
            raw = list(map(int,row['truth'].split()))
            check(len(raw)==8 and truth.setdefault(d,raw)==raw, 'truth alignment')
            spans = list(zip(raw[::2],raw[1::2]))
            check(all(0<x<y<40 and y-x in (19,21,23,25) for x,y in spans), 'reference')
            got = [(s,s+length) for s in starts]
            inside = sum(abs(x-y)<=2 and abs(u-v)<=2 for (x,u),(y,v) in zip(got,spans))
            overlap = median(iou(x,y) for x,y in zip(got,spans))
            check(int(row['accurate'])==inside*orig['called'], 'localization')
            check(math.isclose(float(row['iou']),overlap*orig['called'],abs_tol=1e-12), 'IoU')
        else:
            check(not any(row[k] for k in ('truth','accurate','iou')), 'negative labels')
        by_key[a,c,d] = row
    check(set(by_key)==expected, 'coverage')
    for a in ARMS:
        threshold=max(float(by_key[a,'shuffle',i]['prominence']) for i in range(19))
        check(all(float(r['threshold'])==threshold for r in rows if r['arm']==a), 'cutoff')
        def values(c,field):
            return [float(by_key[a,c,i][field]) for i in range(19,35)]
        counts={c:sum(values(c,'called')) for c in TEST_CASES}
        joint=sum(x and not y for x,y in zip(values('repeat','called'),values('shuffle','called')))
        loc={c:sum(n>=3 for n in values(c,'accurate')) for c in POSITIVE}
        med={c:median(values(c,'iou')) for c in POSITIVE}
        passed=(joint>=13 and max(counts[c] for c in NEGATIVE)<=2
                and min(counts[c] for c in POSITIVE)>=13
                and min(loc.values())>=12 and min(med.values())>=.70)
        want=dict(threshold=threshold,counts=counts,joint=joint,localized=loc,median_iou=med,
                  passed=passed)
        check(all(ledger['summary'][a][k]==v for k,v in want.items()), 'decision '+a)
    print('Verified all',len(rows),'rows, proposal seal, decisions, truth links and metrics')


if __name__=='__main__':
    main()
