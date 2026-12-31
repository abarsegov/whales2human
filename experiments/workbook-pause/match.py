"""FL176. Match using only role, label identity and click times."""
from bisect import bisect_left,bisect_right
from collections import Counter,defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from hashlib import sha1,sha256
from itertools import accumulate
from pathlib import Path
import csv,io,re,subprocess,sys

BASE = '39df4cc25ff3271bc66df2bb73a8aa34e459c36d'
EXT = 'experiments/galapagos-ocean/extensions/dominica/'
SHORT = D('1e-8')
LOOSE = D('.002')


def git(path,pin=None,base=BASE):
    data = subprocess.check_output(['git','show',base+':'+path],cwd=Path(__file__).resolve().parents[2])
    if pin:
        assert sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==pin
    return data


def csvdata(data,digest=None):
    if digest:
        assert sha256(data).hexdigest()==digest
    return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))


def short(s):
    return re.sub('^sw[0-9]{2}_','sw',s.strip())


def load(s01,s19):
    a = csvdata(s01.read_bytes(),'1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
    b = csvdata(s19.read_bytes(),'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    hashes = git(EXT+'outputs.sha256','d6d6354339d783b115faea1de15914f6d74c48ac').decode()
    pins = {n:s for s,n in (line.split() for line in hashes.splitlines() if line.strip())}
    def table(path):
        return csvdata(git(EXT+path),pins[path])
    x,y = [{int(r['row']):r for r in table(f)} for f in ('dialogue_context.csv','retag_context.csv')]
    dates = {r['tag']:r['date'] for r in table('deployments.csv')}
    assert len(a)==len(x)==3840 and len(b)==len(y)==3933
    assert set(x)==set(range(2,3842)) and set(y)==set(range(2,3935))
    assert all(x[i]['tag']==short(r['REC'].split('_')[0][:6]) for i,r in enumerate(a,2))
    assert all(y[j]['tag']==short(r['Tag']) for j,r in enumerate(b,2))
    roles = {i for i,r in enumerate(a,2) if D(r['Whale'] or 0)==1}
    workbook = {i for i,r in x.items() if r['ship_row'].strip()}
    old = {i:int(r['retag_row']) for i,r in x.items() if r['retag_row'].strip()}
    assert set(old)<=workbook<=roles and (len(old),len(workbook),len(roles))==(1077,1083,1394)
    assert len(set(old.values()))==len(old)
    for i,j in old.items():
        assert x[i]['ship_row']==y[j]['ship_row'] and x[i]['tag']==y[j]['tag']
    return a,b,x,y,dates,roles,workbook,old


@dataclass(frozen=True)
class Call:
    row:int
    key:tuple
    start:D
    gaps:tuple

    def clicks(self):
        return tuple(accumulate((self.start,*self.gaps)))


def usable(data,context,retag):
    calls = []
    for i,r in enumerate(data,2):
        tag = context[i]['tag']
        if D(r['Whale'] or 0)!=1 or (retag and D(r['Focal'] or 0)!=1):
            continue
        if tag in {'sw133a','sw133b'} or not r['REC'].strip():
            continue
        n = D(r['nClicks'])
        if n!=int(n) or not 2<=n<=29:
            continue
        start = D(r['TsTo'])
        gaps = tuple(D(r['ICI'+str(j)] or 0) for j in range(1,int(n)))
        if start.is_finite() and all(g.is_finite() and g>0 for g in gaps):
            calls.append(Call(i,(tag,r['REC'].strip(),int(n)),start,gaps))
    return calls


def edge(a,b,mode):
    if mode=='strict':
        return all(abs(l-r)<SHORT for l,r in zip((a.start,*a.gaps),(b.start,*b.gaps),strict=True))
    return all(abs(l-r)<=LOOSE for l,r in zip(a.clicks(),b.clicks(),strict=True))


def pair(left,right,mode):
    lookup = defaultdict(list)
    for b in right:
        lookup[b.key].append(b)
    pairs = {(a.row,b.row) for a in left for b in lookup[a.key] if edge(a,b,mode)}
    ca,cb = Counter(i for i,j in pairs),Counter(j for i,j in pairs)
    chosen = {i:j for i,j in pairs if ca[i]==cb[j]==1}
    ordered = sorted(left,key=lambda r:r.start)
    t = [r.start for r in ordered]
    other = set()
    for b in right:
        for a in ordered[bisect_left(t,b.start-LOOSE):bisect_right(t,b.start+LOOSE)]:
            if a.key!=b.key:
                continue
            dif = [a.start-b.start]+[x-y for x,y in zip(a.gaps,b.gaps)]
            if mode=='strict':
                passes = max(map(abs,dif))<SHORT
            else:
                passes = max(abs(sum(dif[:k])) for k in range(1,len(dif)+1))<=LOOSE
            if passes:
                other.add((a.row,b.row))
    assert pairs==other
    reciprocal = {i:j for i,j in other if sum(x==i or y==j for x,y in other)==1}
    assert chosen==reciprocal
    return chosen,len(pairs)


def fixtures():
    def call(i,t):
        return Call(i,('a','rec',2),D(t),(D('.2'),))
    a = call(1,0)
    assert not edge(a,call(2,SHORT),'strict')
    assert edge(a,call(2,LOOSE),'sensitivity')
    assert not edge(a,call(2,LOOSE+SHORT),'sensitivity')
    assert pair([a],[call(1,0),call(2,0)],'strict')==({},2)
    assert pair([a,call(2,0)],[a],'strict')==({},2)


def main(*paths):
    fixtures()
    a,b,x,y,dates,roles,workbook,old = load(*paths)
    print('S01 / S19A / role1 / workbook / paired',len(a),len(b),len(roles),len(workbook),len(old))
    left,right = usable(a,x,False),usable(b,y,True)
    print('eligible direct inputs',len(left),len(right))
    for mode in ('strict','sensitivity'):
        matches,edges = pair(left,right,mode)
        agree = {i for i,j in matches.items() if old.get(i)==j}
        conflicts = {i for i in matches if i in old and matches[i]!=old[i]}
        extra = set(matches)-workbook
        six = (set(matches)&workbook)-set(old)
        print(mode,'edges, reciprocal, agree, old absent, conflicts, outside 311, among six',
              edges,len(matches),len(agree),len(set(old)-set(matches)),len(conflicts),len(extra),len(six))
        for name,ids in [('extra',extra),('six',six),('conflict',conflicts),('missing',set(old)-set(matches))]:
            count = Counter((dates.get(x[i]['tag'],'no date'),x[i]['tag']) for i in ids)
            for (date,tag),n in sorted(count.items()):
                print(mode,name,date,tag,n)
    print('two matching algorithms and tolerance fixtures agree')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
