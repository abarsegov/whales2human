"""PV-02 | python -IB voice_challenge.py S01_CSV S19A_CSV [PAIRED_STARTS_CSV]"""
from collections import Counter,defaultdict
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from voice_controls import D,controls,contrast,join,label,median,pulses,read,valid


def key(r):
    return r['REC'],round(float(r['TsTo']),3)


def exact(r,lookup):
    matches = lookup[key(r)]
    if len(matches)!=1:
        return None
    other = matches[0]
    if int(other['nClicks'])!=int(r['nClicks']):
        return None
    for k in range(1,5):
        if abs(D(other[f'ICI{k}'])-D(r[f'ICI{k}']))>D('.002'):
            return None
    return other


def relation(pair):
    if any(not r or not r['Whale'].strip() for r in pair):
        return 'missing'
    return 'same' if pair[0]['Whale']==pair[1]['Whale'] else 'different'


def deletion(a,b):
    x,y = [list(pulses(r).values()) for r in (a,b)]
    votes = Counter()
    assert len(x)>=4 and len(y)>=4
    for size in (0,1,2):
        for omit in combinations(range(len(x)+len(y)),size):
            u = [val for k,val in enumerate(x) if k not in omit]
            v = [val for k,val in enumerate(y,len(x)) if k not in omit]
            if min(len(u),len(v))>=3:
                votes[label(abs(median(u)-median(v)))] += 1
    # Independent check by retaining all subsets of permitted sizes on each side.
    check = Counter()
    for i in range(3,len(x)+1):
        for j in range(3,len(y)+1):
            if len(x)+len(y)-i-j<=2:
                for u in combinations(x,i):
                    for v in combinations(y,j):
                        check[label(abs(median(u)-median(v)))] += 1
    assert votes==check
    return (set(votes)=={'distinct'},all(max(z)-min(z)<=D('.10') for z in (x,y)),votes)


def mid(r):
    return median(pulses(r).values())


def refs(data,linked):
    pool = defaultdict(list)
    near = defaultdict(list)
    for k,r in data.items():
        if (k in linked or r['Focal'] not in ('1','1.0') or r['IDN'] not in ('5151','5151.0')
                or not valid(r)):
            continue
        pool[r['Tag']].append(mid(r))
        if r['Tag']=='sw085a':
            near[r['REC']].append((k,r))
    tags = ('sw078a','sw090b')
    print('support references',*(len(pool[t]) for t in tags))
    reference = [median(pool[t]) for t in tags] if min(len(pool[t]) for t in tags)>=10 else None
    return reference,near


def span(r):
    t = D(r['TsTo'])
    return t,t+D(r['Duration'])


def neighbours(pair,near):
    assert pair[0]['REC']==pair[1]['REC']
    start = min(span(r)[0] for r in pair)
    end = max(span(r)[1] for r in pair)
    before,after = [],[]
    for k,r in near[pair[0]['REC']]:
        if any(r is member for member in pair):
            continue
        s,t = span(r)
        if 0<=start-t<=30:
            before.append((start-t,k,mid(r)))
        if 0<=s-end<=30:
            after.append((s-end,k,mid(r)))
    if before and after:
        return min(before)[2],min(after)[2]


def unusual(pair,values):
    return sum(all(abs(mid(r)-v)>D('.10') for v in values) for r in pair)


def groups(data,linked,s01):
    seen = set()
    out = defaultdict(list)
    for date,tag,rec,i,k,arm in controls(data,linked):
        if tag!='sw085a' or seen.intersection([i,k]):
            continue
        seen.update([i,k])
        if arm!='FF':
            continue
        pair = data[i],data[k]
        v,_,_,change = contrast(*(pulses(r) for r in pair))
        out['exceptions' if v=='distinct' and not change else 'other'].append(pair)
    assert (len(out['exceptions']),len(out['other']))==(2,11)
    for i in (1784,1917):
        out[str(i)].append(tuple(next(v for v in data.values() if key(s01[j])==key(v)) for j in [i,i+1]))
    return out


def run(s01,s19a,roster=Path(__file__).with_name('paired-starts.csv')):
    dialogue,data = read(s01,0),read(s19a,1)
    linked,cut = join(dialogue,data,read(roster,2))
    lookup = defaultdict(list)
    for r in dialogue.values():
        lookup[key(r)].append(r)
    reference,near = refs(data,linked)
    print('audit set n deletion_stable width_ok S19_same S01_same S01_missing near_complete near_agree near_outlying_endpoints cross_outlying_endpoints all_pass')
    for name,pairs in groups(data,linked,dialogue).items():
        counts = Counter()
        reasons = Counter()
        votes = Counter()
        for pair in pairs:
            stable,width,v = deletion(*pair)
            votes.update(v)
            local = relation(pair)
            earlier = relation([exact(r,lookup) for r in pair])
            flank = neighbours(pair,near)
            compatible = bool(flank and abs(flank[0]-flank[1])<=D('.05'))
            alerts = unusual(pair,flank) if compatible else 0
            other = unusual(pair,reference) if reference else 0
            passed = (stable and width and local==earlier=='same' and compatible
                      and reference is not None and alerts==0 and other==0)
            flags = [stable,width,local=='same',earlier=='same',earlier=='missing',
                     bool(flank),compatible,alerts,other,passed]
            counts.update(dict(enumerate(map(int,flags))))
            reasons[(local,earlier,stable,width,bool(flank),compatible,alerts,other)] += 1
        print('summary',name,len(pairs),*(counts[j] for j in range(10)))
        print('votes',name,dict(votes))
        for detail,n in sorted(reasons.items()):
            print('profile',name,n,*detail)
        if name=='exceptions':
            print('decision strict exceptions',counts[9],'of',len(pairs))
    print('check omit and retain subset counts agree')


if __name__=='__main__':
    run(*sys.argv[1:])
