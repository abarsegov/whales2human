"""GC-03. Use alongside the GC-01 report. Python 3.12 and pypdf 6.21.4."""
from collections import Counter,defaultdict
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import sys

from pypdf import PdfReader


url = 'https://api.openalex.org/works?filter=type%3Adataset%2Ctitle.search%3APhyseter%20macrocephalus%20Depth%20Profile&per_page=100&select=id,title,locations,abstract_inverted_index'
if sys.argv[1:]==['--fetch']:
    if Path('family.json').exists():
        raise FileExistsError('family.json')
    subprocess.run(['curl','-q','-fsSL','--compressed','--proto','=https','--max-time','120',
                    '-o','family.json',url],check=True)
d = json.loads(Path('family.json').read_text(encoding='utf8'))
assert d['meta']['count']==len(d['results'])
pdf = Path('swss.pdf')
assert sha256(pdf.read_bytes()).hexdigest()=='ee740ad7c676d16adab745b82136bc024d39b93a9d91db8afd45109cf47d5fc8'
pages = PdfReader(pdf).pages
assert 'Sensor sampling-rate was 50 Hz' in ' '.join(pages[50].extract_text().split())
table = ' '.join(pages[53].extract_text().split())
types = dict(re.findall(r'sw(\d{3}[ab]) 06/\d+/2003 .*? ([12]) (?:32|96)\b',table))
assert len(types)==11 and types['165a']==types['165b']=='2'
rows = []
cites = defaultdict(set)
obs = Counter()
for r in sorted(d['results'],key=lambda x:x['id']):
    work = r['id'].split('/')[-1]
    title = r['title']
    day,letter = re.search(r'(\d+/\d+/\d+) Animal ([a-z])',title,re.I).groups()
    key = datetime.strptime(day,'%m/%d/%Y').strftime('sw%y_%j')+letter.lower()
    abstract = ' '.join(w for _,w in sorted((i,w) for w,index in
                         (r['abstract_inverted_index'] or {}).items() for i in index))
    rate = re.search(r'Original Sampling Rate: ([\d.]+)',abstract)
    hz = rate[1] if rate else '?'
    ids = []
    for loc in r['locations']:
        path = loc['landing_page_url']
        handle = re.search(r'/1912/(\d+)',path)[1]
        cites[handle].add((work,key))
        method = loc['id'].split(':')[0]
        ids.append(method+'='+handle)
        rows.append((work,key,handle,method))
        file = re.search(r'(sw\d\d_\d{3}[a-z])depth[.]txt',path,re.I)
        if file and file[1].lower()!=key:
            print('filename mismatch',work,key,handle,file[1])
    if 'Gulf of Mexico' in title:
        obs['gulf'] += 1
        if key.startswith('sw03_'):
            kind = types[key[5:]]
            obs[kind,hz] += 1
            print('Gulf 2003',work,key,'type',kind,'abstract Hz',hz,*ids)
dups = {h for h,items in cites.items() if len(items)>1}
for h in sorted(dups):
    print('shared',h,*[w+'='+k for w,k in sorted(cites[h])])
con = sqlite3.connect(':memory:')
con.execute('create table src(work text, tag text, handle text, method text)')
con.executemany('insert into src values (?,?,?,?)',rows)
assert dups=={h for h, in con.execute('select handle from src group by handle having count(distinct work)>1')}
print('works, locations, unique handles, multi-work handles, Gulf',len(d['results']),len(rows),
      len(cites),len(dups),obs['gulf'])
print('Gulf 2003 counts by field type and original rate',dict(obs))
