"""PO-04 | python -IB paired_direction.py S01_CSV S19A_CSV"""
from collections import defaultdict
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from paired_choice import cohort,get_pair


def metrics(picks,initial,truth):
    same = picks[0]==picks[1] and picks[0]!='='
    return same,same and picks[0]==truth,same and picks[0]==initial


def compare(trials,policy,idx):
    data = defaultdict(list)
    for _,link,truth,pulses in trials:
        raw = get_pair(pulses,'raw',False)
        assert '=' not in raw
        new = tuple(get_pair(pulses,policy,False) if idx=='all' else
                    partial(pulses,policy,idx))
        data[link].append((metrics(raw,raw[0],truth),metrics(new,raw[0],truth)))
    assert len(data)==93 and max(map(len,data.values()))==2
    passed = []
    for i,label in enumerate(['agree','both-hit','keep-original']):
        diffs = [[int(b[i])-int(a[i]) for a,b in v] for v in data.values()]
        total = sum(map(sum,diffs))
        before = sum(a[i] for v in data.values() for a,b in v)
        if i==0:
            assert before==151
            if idx=='all':
                assert before+total==174-{'double':14,'constant':15,'add':16}[policy]
        low,high = sum(map(min,diffs)),sum(map(max,diffs))
        for sign,bound in [(-1,low),(1,high)]:
            chosen = [max(v,key=lambda p: sign*(p[1][i]-p[0][i])) for v in data.values()]
            assert len(chosen)==93 and sum(b[i] for a,b in chosen)-sum(a[i] for a,b in chosen)==bound
        print('gain',policy,idx,label,before,before+total,total,low,high,
              sum(1 in v for v in diffs),sum(-1 in v for v in diffs))
        passed.append(low>0)
    if idx=='all':
        print('decision',policy,all(passed))


def partial(pulses,policy,idx):
    from statistics import median
    from paired_choice import adjust
    a,b,x,y = [round(median(adjust(v,policy if (j<2)==(idx=='examples') else 'raw')
                              for v in p)*10**6) for j,p in enumerate(pulses)]
    for t in (x,y):
        z = abs(a-t)-abs(b-t)
        yield 'A' if z<0 else 'B' if z>0 else '='


if __name__=='__main__':
    t = cohort(*sys.argv[1:])
    print('check columns before after gain minimum maximum links_with_win links_with_loss')
    for policy in ('double','constant','add'):
        for mode in ('examples','queries','all'):
            compare(t,policy,mode)
