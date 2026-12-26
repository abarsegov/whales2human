"""Replay generator coordinates after proposal lock and evaluate all S24 gates."""
import csv
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s24_search import ARMS,CASES,CACHE,PICKS,LIMITS,STAMP,permutation
from s22_fit import sha,code
from s22_score import save_csv
from s24_source import _rng

TABLE = ROOT/'s24-table.csv'
SUMMARY = ROOT/'s24-summary.csv'
LEDGER = ROOT/'s24-ledger.json'
METHODS = ('pair','triple')
VIEWS = ('A','B','E')
TEST = range(24,48)


def decisions():
    lock = json.loads(STAMP.read_text())
    assert sha(PICKS)==lock['picks'] and sha(LIMITS)==lock['limits']
    assert code(ROOT/'s24_search.py')==lock['code']
    limits = json.loads(LIMITS.read_text())
    with PICKS.open(newline='') as f:
        wins = list(csv.DictReader(f))
    assert len(wins)==2304
    pt,ps = permutation(0),permutation(1)
    assert sorted(pt)==sorted(ps)==list(range(24))
    truth={}
    for i in TEST:
        g=_rng(i,0)
        length=int(g.integers(16,25))
        start=list(map(int,g.integers(1,40-length,3)))
        truth[i]=[(p,p+length) for p in start]
    rows=[]
    for w in wins:
        a,m,c,i=w['arm'],w['method'],w['condition'],int(w['draw'])
        if c=='Cal':
            continue
        target=int(pt[int(w['j'])])+24
        support=int(ps[int(w['k'])])+24 if m=='triple' else ''
        call=int(int(w['score'])>limits[a][m])
        row=dict(arm=a,condition=c,method=m,draw=i,target=target,support=support,call=call,
                 target_ok='',qt_local='',identity='',local='',detected='')
        if c in (*VIEWS,'Missing'):
            n=int(w['n'])
            positions=[int(w[k]) for k in ('q','t','s') if w[k]!='']
            matches=[max(abs(pos-first),abs(pos+n-last))<=2
                     for pos,(first,last) in zip(positions,truth[i])]
            row['target_ok']=int(target==i)
            row['qt_local']=int(target==i and all(matches[:2]))
            if c!='Missing' or m=='pair':
                same=target==i and (m=='pair' or support==i)
                row['identity']=int(same)
                row['local']=int(same and all(matches))
                row['detected']=row['local']*call
        rows.append(row)
    assert len(rows)==2016
    return rows


def totals(rows):
    idx={(r['arm'],r['method'],r['condition'],r['draw']):r for r in rows}
    assert len(idx)==2016
    out=[]
    for a in ARMS:
        matches={}
        for m in METHODS:
            def count(c,k):
                return sum(idx[a,m,c,i][k] for i in TEST)
            results={}
            for name,k in zip(('target_all','qt_all','identity_all','local_all','detected_all'),
                              ('target_ok','qt_local','identity','local','detected')):
                success=[all(idx[a,m,c,i][k] for c in VIEWS) for i in TEST]
                results[name]=sum(success)
                if k=='qt_local':
                    matches[m]=success
            row=dict(arm=a,method=m,**results,A_qt=count('A','qt_local'),
                     Missing_qt=count('Missing','qt_local'))
            for c in ('Missing','Reverse','Null','Noise'):
                row[c+'_calls']=count(c,'call')
            row.update(gains='',losses='',advantage='')
            if m=='triple':
                transitions=list(zip(matches['pair'],matches['triple']))
                row['gains']=transitions.count((False,True))
                row['losses']=transitions.count((True,False))
                row['advantage']=int(row['gains']-row['losses']>=5 and
                                     row['target_all']>=out[-1]['target_all'])
            row['reliable']=int(row['local_all']>=20)
            neg=['Reverse','Null','Noise']+(['Missing'] if m=='triple' else [])
            row['detection']=int(row['detected_all']>=20 and max(count(k,'call') for k in neg)<=3)
            out.append(row)
    return out


def main():
    start=time.process_time()
    assert not any(p.exists() for p in (TABLE,SUMMARY,LEDGER))
    rows=decisions()
    save_csv(TABLE,rows)
    save_csv(SUMMARY,totals(rows))
    files=[*CACHE.iterdir(),PICKS,LIMITS,STAMP,TABLE,SUMMARY]
    size=sum(p.stat().st_size for p in files)
    elapsed=time.process_time()-start
    assert elapsed<60 and size<510*2**20
    with LEDGER.open('x') as f:
        json.dump(dict(seal=sha(STAMP),summary=sha(SUMMARY),table=sha(TABLE),
                       cpu=elapsed,bytes=size,script=code(Path(__file__))),f,indent=2)
    print('Replayed 2016 decisions after lock, CPU',round(elapsed,3))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
