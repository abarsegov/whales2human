"""PF-01. Arguments photos.xlsx S19A.csv S06_directory [...]"""
import csv
from collections import Counter,defaultdict
from datetime import datetime,timedelta
from hashlib import sha256
from math import ceil,floor
from pathlib import Path
from statistics import median
import sys

import numpy as np
from openpyxl import load_workbook
from openpyxl.utils.datetime import from_excel
from scipy.io import loadmat

PINS = {
    'sw091a':'f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e',
    'sw091b':'b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853',
    'sw078a':'d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c',
    'sw078b':'d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef',
    'sw078c':'88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704',
}


def photos(book,day):
    assert sha256(book.read_bytes()).hexdigest()=='10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f'
    x = load_workbook(book,read_only=True,data_only=True)
    lines = x.worksheets[0].values
    keys = list(next(lines))
    marks = defaultdict(list)
    for values in lines:
        r = dict(zip(keys,values))
        if not r['IDN'] or not str(r['Part']).upper().startswith('F'):
            continue
        date = r['DateTime']
        if not isinstance(date,datetime):
            date = from_excel(float(date))
        if date.date()==day:
            s = round((date-datetime.combine(day,datetime.min.time())).total_seconds())
            marks[str(int(float(r['IDN'])))].append(s)
    x.close()
    out = {}
    for animal,times in marks.items():
        times.sort()
        out[animal] = [v for j,v in enumerate(times) if not j or v-times[j-1]>=120]
    return out


def depth(tag,dirs):
    name = 'sw15_'+tag[2:]+'prh10.mat'
    path = next(d/name for d in dirs if (d/name).is_file())
    assert sha256(path.read_bytes()).hexdigest()==PINS[tag]
    data = loadmat(path,variable_names=['p','fs'])
    z = np.nan_to_num(data['p'].ravel().astype(float))
    fs = float(data['fs'].item())
    # Every long excursion from the surface has just one last shallow sample.
    shallow, = np.where(z<10)
    deep, = np.where(z>100)
    prev = np.searchsorted(shallow,deep)-1
    return shallow[np.unique(prev[prev>=0])]/fs


def inputs(paths,tags):
    book,table,*dirs = paths
    assert sha256(table.read_bytes()).hexdigest()=='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
    day = datetime.strptime('2015'+tags[0][2:5],'%Y%j').date()
    pics = photos(book,day)
    anchor = {}
    credit = defaultdict(Counter)
    with table.open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            k = r['Tag']
            if k not in tags or r['TagOnTime'].count(':')!=2:
                continue
            anchor[k] = sum(int(float(v))*scale for v,scale in zip(r['TagOnTime'].split(':'),(3600,60,1)))
            if r['Focal'] not in ('','0','0.0'):
                credit[k][r['IDN']] += 1
    events = {k:pics.get(str(int(float(credit[k].most_common(1)[0][0]))),[]) for k in tags}
    return anchor,events,{k:depth(k,dirs) for k in tags}


def opportunities(times,events,starts):
    out = {}
    for k,v in times.items():
        for j,q in enumerate(events[k]):
            u = q-starts[k]
            if min(abs(v[0]+h-u) for h in (0,3600))<40000 and any(v[0]-1800<=u-h<=v[-1]+1800 for h in (0,3600)):
                out[k,j] = v-u
    return out


def matches(pts,h,offset):
    out = {}
    for key,v in pts.items():
        i = int(np.argmin(abs(v+h-offset)))
        if abs(v[i]+h-offset)<=5:
            out[key] = (i,v[i])
    return out


def solve(pts):
    counts = {}
    for h in (0,3600):
        # Union per photograph first to count it at most once.
        diff = np.zeros(1202,dtype=int)
        for v in pts.values():
            end = -601
            for r in v+h:
                a,b = max(-600,end+1,ceil(r-5)),min(600,floor(r+5))
                if a<=b:
                    diff[a+600] += 1
                    diff[b+601] -= 1
                    end = b
        counts[h] = diff.cumsum()[:-1]
    profile = np.maximum(counts[0],counts[3600])
    best = int(max(profile))
    grid = np.flatnonzero(profile==best)-600
    close = min(grid,key=abs)
    o = round(median(list(map(int,grid[abs(grid-close)<=10]))))
    h = 3600 if counts[3600][o+600]>counts[0][o+600] else 0
    selected = matches(pts,h,o)
    other = max(n for i,n in enumerate(profile) if abs(i-600-o)>20)
    brute = max(len(matches(pts,s,z)) for s in (0,3600) for z in range(-600,601))
    assert best==brute==len(selected)
    return h,o,selected,int(other)


if __name__=='__main__':
    tags = ['sw091a','sw091b']
    a,b = tags
    on,events,raw = inputs(list(map(Path,sys.argv[1:])),tags)
    true = {a:on[a],b:on[a]+2011.47}
    for step in (0,11.23,11.2,11.27):
        times = {a:raw[a]+step*(raw[a]>6432),b:raw[b]}
        pts = opportunities(times,events,true)
        h,o,sel,other = solve(pts)
        residuals = [round(v+on[k]-true[k]) for (k,j),(i,v) in sel.items()]
        counts = [sum(k==t for k,j in pts) for t in tags]
        fits = [sum(k==t for k,j in sel) for t in tags]
        if not step:
            print('baseline',counts,fits,other,residuals)
            assert (counts,fits,other,residuals)==([6,1],[5,0],2,[-3450,-3451,-3451,-3451,-3451])
            base = h,o,sel,pts
        fixed = matches(pts,*base[:2])
        keyset = lambda d: {(k,j,i) for (k,j),(i,v) in d.items()}
        before = sum(raw[a][i]<=6432 for (k,j),(i,v) in sel.items() if k==a)
        print('step',step,'hour offset',h,o,'opportunities changed',len(set(pts)^set(base[3])),
              'fits',fits,'a before after',before,fits[0]-before,
              'distinct dives',len({(k,i) for (k,j),(i,t) in sel.items()}),
              'runner',other,'changed links',len(keyset(sel)^keyset(base[2])),
              'fixed fits',len(fixed),'residuals',residuals)
