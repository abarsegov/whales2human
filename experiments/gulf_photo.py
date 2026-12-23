"""GC-01. Python 3.12 with pypdf 6.21.4. Run in a private data directory."""
from collections import Counter
from datetime import datetime, timedelta
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import sys

from pypdf import PdfReader

urls = {
    'subset.json': 'https://api.obis.org/v3/occurrence?datasetid=90a3a911-2ac5-46f8-87a4-eaa6ae571421&scientificname=Physeter%20macrocephalus&fields=eventDate,eventTime,organismID,occurrenceID,eventID,catalogNumber,occurrenceRemarks,identificationRemarks,behavior,recordedBy,individualCount,license,fieldNumber,organismRemarks,verbatimEventDate&size=3000',
    'dataset.json': 'https://api.obis.org/v3/dataset/90a3a911-2ac5-46f8-87a4-eaa6ae571421',
    'gbif.json': 'https://api.gbif.org/v1/occurrence/search?dataset_key=d803fb46-e353-4a95-9bd7-49c19ebf7911&event_date=2003-06-14&limit=50',
    'swss.pdf': 'https://www.govinfo.gov/content/pkg/GOVPUB-I-cc57dd56686aa2aa23b9f299e600ae7b/pdf/GOVPUB-I-cc57dd56686aa2aa23b9f299e600ae7b.pdf',
}
if sys.argv[1:]==['--fetch']:
    for name,url in urls.items():
        if Path(name).exists():
            raise FileExistsError(name)
        subprocess.run(['curl','-q','-fsSL','--compressed','--proto','=https',
                        '--max-time','240','-o',name,url],check=True)


def read(name):
    return json.loads(Path(name+'.json').read_text(encoding='utf8'))


def stamp(r):
    a = datetime.fromisoformat(r['eventDate'])
    b = datetime.fromisoformat(r['verbatimEventDate'])
    assert a==b and a.tzinfo is None and a.time().isoformat()==r['eventTime']
    return (r['catalogNumber'],r['organismID'],a)


d = read('dataset')['results'][0]
assert d['id']=='90a3a911-2ac5-46f8-87a4-eaa6ae571421'
raw = read('subset')
rows = raw['results']
assert d['statistics']['Occurrence']==len(rows)==raw['total']==749
assert len(set(r['catalogNumber'] for r in rows))==749
day = '2003-06-14'
selected = [r for r in rows if r['eventDate'].startswith(day)]
obs = sorted(map(stamp,selected))
g = read('gbif')
assert g['count']==len(g['results'])==4
assert all(r['datasetKey']=='d803fb46-e353-4a95-9bd7-49c19ebf7911' for r in g['results'])
assert obs==sorted(map(stamp,g['results']))
assert not any(re.search(r'165[ab]',str(r),re.I) for r in selected)
print('catalogue',len(rows),'June 14 records',len(obs),'label frequencies',
      sorted(Counter(r[1] for r in obs).values()),'timestamps agree across indices')
pdf = Path('swss.pdf')
assert sha256(pdf.read_bytes()).hexdigest()=='ee740ad7c676d16adab745b82136bc024d39b93a9d91db8afd45109cf47d5fc8'
doc = PdfReader(pdf)
def page(n):
    return ' '.join(doc.pages[n+10].extract_text().split())


assert '3.2 D-tag Cruise 2003' in page(34) and '3.3 S-tag Cruise 2003' in page(55)
assert 'sw164a, sw167a & sw167b' in page(40)
assert 'Photos were obtained' in page(75)
tab = page(43)
assert 'Table 3.2.6' in tab and 'Time (UTC)' in tab
starts = [datetime.fromisoformat(day+'T'+t) for t in
          re.findall(r'sw165[ab] 06/14/2003 (\d\d:\d\d)',tab)]
assert len(starts)==2 and {x.strftime('%H:%M') for x in starts}=={'18:35','18:38'}
assert len(re.findall(r'0306140[12]SW165[AB] 3 20',page(52)))==2
print('D-tag photo list checked, June 14 tags in same group, later start UTC',max(starts).time())
# The following upper bound only needs the later start. No assumed stop can add an earlier row.
con = sqlite3.connect(':memory:')
con.execute('create table photos(label text, t text)')
con.executemany('insert into photos values (?,?)',[(r['organismID'],r['verbatimEventDate']) for r in rows])
for h in [0,5]:
    offset = timedelta(hours=h)
    after = [label for _,label,t in obs if t+offset>=max(starts)]
    expected = len(after),len(set(after))
    query = """select count(*), count(distinct label) from photos
               where date(t)=? and datetime(t,?)>=datetime(?)"""
    assert con.execute(query,(day,f'+{h} hours',max(starts).isoformat())).fetchone()==expected
    print('add hours',h,'records and labels at or after start',expected,
          'latest minus start seconds',int((max(r[2] for r in obs)+offset-max(starts)).total_seconds()))
    assert expected[1]<2
print('no two-label temporal support under either reading')
