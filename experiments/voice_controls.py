"""PV-01 | python -IB voice_controls.py S01_CSV S19A_CSV [PAIRED_STARTS_CSV]"""
from collections import Counter,defaultdict
from csv import DictReader
from datetime import date as day
from decimal import Decimal as D
from hashlib import sha1,sha256
from itertools import pairwise
from pathlib import Path
from statistics import mean,median
import sys


PINS = ['1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
        '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
        '7f8b6e96c1f8ede98e5d4bd0a3026f9bb107ff6e']
TARGET = ['sw085a002_9376','sw085a003_20590']


def read(path,key):
    if not __debug__:
        raise ValueError('enable assertions')
    raw = Path(path).read_bytes()
    if key==2:
        raw = raw.replace(b'\r\n',b'\n')
        digest = sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
    else:
        digest = sha256(raw).hexdigest()
    assert digest==PINS[key],path
    records = {i:r for i,r in enumerate(DictReader(raw.decode('utf-8-sig').splitlines()),2)}
    if key==1:
        months = {'מרץ':'03','מאי':'05'}
        for r in records.values():
            d,m,y = r['Date'].split('-')
            iso = day(int(y),int(months.get(m,m)),int(d))
            assert iso.strftime('%j')==r['Tag'][2:5]
            r['Date'] = iso.isoformat()
    return records


def pulses(r):
    out = {}
    for i in range(1,41):
        v = D(r[f'IPI{i}'].strip() or '0')
        if v not in (0,65535):
            assert v.is_finite() and v>0
            out[i] = v
    return out


def label(delta):
    if delta>D('.10'):
        return 'distinct'
    return 'same' if delta<=D('.05') else 'ambiguous'


def contrast(u,v):
    ma,mb = median(u.values()),median(v.values())
    delta = abs(ma-mb)
    vote = label(delta)
    changes = []
    trials = 0
    for side,(call,other) in enumerate([(u,mb),(v,ma)]):
        if len(call)<4:
            continue
        for k in call:
            trials += 1
            revised = median(w for i,w in call.items() if i!=k)
            if label(abs(revised-other))!=vote:
                changes.append((side,k))
    return vote,delta,trials,changes


def join(s01,table,roster):
    key = lambda r:(r['REC'],round(float(r['TsTo']),3))
    index = defaultdict(list)
    for i,r in table.items():
        index[key(r)].append(i)
    linked = set()
    scored = {}
    edits = []
    trials = 0
    for pair in roster.values():
        if not all(pair[k].isdigit() for k in ('earlier','later')):
            continue
        ids = tuple(int(pair[k]) for k in ('earlier','later'))
        hits = [index[key(s01[i])] for i in ids]
        linked.update(v[0] for v in hits if len(v)==1)
        if any(len(v)!=1 for v in hits):
            continue
        outcome = contrast(*(pulses(table[v[0]]) for v in hits))
        scored[ids] = outcome
        trials += outcome[2]
        edits.extend((ids[side],k) for side,k in outcome[3])
    print('check roster, joined pairs, linked rows, deletions, changed positions',
          len(roster),len(scored),len(linked),trials,sorted(edits))
    assert (len(roster),len(scored),trials)==(19,12,138)
    assert sorted(edits)==[(1918,i) for i in (3,4,5)]
    first,second = scored[1784,1785],scored[1917,1918]
    assert first[0]=='distinct' and not first[3] and first[2]==10 and second[0]=='ambiguous'
    return linked,first[1]


def valid(r):
    if int(r['nClicks'])!=5 or D(r['Duration'])<=0:
        return False
    gaps = [D(r[f'ICI{i}'] or '0') for i in range(1,5)]
    return min(gaps)>0 and abs(sum(gaps)-D(r['Duration']))<=D('.002') and len(pulses(r))>=4


def roles(a,b):
    def wearer(r):
        if r['Focal'] not in ('1','1.0') or not r['IDN']:
            return None
        i = D(r['IDN'])
        return i if i.is_finite() and i>0 and i not in (9999,65535) else None
    left,right = wearer(a),wearer(b)
    if left and left==right:
        return 'FF'
    if (left and b['Focal'] in ('0','0.0')) or (right and a['Focal'] in ('0','0.0')):
        return 'FX'


def controls(table,linked):
    seqs = defaultdict(list)
    for i,r in table.items():
        seqs[r['Tag']].append((D(r['TsTo']),i,D(r['TsTo'])+D(r['Duration'])))
    counts = Counter()
    for tag,seq in sorted(seqs.items()):
        seq.sort()
        last = D('-Infinity')
        for j,((s,i,e),(t,k,f)) in enumerate(pairwise(seq)):
            a,b = table[i],table[k]
            counts['adjacent'] += 1
            clean = (last<=s and e<=t and (j+2>=len(seq) or f<=seq[j+2][0]))
            last = max(last,e)
            if not clean or t-s>5 or a['REC']!=b['REC']:
                continue
            counts['timed'] += 1
            if i in linked or k in linked or not valid(a) or not valid(b):
                continue
            counts['measured'] += 1
            arm = roles(a,b)
            if arm:
                assert a['Date']==b['Date']
                counts[arm] += 1
                yield a['Date'],tag,a['REC'],i,k,arm
    print('support pipeline',dict(counts))


def evaluate(table,candidates,cutoff,shared=False,exclude=()):
    seen = set()
    results = []
    for date,tag,rec,i,k,arm in candidates:
        if rec in exclude or (not shared and seen.intersection([i,k])):
            continue
        seen.update([i,k])
        vote,delta,_,edits = contrast(pulses(table[i]),pulses(table[k]))
        distinct = vote=='distinct'
        results.append((date,tag,rec,arm,distinct,distinct and not edits,delta>=cutoff))
    if not shared:
        assert len(seen)==2*len(results)
    return results


def tally(rows):
    return [len(rows)]+[sum(r[k] for r in rows) for k in [4,5,6]]


def report(rows,name):
    dates = defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    for r in rows:
        dates[r[0]][r[3]][r[1]].append(r)
    for arm in ['FF','FX']:
        arm_rows = [r for r in rows if r[3]==arm]
        print('summary',name,arm,*tally(arm_rows))
        if name=='primary':
            for sel in ['sw085a']+TARGET:
                print('local',sel,arm,*tally([r for r in arm_rows if sel in r[1:3]]))
    deltas = {}
    support = Counter()
    for d,arms in sorted(dates.items()):
        rates = {}
        for arm,tags in sorted(arms.items()):
            rates[arm] = mean(mean(r[5] for r in z) for z in tags.values())
            for tag,z in sorted(tags.items()):
                print('tag',name,d,tag,arm,*tally(z))
                if len(arms)==2:
                    support[arm] += len(z)
        if len(rates)==2:
            deltas[d] = rates['FX']-rates['FF']
            print('date',name,d,f"{rates['FF']:.6f}",f"{rates['FX']:.6f}",f"{deltas[d]:+.6f}")
    n = len(deltas)
    wins = sum(v>0 for v in deltas.values())
    print('support paired',name,n,support['FF'],support['FX'],'positive',wins)
    if n>=2:
        drops = {d:mean(v for k,v in deltas.items() if k!=d) for d in deltas}
        low,high = min(drops.values()),max(drops.values())
        print('summary difference and omissions',name,f'{mean(deltas.values()):+.6f}',f'{low:+.6f}',f'{high:+.6f}')
    if name=='primary':
        assert n==9
        assert [round(t,5) for t in [mean(deltas.values()),low,high]]==[.83384,.81307,.89000]
    if n<5 or min(support['FF'],support['FX'])<30:
        status = 'insufficient support'
    else:
        status = 'informative' if 2*wins>n and low>0 else 'fails contrast gate'
    counter = any(r[3]=='FF' and r[5] for r in rows)
    print('decision',name,'same-credit counterexample',counter,'role contrast',status)


def run(s01,s19a,roster=Path(__file__).with_name('paired-starts.csv')):
    data = read(s19a,1)
    linked,cut = join(read(s01,0),data,read(roster,2))
    pairs = list(controls(data,linked))
    print('audit arm n distinct always-distinct at-least-1784/1785')
    for name,shared,exclude in [('primary',False,[]),('shared',True,[]),('outside-recordings',False,TARGET)]:
        rows = evaluate(data,pairs,cut,shared,exclude)
        report(rows,name)
        expected = {'primary':[[128,2,2,1],[118,95,93,34]],
                    'shared':[[209,5,5,1],[190,158,154,55]],
                    'outside-recordings':[[127,2,2,1],[113,92,90,32]]}
        assert [tally([r for r in rows if r[3]==arm]) for arm in ['FF','FX']]==expected[name]
    print('check all calendar days match tag, retained votes unchanged, primary agrees with recount')


if __name__=='__main__':
    run(*sys.argv[1:])
