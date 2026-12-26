"""Standalone audit of recording metadata. No downstream scoring."""
from collections import Counter, defaultdict
import csv
import hashlib
from pathlib import Path
from statistics import median
import sys
from tempfile import TemporaryDirectory

stage, script, table, dialogues = sys.argv[1:]
if not __debug__ or stage not in ('source', 'audit', 'all'):
    raise ValueError('enable assertions and choose source, audit or all')
code = Path(script).read_bytes().replace(b'\r\n', b'\n')
assert hashlib.sha256(code).hexdigest() == 'aad962b00441481c9aa7e97fa4b649fdbfc2a56416acc2a896a8f9fad350f7bb'
old = b'for name in ("Tag", "REC", "Bout", "Unit", "UnitNum", "Date", "TagOnTime"):'
new = old.replace(b'"TagOnTime"', b'"TagOnTime", "Name"')
assert code.count(old) == 1


def load(src):
    ns = {'__name__': 'generator'}
    exec(compile(src, script, 'exec'), ns)
    return ns


gen = load(code)
retag = gen['table'](table, gen['RETAG'])
dialog = gen['table'](dialogues, gen['DIALOGUES'])
head, raw, _ = retag
tag, name, focal, key, cat = map(head.index, ['Tag','Name','Focal','codaNUM2018','pair_category'])
bytag = defaultdict(set)
focaltags = set()
for r in raw:
    bytag[r[tag]].add(r[name])
    if r[focal] == '1.0':
        focaltags.add(r[tag])
assert all(len(group)==1 and '' not in group for group in bytag.values())
host = {t:next(iter(group)) for t,group in bytag.items()}
counts = Counter(host.values())
origin = {r[key]:r[name] for r in raw}
assert len(origin) == len(raw) and '' not in origin
print('VM-01 rows, tags, tag/name pairs, names, names on >1 tag, tags without focal',
      len(raw),len(bytag),sum(map(len,bytag.values())),len(counts),
      sum(v>1 for v in counts.values()),len(set(bytag)-focaltags))
assert all(host[r[tag]]==r[name] for r in raw if r[focal]=='1.0')


def unchanged(api):
    found = api['codas'](retag,dialog)
    api['move'](found,'none',1,api['families'](retag))
    tables = api['tables'](retag,dialog,found)
    with TemporaryDirectory() as folder:
        for k,src,path in [('retag',retag,table),('dialogues',dialog,dialogues)]:
            out = Path(folder)/k
            api['write'](out,*tables[k],src[2])
            assert out.read_bytes() == Path(path).read_bytes()
    print('none S19A and S01 byte exact')


unchanged(gen)
if stage=='source':
    sys.exit(0)

def regroup(rows):
    # Re-read the serialized CSV, ignoring row order and coda keys.
    with TemporaryDirectory() as folder:
        out = Path(folder)/'retag.csv'
        gen['write'](out,head,rows,retag[2])
        with out.open(encoding='utf-8',newline='') as f:
            bins = Counter((r['Tag'],r['Name']) for r in csv.DictReader(f))
    allowed = {(r[tag],r[name]) for r in raw}
    return sum(n for pair,n in bins.items() if pair not in allowed)


def count(rows):
    assert len(rows)==len(raw) and {r[key] for r in rows}==set(origin)
    assert {r[tag] for r in rows}==set(host)
    bad = {i for i,r in enumerate(rows) if r[name]!=host[r[tag]]}
    mislabeled_focal = sum(rows[i][focal]=='1.0' for i in bad)
    pairs = []
    for i,r in enumerate(rows):
        if r[cat]:
            j = int(float(r[head.index(r[cat])]))
            assert j==i+1 and r[tag]==rows[j][tag]
            assert {r[focal],rows[j][focal]}=={'1.0','0.0'}
            pairs.append((i,j))
    groups = defaultdict(set)
    for r in rows:
        groups[r[tag]].add(r[name])
    assert len(bad)==regroup(rows)
    values = (len(bad),mislabeled_focal,sum(len(s)>1 for s in groups.values()),
              sum(i in bad or j in bad for i,j in pairs),len(pairs),
              sum(len(s)-1 for s in groups.values()),
              sum(origin[r[key]]!=r[name] for r in rows))
    return bad,values


def reconcile(before, after, bad):
    # Same generated moves, separate rendering code with a one-field change.
    assert before['dialogues']==after['dialogues']
    h,rows = before['retag']
    h2,revised = after['retag']
    assert h==h2==head and len(rows)==len(revised)
    for i,(a,b) in enumerate(zip(rows,revised)):
        assert (a[name]!=b[name])==(i in bad)
        assert a[:name]==b[:name] and a[name+1:]==b[name+1:]
        assert b[name]==host[b[tag]]
    assert regroup(revised)==0


fixed = load(code.replace(old,new)) if stage=='all' else None
if fixed:
    unchanged(fixed)
print('VM-02 world seed mismatches focal_mismatches multi_name_tags touched_pairs',
      'total_pairs extra_tag_name_combinations different_from_origin')
for world in ('turned','family','all'):
    found = gen['codas'](retag,dialog)
    stats = []
    for seed in range(10001,10021):
        gen['move'](found,world,seed,gen['families'](retag))
        before = gen['tables'](retag,dialog,found)
        bad,nums = count(before['retag'][1])
        stats.append(nums)
        print(world,seed,*nums)
        if fixed:
            reconcile(before,fixed['tables'](retag,dialog,found),bad)
    print('summary',world,'min/median/max',*[
        f'{min(x)}/{median(x):g}/{max(x)}' for x in zip(*stats)])
if fixed:
    print('VM-03 all 60 matched renders PASS, S01 unchanged, only bad Name cells changed, zero left')
