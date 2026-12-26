"""Paired S26 study. Search both alphabets by the exact frozen S24 selector."""
import sys
import csv
import json
import io
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s22_fit import sha, code, AXES
from s21_contrast import checked
from s24_search import ARMS, MAPHASH, winners, toy

PANELS = ('Real','Binary')
CASES = {'Cal': ('query','null','blank'),
         'A': ('query','forward','third'),
         'B': ('query','forward_B','third_B'),
         'E': ('query','forward_early','third_early'),
         'Missing': ('query','forward','blank'),
         'Reverse': ('query','reverse','third'),
         'Orphan': ('orphan','forward','third'),
         'Null': ('query','null','blank'),
         'Noise': ('qnoise','tnoise','snoise')}
CACHE = ROOT/'s26_cache'
PICKS = ROOT/'s26-picks.csv'
LIMITS = ROOT/'s26-limits.json'
STAMP = ROOT/'s26-seal.json'
FROZEN='966651c4fe7328ae3a6187d7a345abc5e7bd3ab48fd7bb08ad82f7495ad3522c'


def permutation(side):
    return np.random.Generator(np.random.PCG64(
        np.random.SeedSequence([26122726,1000,side]))).permutation(24)


def features():
    stamp=json.loads((CACHE/'s26.json').read_text())
    assert stamp['code']==code(ROOT/'s26_collect.py') and stamp['source']==code(ROOT/'s26_source.py')
    assert stamp['seconds']<3600 and code(ROOT/'s24_search.py')==FROZEN
    with np.load(io.BytesIO(checked(AXES,MAPHASH)),allow_pickle=False) as f:
        axes={a:f[a] for a in ('H','HR','D')}
    entries=json.loads(checked(CACHE/'complete.json',stamp['manifest']))
    assert len(entries)==len({e['input'] for e in entries})==744
    cases={c for k,v in CASES.items() if k!='Cal' for c in v}
    expected={(p,i,c) for p in PANELS for i in range(48)
              for c in (CASES['Cal'] if i<24 else cases)
              if not (p=='Binary' and c in CASES['Noise'])}
    assert len(expected)==744 and {(e['panel'],e['draw'],e['case']) for e in entries}==expected
    data,ids,clocks,geometry={},{},{},{}
    for e in entries:
        p,i,c=e['panel'],e['draw'],e['case']
        assert e['code']==stamp['code'] and ids.setdefault((p,i),e['matched'])==e['matched']
        assert geometry.setdefault(i,e['geometry'])==e['geometry']
        assert max(e['energy'],e['spectrum'])<1e-10
        if c in ('forward','third','forward_early','third_early'):
            assert clocks.setdefault((p,i,c.split('_')[0]),e['interior'])==e['interior']
        raw=checked(CACHE/f'{p}-{i:02d}-{c}.npz',e['sha'])
        with np.load(io.BytesIO(raw),allow_pickle=False) as f:
            z={k:f[k].astype(np.float64) for k in ('H','D','P')}
        for k,d in zip(('H','D','P'),(1280,32,1)):
            assert z[k].shape==(40,d) and np.isfinite(z[k]).all()
            z[k]-=z[k].mean(0)
        r=dict(U=z['H'],V=z['D'],P=z['P'])
        for a,v in axes.items():
            r[a]=(z[a[0]]@v)[:,None]
        data[p,i,c]=r
        if c in CASES['Noise']:
            data['Binary',i,c]=r
    assert len(set(ids.values()))==len(clocks)==96 and len(set(geometry.values()))==48
    return data,{k:max(e[k] for e in entries) for k in ('energy','spectrum')}


def solve(task):
    start=time.process_time()
    p,a,c,base,arrays=task
    with threadpool_limits(limits=1),np.errstate(invalid='raise',over='raise',divide='raise'):
        rows=[(p,a,c,m,base+i,*x) for i,record in enumerate(winners(*arrays))
              for m,(_,x) in zip(('pair','triple'),record)]
    return rows,time.process_time()-start


def limits(rows):
    assert len(rows)==576 and all(r[2]=='Cal' for r in rows)
    out={}
    for a in ARMS:
        z={p:{rule:max(r[-1] for r in rows if r[0]==p and r[1]==a and r[3]==m)
              for rule,m in [('Triangle','triple'),('Edge','pair')]} for p in PANELS}
        for rule in ('Triangle','Edge'):
            z[rule]=max(z[p][rule] for p in PANELS)
        assert z['Edge']>=z['Triangle']
        out[a]=z
    return out


def main():
    start=time.process_time()
    assert not any(p.exists() for p in (PICKS,LIMITS,STAMP))
    toy()
    data,errors=features()
    rows=[]
    children=0.
    with ProcessPoolExecutor(max_workers=3) as pool:
        for c,cases in CASES.items():
            base=0 if c=='Cal' else 24
            ids=np.arange(base,base+24)
            orders=(ids,ids[permutation(0)],ids[permutation(1)])
            jobs=[]
            for p in PANELS:
                for a in ARMS:
                    arrays=[np.stack([data[p,i,name][a] for i in order])
                            for name,order in zip(cases,orders)]
                    jobs.append(pool.submit(solve,(p,a,c,base,arrays)))
            for job in jobs:
                result,cpu=job.result()
                rows.extend(result)
                children+=cpu
                assert time.process_time()-start+children<1200
            if c=='Cal':
                with LIMITS.open('x') as f:
                    json.dump(limits(rows),f,indent=2)
                sealed=sha(LIMITS)
            print('Completed',c,len(rows),round(time.process_time()-start+children,2),flush=True)
    assert len(rows)==5184 and sha(LIMITS)==sealed
    with PICKS.open('x',newline='',encoding='utf8') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow('panel arm condition method draw n q j t k s qt qs ts score'.split())
        writer.writerows(rows)
    elapsed=time.process_time()-start+children
    assert elapsed<1200
    with STAMP.open('x') as f:
        json.dump(dict(code=code(Path(__file__)),search=FROZEN,axes=sha(AXES),picks=sha(PICKS),
                       limits=sealed,cpu=elapsed,errors=errors,manifest=sha(CACHE/'complete.json')),f,indent=2)
    print('Sealed proposals',sha(PICKS),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1),np.errstate(invalid='raise',over='raise',divide='raise'):
        if sys.argv[1:]==['--toy']:
            toy()
        else:
            assert len(sys.argv)==1
            main()
