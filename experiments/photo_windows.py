"""Sound-blind PF-04. python photo_windows.py photos.xlsx"""
from bisect import bisect_right
from collections import defaultdict
from datetime import datetime
from hashlib import sha256
from pathlib import Path
import sys
from openpyxl import load_workbook
from openpyxl.utils.datetime import from_excel

WEAR = {'2014-04-16':[5720,5719],'2014-04-24':[5979,5987],'2014-04-29':[6052,5759],
        '2015-03-02':[5586],'2015-03-19':[5151,5133,6070],'2015-03-26':[5151],
        '2015-03-31':[5560,5151],'2015-04-01':[5759,5726],'2015-04-07':[5759],
        '2015-04-10':[5981,5979]}

def read(book,allow_unknown=False):
    assert sha256(book.read_bytes()).hexdigest()=='10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f'
    x = load_workbook(book,read_only=True,data_only=True)
    rows = x.worksheets[0].values
    keys = list(next(rows))
    fluke,other = defaultdict(list),defaultdict(list)
    for row in rows:
        r = dict(zip(keys,row))
        date = r['DateTime']
        if not date or not r['IDN'] or (not allow_unknown and not r['Part']): continue
        if not isinstance(date,datetime): date = from_excel(float(date))
        d = date.date().isoformat()
        if d not in WEAR: continue
        i = int(float(r['IDN']))
        if not i: continue
        t = round((date-datetime.combine(date.date(),datetime.min.time())).total_seconds())
        group = fluke if str(r['Part']).upper().startswith('F') else other
        group[d,i].append(t)
    x.close()
    events = defaultdict(list)
    for (d,i),times in fluke.items():
        times.sort()
        for j,t in enumerate(times):
            if j and t-times[j-1]<120: continue
            seen = any(60<=t-s<=300 for s in other[d,i])
            events[d].append((t,i,seen))
    return events

def pack(times,width=300):
    v = sorted(times)
    last = -10**9
    n = 0
    dp = [0]
    for j,t in enumerate(v):
        if t-last>=width:
            n += 1
            last = t
        dp.append(max(dp[-1],1+dp[bisect_right(v,t-width,0,j)]))
    assert dp[-1]==n
    return n

def count(d,events):
    all_times = [t for t,i,s in events]
    wearer = [t for t,i,s in events if i in WEAR[d]]
    other = [(t,s) for t,i,s in events if i not in WEAR[d]]
    times = [t for t,s in other]
    apart = [t for t in times if all(abs(t-u)>300 for u in wearer)]
    seen = [t for t,s in other if s]
    return [len(times),pack(times),pack(times,60),pack(times,600),
            len(apart),pack(apart),len(seen),pack(seen),pack(all_times)]

if __name__=='__main__':
    events = read(Path(sys.argv[1]))
    print('day candidates max300 max60 max600 apart apart300 seen seen300 includingWearers300')
    out = []
    for d in WEAR:
        out.append(count(d,events[d]))
        print(d,*out[-1])
    print('total',*map(sum,zip(*out)))
    print('drop largest per column',*[sum(v)-max(v) for v in zip(*out)])
