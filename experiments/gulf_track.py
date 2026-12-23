"""GC-02. Use swss.pdf from gulf_photo.py in the working directory."""
from datetime import datetime,timedelta
from hashlib import sha256
from pathlib import Path
import re

from pypdf import PdfReader


pdf = Path('swss.pdf')
assert sha256(pdf.read_bytes()).hexdigest()=='ee740ad7c676d16adab745b82136bc024d39b93a9d91db8afd45109cf47d5fc8'
doc = PdfReader(pdf)
pages = [' '.join(p.extract_text().split()) for p in doc.pages]
assert len(pages)==160
refs = [n-10 for n,p in enumerate(pages) if re.search(r'(?:sw|sw03_|SW)165[ab]',p,re.I)]
print('printed pages with explicit focal codes',refs)
assert refs==[42,43,52,89]
for page,needle in [(38,'VHF reception was very intermittent'),(39,'Western Neptune'),
                    (40,'GIS display'),(42,'active releasing'),(88,'tag sensor measurements'),
                    (89,'sw03_165a/b')]:
    assert needle in pages[page+10]
tags = re.findall(r'sw165([ab]) 06/14/2003 (\d\d:\d\d) [0-9.]+ [0-9.]+ ~(\d+):(\d+)\*',pages[53])
assert [r[0] for r in tags]==['a','b']
intervals = []
for _,stamp,h,m in tags:
    a = datetime.fromisoformat('2003-06-14T'+stamp)
    intervals.append((a,a+timedelta(hours=int(h),minutes=int(m))))
first,last = max(x for x,_ in intervals),min(y for _,y in intervals)
assert first<last
print('nominal common UTC',first,last)
left = re.search(r'recovered at (\d+:\d+) CDT on June 14',pages[89]).group(1)
right = re.search(r'June 15, the probe was re-deployed.*?turned on at (\d+:\d+) CDT',pages[90]).group(1)
def utc(day,stamp):
    h,m = map(int,stamp.split(':'))
    return datetime(2003,6,day,h,m)+timedelta(hours=5)


before,after = utc(14,left),utc(15,right)
print('recorder recovered and next switched on UTC',before,after)
for minutes in (0,60):
    pad = timedelta(minutes=minutes)
    distances = (first-pad-before,after-last-pad)
    values = [int(x.total_seconds()/60) for x in distances]
    print('padding minutes',minutes,'earlier and later separation minutes',values)
    assert min(values)>0
