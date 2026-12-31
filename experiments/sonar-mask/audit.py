"""FL166. Reproduce #4917 and inspect inclusion and session fields separately."""
from collections import Counter
from hashlib import sha1
from pathlib import Path
import subprocess,sys,warnings
from types import ModuleType

import numpy as np
import rdata

FIELDS = ['SEL_max_incr','SL_hrange_min','prev_hrange','prev_hrange_post','NS','TS']
INF = np.iinfo(np.int64).max


def blob(data):
    return sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()


def inputs(file,root):
    raw = file.read_bytes().replace(b'\r\n',b'\n')
    assert blob(raw)=='cf588af19a4bcf176c1329bcfb5dbd694086b006'
    p = ModuleType('brake')
    p.__file__ = str(Path(__file__).resolve().with_name('score.py'))
    exec(compile(raw,'score.py','exec'),p.__dict__)
    loader = subprocess.check_output(['git','show',p.PIN+':experiments/joint-feeding-state/loader.py'],
                                     cwd=Path(__file__).resolve().parents[2])
    assert blob(loader)=='b068b057bb47d8dec324870a9c8f7f290f5f6a2b'
    tables,groups = p.inputs(root)
    return p,tables,groups


def reproduce(p,tables,groups):
    res = p.summarize(p.run(tables,groups))
    base = res['primary']
    attempts = sum(v['candidates'] for v in base['flow'].values())
    assert attempts==18779 and res['verdict']=='INCONCLUSIVE'
    assert [r['n'] for r in base['dates'].values()]==[236,33,117]
    assert [r['marked'] for r in base['dates'].values()]==[84,9,31]
    assert base['gain']==0 and base['supported_dates']==3
    assert max(abs(np.array(base['mae'])-[19.234,22.018,22.018]))<.0005
    names = ('primary','omit','minus','plus','past_common','future_common')
    assert [res[n]['n'] for n in names]==[386,386,386,388,342,342]
    assert abs(res['future_common']['gain']-.009)<.0005 and res['past_common']['gain']==0
    print('original',attempts,'attempts, retained marked and MAEs')
    for key,r in base['dates'].items():
        print(key,r['n'],r['marked'],*('%.6f'%v for v in r['mae']))
    for n in names:
        r = res[n]
        print(n,r['n'],r['supported_dates'],*('%.6f'%v for v in [*r['mae'],r['gain']]))
    print('original',res['verdict'])


def read(root,tables,groups):
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        raw = rdata.read_rda(root/'Supplementary_data.Rdata')
    frame = raw['mtab']
    ident = np.asarray(frame.ind,str)
    secs = np.asarray(frame.datetime,float)
    base,exp = [np.asarray(raw['fitBool_'+name],float).ravel()==1 for name in ('baseline','exposures')]
    vals = np.column_stack([np.asarray(frame[f],float) for f in FIELDS])
    assert len(frame)==len(base)==len(exp)==17710
    out = {}
    for day,names in groups:
        if not day.startswith('2019'):
            continue
        for tag in names:
            loc = sorted(np.where((ident==tag)&np.isfinite(secs))[0],key=lambda i:round(secs[i]*1000))
            times = np.array([round(secs[j]*1000) for j in loc],dtype=np.int64)
            b,e,v = base[loc],exp[loc],vals[loc]
            first = min(times[e],default=INF)
            assert np.array_equal(times,tables[tag]['t'])
            assert np.array_equal(b,tables[tag]['base'])
            assert np.array_equal(times<first,tables[tag]['pre'])
            out[tag] = (times,b,e,v)
    assert len(out)==8
    return out


def initial(times,b,e,v):
    first = int(np.flatnonzero(e)[0]) if e.any() else len(times)
    k = first
    while k<len(times) and b[k] and e[k] and np.all(v[k]==0):
        if k>first and times[k]!=times[k-1]+60000:
            break
        k += 1
    return first,k


def check(data):
    print('tag n base exp both base-only base-before-first-exp first-exp-has-base base-before-positive base-with-six-zeros initial-run')
    numbers = []
    for name,(times,b,e,v) in data.items():
        first,end = initial(times,b,e,v)
        pre = times<min(times[e],default=INF)
        before = times<min(times[(v>0).any(axis=1)],default=INF)
        row = [len(times),b.sum(),e.sum(),(b&e).sum(),(b&~e).sum(),(b&pre).sum(),
               int(first<len(b) and b[first]),(b&before).sum(),(b&(v==0).all(axis=1)).sum(),end-first]
        numbers.append(row)
        print(name[-4:],*row)
    print('total',*np.sum(numbers,axis=0))
    print('fields finite, negative, zero, positive across eight tags')
    for name,col in zip(FIELDS,np.vstack([s[3] for s in data.values()]).T):
        print(name,np.isfinite(col).sum(),(col<0).sum(),(col==0).sum(),(col>0).sum())
    print('base and pre structurally disjoint on each tag',all(row[5]==0 for row in numbers))


if __name__=='__main__':
    file,root = map(Path,sys.argv[1:])
    p,tables,groups = inputs(file,root)
    reproduce(p,tables,groups)
    check(read(root,tables,groups))
