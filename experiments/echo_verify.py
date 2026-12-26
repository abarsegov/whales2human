"""EC-01 to EC-03. Separate implementation in milliseconds, plus boundary and collision tests."""
import csv, sys, hashlib
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from fractions import Fraction

def value(s):
    try:
        x = Decimal(s)
        return x if x.is_finite() else None
    except InvalidOperation:
        return None

def good(row, prefix):
    v, q = value(row[prefix+'_ipi_ms']), value(row[prefix+'_q'])
    return v if v is not None and q is not None and q >= 2 else None

def close(a,b):
    return abs(a-b) <= Decimal('0.15')

def classify(query, candidates, target):
    hits = [i for i,v in candidates if close(query,v)]
    return ('zero' if not hits else 'multiple' if len(hits)>1 else 'correct' if hits[0]==target else 'wrong')

assert close(Decimal('1'), Decimal('1.15'))
assert not close(Decimal('1'), Decimal('1.15001'))
assert classify(Decimal('1'), [(0,Decimal('1')), (1,Decimal('1.1'))],0)=='multiple'
assert classify(Decimal('1'), [(1,Decimal('1.1'))],0)=='wrong'
assert classify(Decimal('1'), [],0)=='zero'
assert good({'x_ipi_ms':'','x_q':'3'},'x') is None
assert good({'x_ipi_ms':'1','x_q':'1'},'x') is None

path=sys.argv[1]
with open(path,'rb') as f:
    digest = hashlib.sha256(f.read()).hexdigest()
assert digest == 'c9de617e962a17c4b174c9cfe163bdad75b2c933015898aa141038c65cc31c46'
print('sha256', digest)
with open(path,encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f,delimiter='\t'))
print('rows',len(rows))
ids=Counter((r['file_sha256'],r['block_idx'],r['track_idx']) for r in rows)
names=defaultdict(set); hashes=defaultdict(set)
for r in rows:
    names[r['file_name']].add(r['file_sha256']); hashes[r['file_sha256']].add(r['file_name'])
print('duplicate track IDs',sum(v-1 for v in ids.values()),'names with multiple hashes',sum(len(v)>1 for v in names.values()),'hashes with multiple names',sum(len(v)>1 for v in hashes.values()))
headline=Counter()
for r in rows:
    def score(a,b):
        x,y=value(r[a+'_q']),value(r[b+'_q'])
        return min(x,y) if x is not None and y is not None else Decimal('-Infinity')
    a,b=('d1','e2') if score('d1','e2')>=score('e1','d2') else ('e1','d2')
    headline['selected_'+a]+=1
    x,y=good(r,a),good(r,b)
    if x is not None and y is not None:
        headline['qualified']+=1
        if close(x,y): headline['hits']+=1
        if abs(x-y)==Decimal('0.15'): headline['boundary']+=1
print('headline',dict(headline))
assert (headline['qualified'], headline['hits']) == (204, 172)
for ocean in sorted(set(r['ocean'] for r in rows)):
 for direct,echo in [('d1','e2'),('d2','e1')]:
  for scope in ['file','block']:
    groups=defaultdict(list)
    for i,r in enumerate(rows):
        if r['ocean']==ocean:
            key=(r['file_sha256'],) if scope=='file' else (r['file_sha256'],r['block_idx'])
            groups[key].append(i)
    counts=Counter(); byfile=defaultdict(Counter); ref=defaultdict(Fraction)
    for key,indices in groups.items():
        candidates=[(i,good(rows[i],echo)) for i in indices if good(rows[i],echo) is not None]
        for i in indices:
            counts['rows']+=1
            q=good(rows[i],direct)
            if q is None: counts['query_bad']+=1; continue
            counts['query_good']+=1
            if len(candidates)<2: counts['pool_lt2']+=1; continue
            counts['eligible']+=1
            present=any(j==i for j,_ in candidates)
            counts['target_present' if present else 'target_absent']+=1
            result=classify(q,candidates,i)
            counts[result]+=1
            file=rows[i]['file_sha256']; byfile[file]['eligible']+=1
            if result=='correct': byfile[file]['correct']+=1
            if result in ('correct','wrong'):
                counts['accepted']+=1; ref[file]+=Fraction(1,len(indices))
            remaining=[(j,v) for j,v in candidates if j!=i]
            rival=sum(close(q,v) for _,v in remaining)==1
            counts['removal_unique']+=rival
            if present: counts['removal_present_unique']+=rival
    n=counts['eligible']; files=len(byfile)
    eq=sum(float(byfile[f]['correct']/byfile[f]['eligible']) for f in byfile)/files if files else 0
    expected=sum(float(ref[f]/byfile[f]['eligible']) for f in byfile)/files if files else 0
    totalref=sum(ref.values(),Fraction())
    print(ocean,direct+'->'+echo,scope,dict(counts),'files',files,'equal_file_yield',round(eq,6),'equal_file_random',round(expected,6),'pooled_random_count',str(totalref),'pooled_random_yield',round(float(totalref/n),6) if n else 0)
