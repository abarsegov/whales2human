"""Decode spans and apply the two sealed rules only after proposal lock."""
import csv
import json
import time
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s22_fit import sha,code
from s22_score import save_csv
from s26_search import PANELS,ARMS,CASES,permutation,CACHE,PICKS,LIMITS,STAMP,FROZEN
from s26_source import _rng

TABLE=ROOT/'s26-table.csv'
SUMMARY=ROOT/'s26-summary.csv'
PAIRED=ROOT/'s26-paired.csv'
LEDGER=ROOT/'s26-ledger.json'
VIEWS=('A','B','E')
PARTIAL=('Missing','Reverse','Orphan')
NEG=(*PARTIAL,'Null','Noise')
RULES=('Triangle','Edge')
TEST=range(24,48)


def decisions():
    lock=json.loads(STAMP.read_text())
    assert sha(PICKS)==lock['picks'] and sha(LIMITS)==lock['limits']
    assert code(ROOT/'s26_search.py')==lock['code']
    assert lock['search']==FROZEN==code(ROOT/'s24_search.py')
    assert lock['manifest']==sha(CACHE/'complete.json')
    limits=json.loads(LIMITS.read_text())
    with PICKS.open(newline='') as f:
        wins=list(csv.DictReader(f))
    assert len(wins)==5184
    pt,ps=permutation(0),permutation(1)
    assert sorted(pt)==sorted(ps)==list(range(24))
    truth={}
    for i in TEST:
        g=_rng(i,0)
        length=int(g.integers(16,25))
        starts=list(map(int,g.integers(1,40-length,3)))
        truth[i]=[(u,u+length) for u in starts]
    rows=[]
    for w in wins:
        p,a,m,c,i=w['panel'],w['arm'],w['method'],w['condition'],int(w['draw'])
        if c=='Cal' or m!='triple':
            continue
        target=int(pt[int(w['j'])])+24
        support=int(ps[int(w['k'])])+24
        local=''
        if c in VIEWS:
            n=int(w['n'])
            pos=[int(w[k]) for k in ('q','t','s')]
            ok=[max(abs(u-first),abs(u+n-last))<=2 for u,(first,last) in zip(pos,truth[i])]
            local=int(target==support==i and all(ok))
        score=int(w['score'])
        calls={r:int(score>limits[a][r]) for r in RULES}
        rows.append(dict(panel=p,arm=a,condition=c,draw=i,target=target,support=support,
                         local=local,score=score,**calls))
    assert len(rows)==2304
    return rows


def totals(rows):
    idx={(r['panel'],r['arm'],r['condition'],r['draw']):r for r in rows}
    assert len(idx)==2304
    stats={}
    joint={}
    pairs=[]
    for a in ARMS:
        for p in PANELS:
            def row(c,i):
                return idx[p,a,c,i]
            local={i for i in TEST if all(row(c,i)['local'] for c in VIEWS)}
            for rule in RULES:
                def called(c,i):
                    return row(c,i)[rule]==1
                keep={i for i in TEST if all(called(c,i) for c in VIEWS)}
                joint[p,a,rule]=keep
                hits=keep & local
                counts={c:sum(called(c,i) for i in TEST) for c in (*VIEWS,*NEG)}
                lost=sum(i in local and i not in keep for i in joint[p,a,'Triangle'])
                removed={'rm'+c:sum(row(c,i)['Triangle'] and not called(c,i) for i in TEST)
                         for c in PARTIAL}
                assert all(row(c,i)['Edge']<=row(c,i)['Triangle'] for c in (*VIEWS,*NEG) for i in TEST)
                usable=int(len(hits)>=20 and max(counts[c] for c in NEG)<=3)
                repair=int(rule=='Edge' and usable and max(removed.values())>=5 and lost<=2)
                specific=''
                if p=='Binary':
                    specific=int(usable and max(stats['Real',a,rule][c] for c in VIEWS)<=3)
                stats[p,a,rule]=dict(panel=p,arm=a,rule=rule,localized=len(local),detected=len(hits),
                                     declared=len(keep),**counts,lost=lost,**removed,usable=usable,
                                     repair=repair,specific=specific)
        for rule in RULES:
            x,y=joint['Binary',a,rule],joint['Real',a,rule]
            pairs.append(dict(arm=a,rule=rule,neither=24-len(x|y),binary_only=len(x-y),
                              real_only=len(y-x),both=len(x&y)))
    return list(stats.values()),pairs


def main():
    start=time.process_time()
    assert not any(p.exists() for p in (TABLE,SUMMARY,PAIRED,LEDGER))
    rows=decisions()
    summary,paired=totals(rows)
    for dest,data in [(TABLE,rows),(SUMMARY,summary),(PAIRED,paired)]:
        save_csv(dest,data)
    files=[*CACHE.iterdir(),PICKS,LIMITS,STAMP,TABLE,SUMMARY,PAIRED]
    size=sum(p.stat().st_size for p in files)
    elapsed=time.process_time()-start
    assert elapsed<60 and size<500*2**20
    with LEDGER.open('x') as f:
        json.dump(dict(seal=sha(STAMP),summary=sha(SUMMARY),paired=sha(PAIRED),table=sha(TABLE),
                       cpu=elapsed,bytes=size,script=code(Path(__file__))),f,indent=2)
    print('Replayed 2304 decisions after lock, CPU',round(elapsed,3))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
