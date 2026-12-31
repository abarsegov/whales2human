"""FL126. Compare directly grouped S429C events to the #5297 summary replay."""
from bisect import bisect_left
from collections import defaultdict
from hashlib import sha1,sha256
from itertools import permutations
from math import fsum
from pathlib import Path
import re
import runpy
from statistics import mean
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np

TREE = '78a081996c67239df27178f3bed317eab64bed8d'
PINS = {'towards-buzz/towards_buzz.py':'51676bf35d3bdde2ea92ceb8261ff733a8188a1f83336eaebc682a9a03a0e497',
        'buzz-hunt-control/score.py':'43008733b3b99befd4067833e0da8c1ed7281e329635d772ff7fcdc6dbb68bf7',
        'buzz-distance/score.py':'040d7ba20614240668e4556d0aaeb3772a89a22b398f734aea599063a0e333a9'}
SELECT = ('253b>a','253c>a','140b>a')
EPS = .00005


def load(path):
    with TemporaryDirectory(dir=path.parent) as temp:
        for name,digest in PINS.items():
            raw = subprocess.check_output(['git','show',TREE+':experiments/'+name])
            assert sha256(raw).hexdigest()==digest
            target = Path(temp)/name
            target.parent.mkdir(exist_ok=True)
            target.write_bytes(raw)
        src = runpy.run_path(str(Path(temp)/'buzz-distance/score.py'))
    base = src['base']
    data = base['read'](path)
    pairs = {}
    for date in base['DATES']:
        for a,b in permutations(base['parent']['NEAR'][date],2):
            pairs[a[-4:]+'>'+b[-1]] = base['build'](data,date,a,b)
    assert [len(p.at) for _,_,p in pairs.values()]==[63,32,51,27,40,41,93,93]
    return src,pairs


def hunts(w,t):
    result = np.zeros(len(t),int)
    for j,(lo,hi) in enumerate(zip(w.start,w.end),1):
        result[(lo<=t)&(t<=hi)] = j
    return result


def recount(a,b,p):
    g = np.arange(max(a.t[0],b.t[0])+70,min(a.t[-1],b.t[-1])-130,5)
    earlier = a.depth(g-5)
    now,later = b.depth(g),b.depth(g+60)
    left,right = hunts(a,g-5),hunts(b,g)
    ok = (left>0)&(right>0)&(right==hunts(b,g+60))
    ok &= g>=b.start[right-1]+60
    ok &= (now>=200)&(earlier>=200)&(np.abs(now-earlier)>=30)
    ok &= np.isfinite(later)&np.isfinite(b.past(g)).all(axis=1)
    ticks = list(g[ok])
    np.testing.assert_array_equal(ticks,p.g)
    index = []
    for end in a.buzz[:,1]:
        j = bisect_left(ticks,end+5)
        if j<len(ticks) and 0<=ticks[j]-(end+5)<5:
            index.append(j)
    np.testing.assert_array_equal(index,p.at)
    return left[ok],right[ok]


def centered(values,keys,at):
    cells = defaultdict(list)
    for j,k in enumerate(keys):
        cells[k].append(j)
    result = [None]*len(keys)
    for indices in cells.values():
        m = fsum(float(values[j]) for j in indices)/len(indices)
        for j in indices:
            result[j] = values[j]-m
    return np.array(result)[at]


def effects(a,b,p,weights=None,phase=False):
    ai,bi = recount(a,b,p)
    g = p.g
    d = a.depth(g-5)-b.depth(g)
    move = b.depth(g+60)-b.depth(g)
    fit = b.past(g)@b.w if weights is None else weights
    side = np.where(d>0,1,-1)
    panel = list(zip(ai,bi,side))
    if phase:
        panel = [(*k,int((t-b.start[k[1]-1])//300)) for t,k in zip(g,panel)]
    signed = (move-fit)*side
    # Extra signed progress minus double the difference in overshoot.
    distance = signed-2*(np.maximum(0,move*side-abs(d))-np.maximum(0,fit*side-abs(d)))
    np.testing.assert_allclose(distance,abs(fit-d)-abs(move-d),rtol=0,atol=1e-8)
    return bi[p.at],np.column_stack([centered(z,panel,p.at) for z in (distance,signed)])


def reference(src,a,b,p,ids,values):
    table = src['endpoints'](a,b,p)
    groups = src['base']['strata'](a,b,p.g)[2]
    expected = table[p.at]-src['matched'](table,groups,p.at)
    np.testing.assert_allclose(expected[:,[1,0]],values,rtol=0,atol=1e-7)
    np.testing.assert_array_equal(ids,np.searchsorted(b.start,b.hunt(p.g[p.at]))+1)


def grouped(panel,j):
    return {k:{int(n):(int(sum(h==n)),float(v[h==n,j].mean())) for n in np.unique(h)}
            for k,(h,v) in panel.items()}


def direction(data,case_weight=True):
    if not case_weight:
        return mean(v for _,v in data.values())
    return fsum(n*v for n,v in data.values())/sum(n for n,_ in data.values())


def forecast(groups,key,case_weight=True):
    return mean(direction(groups[k],case_weight) for k in SELECT if k[:3]!=key[:3])


def checkfile(p):
    raw = p.read_bytes().replace(b'\r\n',b'\n')
    assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='088c82ced7537d6518fbd0e6f394737fd14fb8cb'
    published = {}
    for line in raw.decode().splitlines():
        if line in ('D','S'):
            endpoint = line
        elif line.startswith(' '):
            j,n,value,gain = re.findall(r'[+-]?\d+\.?\d*',line)
            cell[int(j)] = int(n),float(value),float(gain)
        elif line:
            key,rest = line.split(' ',1)
            nums = [float(v) for v in re.findall(r'[+-]?\d+\.?\d*',rest)]
            assert len(nums)==11
            cell = {}
            published[endpoint,key] = nums,cell
    assert len(published)==16
    return published


def verify(panel,published):
    for j,label in enumerate(('D','S')):
        summary = grouped(panel,j)
        max_diff,seen,ok = 0.,0,True
        for k,hunts_k in summary.items():
            numbers,check = published[label,k]
            assert hunts_k.keys()==check.keys()
            m,pred,zero,added,gain,bound,weighted,lo,hi,largest,omit = numbers
            expected = forecast(summary,k)
            assert abs(direction(hunts_k)-m)<=EPS+1e-9
            assert float(f'{direction(hunts_k):.4f}')==m
            reported = mean(published[label,k2][0][0] for k2 in SELECT if k2[:3]!=k[:3])
            failure = abs(expected-pred)>EPS+1e-9
            print('display',label,k,'raw %.10f training means %.10f printed %.4f'%(expected,reported,pred),
                  'absolute difference %.10f'%abs(expected-pred),'first rule failed',failure)
            assert abs(expected-reported)<=EPS+1e-9 and abs(reported-pred)<=EPS+1e-9
            assert float(f'{reported:.4f}')==pred
            diffs = {}
            total = sum(n for n,_ in hunts_k.values())
            for h,(n,value) in hunts_k.items():
                size,approx,delta = check[h]
                assert n==size
                error = (2*total-n)*EPS/n
                assert abs(value-approx)<=error+EPS+1e-9
                diffs[h] = abs(value)-abs(value-expected)
                assert abs(delta-diffs[h])<=2*error+2*EPS+1e-9
                max_diff = max(max_diff,abs(value-approx))
                seen += 1
            estimated = mean(diffs.values())
            base = mean(abs(v) for _,v in hunts_k.values())
            weighted_raw = fsum(v*hunts_k[h][0] for h,v in diffs.items())/total
            leave = {h:mean(v for n,v in diffs.items() if n!=h) for h in diffs}
            worst = max(sorted(hunts_k),key=lambda x:hunts_k[x][0])
            assert worst==largest and estimated*gain>0
            assert max(abs(base-zero),abs(base-estimated-added),abs(estimated-gain))<=bound+EPS+1e-6
            assert max(abs(leave[worst]-omit),abs(min(leave.values())-lo),
                       abs(max(leave.values())-hi),abs(weighted_raw-weighted))<=bound+EPS+1e-6
            print(label,k,total,len(hunts_k),'zero, added, equal gain, weighted gain, leave range',
                  *('%+.7f'%u for u in (base,base-estimated,estimated,weighted_raw,min(leave.values()),max(leave.values()))))
            if k in SELECT:
                ok &= estimated>0
        print(label,'all selected win',ok,'direction-hunt cells',seen,
              'max abs discrepancy to printed hunt contrast m','%.8f'%max_diff)


def main(args):
    raw,published = map(Path,args)
    printed = checkfile(published)
    src,pairs = load(raw)
    panel = {}
    for key,(a,b,p) in pairs.items():
        ids,vals = effects(a,b,p)
        reference(src,a,b,p,ids,vals)
        panel[key] = (ids,vals)
    assert sum(len(v) for v,_ in panel.values())==440
    verify(panel,printed)
    print('verified 440 cases, grids, anchors, strata, hunt labels and forecast signs')


if __name__=='__main__':
    main(sys.argv[1:])
