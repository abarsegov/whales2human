"""Audit relative timing using deposited elapsed seconds and UTC representations."""
import gzip
import struct
from collections import defaultdict
from contextlib import redirect_stdout
from dataclasses import replace
from hashlib import sha256
from io import StringIO
from pathlib import Path
import runpy
import sys

import numpy as np


if not __debug__:
    raise ValueError('assertions required')
phase,parent,early,late,events = sys.argv[1:]
assert phase in ('clocks','all')
parent = Path(parent)/'experiments'
for name,expected in {
    'buzz-side/clock.py':'b5521ff532d90894988673e1fc50a1ab060fb585ff444f2c5a5f9d534bc878d8',
    'buzz-side/check.py':'15146bbb516bb19322f9c5a5799ed8ad0a5c7213f668eeab04e14b2afd576dc7',
    'buzz-side/score.py':'0b16ddaedc655669e0148cfb17e2caac0752423da3a6479a235b32bab28fe30b',
    'buzz-within/score.py':'56712379106c6067cdf9b1f991883dc7903d9ac17e6327a3efd2e7665c22e821',
    'buzz-direction/score.py':'94be97fc5e54218378c7e66dc8e76514d505f4cfdeccd59acbb6ecde3c70d831',
}.items():
    src = (parent/name).read_bytes().replace(b'\r\n',b'\n').rstrip()+b'\n'
    assert sha256(src).hexdigest()==expected,name
p = runpy.run_path(str(parent/'buzz-side/clock.py'))
s,pairs = p['SCORE'],p['PAIRS']


class Files:
    def __truediv__(self,file):
        return Path({'Manuscript_mtab_etab.Rd':early,'Supplementary_data.Rdata':late}[file])


def quiet(fn,*args):
    with redirect_stdout(StringIO()):
        return fn(*args)


raw = s['parent']['source']['read'](Files(),False)
starts = p['read_starts'](Path(events))
tags = raw.copy()
for k,series in starts.items():
    tags[k] = p['rebin'](raw[k],[t for _,t in series])
    x,y = raw[k].mark,tags[k].mark
    assert np.array_equal(np.isnan(x),np.isnan(y))
    assert not np.any((x==1)&(y==0))
    assert int(((x==0)&(y==1)).sum())=={'244a':140,'255b':117}.get(k,0)
train = s['design']([(names,quiet(s['windows'],raw,names)) for names in s['EARLY'].values()])
assert len(train)==1458

names = pairs['241']
check = p['CHECK']
fitting = check['samples'](tags,check['TRAIN'])
keys = check['samples'](tags,{'241':names})[0]
roster = defaultdict(list)
edge = {}
for column,k in enumerate(names,1):
    series = tags[k]
    minute_id = {int(v):i for i,v in enumerate(series.row)}
    origin = int(series.t[0])*100
    fixed = set()
    near = defaultdict(list)
    for event,t in starts[k]:
        left,r = divmod(t-origin,60000)
        if 1000<=r<59000:
            fixed.add(left)
            continue
        b = -r if r<1000 else 60000-r
        assert -1000<b<=1000
        index = left if b<=0 else left+1
        edge[event] = (k,t,event,b)
        for m in (index-1,index):
            near[m].append(event)
    for i,ids in enumerate(keys):
        used = {minute_id[ids[column]]-j for j in (0,2,3,4,5,6)}
        for m in used-fixed:
            roster[i].extend(near[m])
order = sorted(edge[e] for e in set().union(*roster.values()))
n = len(order)
assert n==21 and len(keys)==503


def block(f,at,last):
    f.seek(at)
    data = f.read(last-at)

    def vec(pos,n):
        flag,count = struct.unpack_from('>II',data,pos-at)
        assert flag & 255==14 and count==n
        return np.frombuffer(data,'>f8',count=n,offset=pos-at+8)

    def strings(pos,n):
        flag,count = struct.unpack_from('>II',data,pos-at)
        assert flag & 255==16 and count==n
        cursor = pos-at+8
        for _ in range(n):
            flag,size = struct.unpack_from('>Ii',data,cursor)
            assert flag & 255==9 and 0<=size<256
            cursor += 8
            yield data[cursor:cursor+size].decode()
            cursor += size
    return vec,strings


with gzip.open(events) as stream:
    vec,strings = block(stream,177151528,230738000)
    fields = list(strings(230734150,182))
    assert [fields[i-1] for i in (1,2,3,7)]==['datetime','Deploy','sfromtot','depth_first']
    deploy = np.asarray(list(strings(177450028,37301)))
    utc,seconds,depth = [vec(pos,37301) for pos in (177151536,178084153,179277817)]
    vec,strings = block(stream,527381899,534990000)
    fields = list(strings(534988661,17))
    assert fields[:5]==['ind','sfromtot','GMTtime','duration','label']
    elapsed,stamp = [vec(pos,53567) for pos in (527596981,528025525)]


def clock(label,utc,elapsed):
    delta = utc-elapsed
    index = np.argsort(utc)
    assert np.isfinite(delta).all()
    print(label,'rows',len(index),'range and last-first us',
          '%.6f %.6f'%(np.ptp(delta)*1e6,(delta[index[-1]]-delta[index[0]])*1e6))
    return delta


print('CT-01 native and UTC keys')
complete = True
links = {}
for col,k in enumerate(names,1):
    idx = np.flatnonzero(deploy=='sw19_'+k)
    event = np.array([e-1 for e,t in starts[k]])
    assert [int(x) for x in np.rint(1000*stamp[event])]==[t for e,t in starts[k]]
    event_offsets = clock(k+' buzz',stamp[event],elapsed[event])
    lookup = defaultdict(list)
    if len(idx):
        offsets = clock(k+' minute',utc[idx],seconds[idx])
        print(k,'all event minus minute offset range, ms %.6f %.6f'%
              ((event_offsets.min()-offsets.max())*1000,
               (event_offsets.max()-offsets.min())*1000))
        for j in idx:
            lookup[round(1000*float(utc[j]))].append(int(j))
    tag = tags[k]
    position = {int(r):i for i,r in enumerate(tag.row)}
    target = np.array([position[key[col]] for key in keys])
    used = np.unique(target[:,None]-[0,2,3,4,5,6])
    assert len(used)==675
    rows = [lookup[int(tag.t[i])*100] for i in used]
    missing = sum(len(v)==0 for v in rows)
    duplicate = sum(len(v)>1 for v in rows)
    matches = [(i,v[0]) for i,v in zip(used,rows) if len(v)==1]
    unknown = sum(not np.isfinite(tag.z[i]+depth[j]) for i,j in matches)
    conflicts = sum(abs(tag.z[i]-depth[j])>1e-6 for i,j in matches)
    jumps = sum(abs(seconds[b]-seconds[a]-60)>1.e-6
                for (i,a),(h,b) in zip(matches,matches[1:]) if h==i+1)
    print(k,'used unique missing duplicate depth-missing depth-conflict spacing-break',
          len(used),len(matches),missing,duplicate,unknown,conflicts,jumps)
    if any([missing,duplicate,unknown,conflicts,jumps]):
        complete = False
    links[k] = (used,np.array([v for i,v in matches],int),event)
print('valid for elapsed comparison',bool(complete))
if phase=='clocks':
    sys.exit(0)

print('CT-02 nominal scoring')
for method in (['UTC','elapsed','elapsed-ms'] if complete else ['UTC']):
    trial = tags.copy()
    for k in names:
        used,mapped,event = links[k]
        tag = tags[k]
        relevant = np.array([e-1 for name,t,e,b in order if name==k])
        def occupancy(subset,variant):
            if variant=='UTC-ms':
                t = 100*tag.t[used]
                e = np.rint(1000*stamp[subset]).astype(np.int64)
                stop = t+60000
            elif variant=='UTC':
                t,e = tag.t[used]/10,stamp[subset]
                stop = t+60
            elif variant=='elapsed':
                t,e = seconds[mapped],elapsed[subset]
                stop = t+60
            else:
                t = np.rint(1000*seconds[mapped]).astype(np.int64)
                stop = np.rint(1000*(seconds[mapped]+60)).astype(np.int64)
                e = np.rint(1000*elapsed[subset]).astype(np.int64)
            return (t[:,None]<=e[None,:])&(e[None,:]<stop[:,None])
        membership = occupancy(event,method)
        nominal = occupancy(event,'UTC-ms')
        assert (nominal.any(axis=1)==tag.mark[used]).all()
        mark = tag.mark.copy()
        mark[used] = membership.any(axis=1)
        switched = (occupancy(relevant,method)!=occupancy(relevant,'UTC-ms')).any(axis=0)
        print(method,k,'altered flags, changed memberships all/relevant',
              int(np.sum(mark[used]!=tag.mark[used])),
              int((membership!=nominal).any(axis=0).sum()),int(switched.sum()),'of',len(switched))
        trial[k] = replace(tag,mark=mark)
    sample = check['samples'](trial,check['TEST'])
    prediction,_ = check['forecast'](fitting,sample)
    logit = np.log(prediction)-np.log1p(-prediction)
    y = sample[2]
    loss = np.logaddexp(0,(logit[:,:,0]-logit[:,:,1])*(1-2*y[:,:1]))
    gains = []
    singles = 0
    for group,groupnames in pairs.items():
        one = (y.sum(axis=1)==1)&np.array([key[0]==group for key in sample[0]])
        assert one.sum()>=20
        singles += int(one.sum())
        z = loss[one].mean(axis=0)
        g = z[:2]-z[2]
        nominal = quiet(s['windows'],trial,groupnames)
        scores = s['forecast'](train,groupnames,nominal)[0]
        other = s['scores'](scores,np.asarray([r[4] for r in nominal]))[2].mean(axis=1)
        np.testing.assert_allclose(g,other[:2]-other[2],atol=1.e-9,rtol=0)
        gains.append(g)
    print(method,'singles',singles,'241 C-F, means H-F C-F',
          *['%+.9f'%a for a in (gains[0][1],*np.mean(gains,axis=0))],
          'wins',int((np.array(gains)[:,1]>0).sum()))
print('independent forecast checks PASS')
