"""Independent S22 bank, rank, endpoint, negative substitution and gate audit."""
from pathlib import Path
import time
import json
import math
import csv
from statistics import median
import numpy as np

ROOT = Path(__file__).resolve().parent
ARMS = ('H','D','HR','DR','U','V','P')
VIEWS = {'A':'forward','B':'forward_B','E':'forward_early'}
TEST = range(24,48)


def read(name):
    with (ROOT / ('s22-'+name+'.csv')).open(newline='',encoding='utf8') as f:
        return list(csv.DictReader(f))


def truth(i):
    # Replay the first three draws of stream zero. No synthetic waveform required.
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122722,i,0])))
    n = int(rng.integers(16,25))
    q,t = map(int,rng.integers(1,40-n,size=2))
    return q,q+n,t,t+n


def check_call(bank, threshold):
    best = max(bank.values())
    return int(best > threshold and sum(v == best for v in bank.values()) == 1)


def main():
    start = time.process_time()
    picks,table,summary = map(read, ('picks','table','summary'))
    limits = json.loads((ROOT/'s22-limits.json').read_text())
    assert set(limits) == set(ARMS)
    assert len(picks)==20832 and len(table)==504 and len(summary)==7
    vals, spans = {}, {}
    for x in picks:
        a,i,c,j = x['arm'],int(x['draw']),x['case'],int(x['target'])
        q,t,n = (int(x[k]) for k in ('q','t','length'))
        assert 12<=n<=28 and 0<=q<=40-n and 0<=t<=40-n
        r,score = float(x['r']),float(x['score'])
        assert abs(r)<=1 and abs(math.sqrt(n-3)*math.atanh(max(-.999999,min(.999999,r)))-score)<1e-9
        assert (a,i,c,j) not in vals
        vals[a,i,c,j] = score
        spans[a,i,c,j] = q,q+n,t,t+n
    expected = {(a,i,'null',j) for a in ARMS for i in range(24) for j in range(24)}
    expected.update((a,i,c,j) for a in ARMS for i in TEST for j in TEST
                    for c in (*VIEWS.values(),'tnoise'))
    expected.update((a,i,c,i) for a in ARMS for i in TEST
                    for c in ('reverse','reverse_B','reverse_early','null'))
    assert set(vals)==expected
    rows = {(x['arm'],int(x['draw']),x['view']):x for x in table}
    aggregate = {x['arm']:x for x in summary}
    assert set(aggregate)==set(ARMS)
    counts = {}
    for a in ARMS:
        limit = max(vals[a,i,'null',j] for i in range(24) for j in range(24))
        assert limit == limits[a]
        for i in TEST:
            for v,c in VIEWS.items():
                row = rows[a,i,v]
                bank = {j:vals[a,i,c,j] for j in TEST}
                # Count entries at least as good, including the correct entry.
                rank = sum(score>=bank[i] for score in bank.values())
                local = int(rank==1 and all(abs(x-y)<=2 for x,y in zip(spans[a,i,c,i],truth(i))))
                call = check_call(bank,limit)
                bank[i] = vals[a,i,c.replace('forward','reverse'),i]
                rev = check_call(bank,limit)
                expected_fields = dict(rank=rank,first=int(rank==1),local=local,declared=call,
                                       declared_local=call*local,reversed_call=rev)
                if v=='A':
                    bank[i] = vals[a,i,'null',i]
                    expected_fields['null_call'] = check_call(bank,limit)
                    expected_fields['noise_call'] = check_call({j:vals[a,i,'tnoise',j] for j in TEST},limit)
                else:
                    assert row['noise_call']==row['null_call']==''
                for k,x in expected_fields.items():
                    assert int(row[k])==x, (a,i,v,k)
        out = aggregate[a]
        sets = {}
        for k in ('first','local','declared_local','declared','reversed_call'):
            for v in VIEWS:
                sets[k,v] = {i for i in TEST if int(rows[a,i,v][k])}
                assert len(sets[k,v]) == int(out[v+'_'+k])
                assert float(out[v+'_rank']) == median(int(rows[a,i,v]['rank']) for i in TEST)
        first,loc,opened = set(TEST),set(TEST),set(TEST)
        for v in VIEWS:
            first &= sets['first',v]
            loc &= sets['local',v]
            opened &= sets['declared_local',v] - sets['reversed_call',v]
        negatives = [len(sets['reversed_call',v]) for v in VIEWS]
        for f in ('null','noise'):
            n = sum(int(rows[a,i,'A'][f+'_call']) for i in TEST)
            assert int(out[f])==n
            negatives.append(n)
        counts[a] = len(first)
        expected_fields = dict(first_all=len(first),local_all=len(loc),open_all=len(opened),
                               retrieval=int(len(first)>=20),localization=int(len(loc)>=20),
                               detection=int(len(opened)>=20 and max(negatives)<=3))
        for k,x in expected_fields.items():
            assert int(out[k])==x, (a,k)
    for a in ARMS:
        field = aggregate[a]['pair_advantage']
        if a in ('H','D'):
            assert int(field)==int(counts[a]>=max(20,counts[a+'R']+5))
        else:
            assert field==''
    elapsed = time.process_time()-start
    assert elapsed<60
    print('PASS 20832 proposal keys, 504 decisions, all replacements and gates. CPU',round(elapsed,3))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
