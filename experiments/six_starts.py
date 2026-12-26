"""Event reuse in the six-onset joint pace comparison. Python 3.10+."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from six_starts_check import verify, max_summary

TAGS = '106a 114b 119b 061b 078a 085a 090b'.split()
DIALOGUE = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
PAIRS = '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'
PARENT = 'b27e483bcb9fecd88d29bf5918348b30420249f274c8f0ab7954bce770b75232'


@dataclass(frozen=True)
class Cue:
    rec: str
    role: int
    time: Decimal
    sign: int
    outcome: int | None
    past: frozenset
    future: frozenset

    @property
    def hit(self):
        return self.sign == self.outcome


def inputs(path,digest):
    if sha256(Path(path).read_bytes().replace(b'\r\n',b'\n') if digest==PAIRS
              else Path(path).read_bytes()).hexdigest() != digest:
        raise ValueError('wrong source hash')
    with open(path,encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f)


def reproduce(dialogue, pairfile):
    t, who, sequences = {}, {}, defaultdict(list)
    for j,r in enumerate(inputs(dialogue,DIALOGUE),2):
        name = r['REC']
        if name[2:6] in TAGS:
            t[j],who[j] = Decimal(r['TsTo']),int(r['Whale'])
            sequences[name].append(j)
    paired = [(int(r['line']),int(r['other_line'])) for r in inputs(pairfile,PAIRS)
              if r['table']=='dialogues']
    assert paired and not any(a in t and b in t for a,b in paired)
    print('duplicate map',len(paired),'S01 pairs, none with both views retained')

    def sign(triple):
        a,b,c = triple
        return int(t[c]+t[a]>2*t[b])-int(t[c]+t[a]<2*t[b])

    def joint(two):
        x,y = map(sign,two)
        return x if x==y else 0

    cases,lines = [],[]
    valid = 0
    for rec,ids in sorted(sequences.items()):
        ids.sort(key=lambda j:(t[j],j))
        clock = [t[j] for j in ids]
        count = Counter(clock)
        streams = defaultdict(list)
        for j in ids:
            streams[who[j]].append(j)
        times = {k:[t[j] for j in v] for k,v in streams.items()}
        for p,i in enumerate(ids):
            now = t[i]
            if any(count[v]!=1 for v in clock[bisect_left(clock,now-30):p+1]):
                continue
            prior,future = {},{}
            for k,seq in streams.items():
                begin = bisect_left(times[k],now-30)
                stop = bisect_left(times[k],now)
                if stop>begin:
                    prior[k] = seq[max(begin,stop-3):stop]
                a,b = bisect_right(times[k],now),bisect_right(times[k],now+30)
                future[k] = seq[a:min(a+3,b)]
            own = prior.pop(who[i],[])[-2:]+[i]
            if len(own)!=3 or not (direction:=sign(own)):
                continue
            valid += 1
            roles = sorted(prior,key=lambda k:t[prior[k][-1]],reverse=True)[:2]
            before = [prior[k] for k in roles]
            if sum(map(len,before))!=6:
                continue
            after = [future[k] for k in roles]
            past = frozenset(own+sum(before,[]))
            assert len(past)==9
            targets = frozenset(sum(after,[]))
            result = None
            if len(targets)==6 and all(count[t[v]]==1 for v in targets):
                result = joint(after)
                lines.append(f'case {rec} {i} {direction} {joint(before)} {result} {before} {after}')
            cases.append(Cue(rec,who[i],now,direction,result,past,targets))
    digest = sha256('\n'.join(sorted(lines)).encode('ascii')).hexdigest()
    assert digest==PARENT
    print('starts cue history complete digest',len(t),valid,len(cases),len(lines),digest[:12])
    assert (len(t),valid,len(cases),len(lines))==(2453,1913,289,143)
    rows = [v for v in cases if v.outcome is not None]
    blocks = defaultdict(list)
    for v in rows:
        blocks[v.rec,v.role].append(v)
    assert len(blocks)==15
    for direction,goal in [(1,(73,77,20,'21.1368')),(-1,(70,69,17,'16.8059'))]:
        n = sum(r.sign==direction for r in rows)
        lost = sum(r.outcome is None and r.sign==direction for r in cases)
        matches = sum(r.hit and r.sign==direction for r in rows)
        expected = sum(Fraction(sum(r.sign==direction for r in block)
                                * sum(r.outcome==direction for r in block),len(block))
                       for block in blocks.values())
        actual = (n,lost,matches,f'{float(expected):.4f}')
        print('direction n missing hits expected',direction,*actual)
        assert actual==goal
    assert {v.rec[2:6] for v in rows if v.hit}=={'061b'}
    print('date cases hits slots distinct maxUse')
    for tag,group in panels(rows):
        counts = Counter(j for v in group for j in v.future)
        print(tag,len(group),sum(v.hit for v in group),sum(counts.values()),len(counts),
              max(counts.values(),default=0))
    return cases,rows


def panels(rows):
    for tag in TAGS:
        yield tag,[v for v in rows if v.rec[2:6]==tag]
    yield 'all',rows


def capacity(rows,strict):
    # In temporal order, forget selected starts once no later case needs them.
    # For identical live starts and slow count, fewer fast cases cannot help
    # either maximum. Keep multiplicity and hit range on tied best paths.
    sets = [(v.sign,v.future | v.past if strict else v.future) for v in rows]
    assert all(len(ids)==(15 if strict else 6) for _,ids in sets)
    remaining = [frozenset()]
    for _,ids in reversed(sets):
        remaining.append(remaining[-1] | ids)
    states = {(frozenset(),0):(0,1,0,0)}
    for i,(sign,ids) in enumerate(sets):
        new = {}
        needed = remaining[-2-i]
        for (live,slow),(fast,ways,low,high) in states.items():
            for take in (0,1):
                if take and not live.isdisjoint(ids):
                    continue
                key = ((live|ids if take else live) & needed,slow+take*(sign==1))
                k = fast+take*(sign==-1)
                hit = take*rows[i].hit
                prev = new.get(key)
                if prev is None or k>prev[0]:
                    new[key] = (k,ways,low+hit,high+hit)
                elif k==prev[0]:
                    new[key] = (k,ways+prev[1],min(low+hit,prev[2]),max(high+hit,prev[3]))
        states = new
    assert all(not v for v,_ in states)
    total = max(s+f for (_,s),(f,*_) in states.items())
    balance = max(min(s,f) for (_,s),(f,*_) in states.items())
    assert (total,balance)==verify(sets)
    maxima = [(s,w,l,h) for (_,s),(f,w,l,h) in states.items() if s+f==total]
    slow,ways,lo,hi = zip(*maxima)
    assert max_summary(sets,[r.hit for r in rows]) == (
        total,sum(ways),min(slow),max(slow),min(lo),max(hi))
    return (total,balance,sum(ways),min(slow),max(slow),
            total-max(slow),total-min(slow),min(lo),max(hi))


def exact(rows):
    print('scope date largest balance ways slowMin slowMax fastMin fastMax hitMin hitMax hitOnlyMax')
    for strict in (False,True):
        for tag,group in panels(rows):
            if group:
                hits = [r for r in group if r.hit]
                print('all15' if strict else 'future6',tag,*capacity(group,strict),
                      capacity(hits,strict)[0])


def chronological(cases):
    for reserve in (30,60):
        ready,chosen = {},[]
        for v in cases:
            if v.rec in ready and v.time<=ready[v.rec]:
                continue
            ready[v.rec] = v.time+reserve
            chosen.append(v)
        print('reserve',reserve,'date eligibleSlow completeSlow hitSlow eligibleFast completeFast hitFast')
        seen = set()
        for v in chosen:
            ids = v.future if reserve==30 else v.past|v.future
            assert seen.isdisjoint(ids)
            seen.update(ids)
        for tag,group in panels(chosen):
            result = []
            for sign in (1,-1):
                selected = [v for v in group if v.sign==sign]
                result.extend([len(selected),sum(v.outcome is not None for v in selected),
                               sum(v.hit for v in selected)])
            print(tag,*result)


def main(dialogue,pairfile):
    if not __debug__:
        raise ValueError('assertions required')
    cases,rows = reproduce(dialogue,pairfile)
    exact(rows)
    chronological(cases)


if __name__=='__main__':
    main(*sys.argv[1:])
