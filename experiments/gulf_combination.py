"""GF-04 | python -IB gulf_combination.py TABLE_DIR PRIVATE_CACHE/s6.npy"""
import csv
from hashlib import sha1
from importlib.util import module_from_spec,spec_from_file_location
from itertools import permutations
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from gulf_fourth import FS,START,read

BLOBS = {'gulf_codas.py':'36f03e3528620eaf83cad74b5560f753ae743918',
         'gulf-codas.csv':'ed2427a8551821c5a789e61df673495565f73cb7'}
MARKS = ('279.8733','280.7191','284.6353','285.4855','288.8572','289.7028')


def recover(folder,record):
    for name,pin in BLOBS.items():
        data = (folder/name).read_bytes()
        assert sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==pin
    spec = spec_from_file_location('gulf',folder/'gulf_codas.py')
    g = module_from_spec(spec)
    spec.loader.exec_module(g)
    assert FS==g.RATE
    with (folder/'gulf-codas.csv').open(newline='',encoding='utf-8') as f:
        rows = [r for r in csv.DictReader(f) if r['hour']=='2018-07-09T10:55:00' and r['start'] in MARKS]
    assert tuple(r['start'] for r in rows)==MARKS
    pcm = read(record)*2**23
    assert np.all(pcm==np.round(pcm))
    def audio(a,b):
        assert START<=a<b<=310
        return pcm[round((a-START)*FS):round((b-START)*FS)]
    t,db,w = g.clicks(audio,263,309)
    found = {}
    for run,mid,low,total in g.calls(t,db,w):
        u = t[run]
        key = f'{u[0]:.4f}'
        if key not in MARKS:
            continue
        assert key not in found
        gap = ' '.join(f'{z:.1f}' for z in 1000*np.diff(u))
        lag,lead = g.spacing(total)
        r = rows[MARKS.index(key)]
        print('match',key,len(run),gap,'ms',f'{lag:.2f}','lead',f'{lead:.1f}')
        assert (str(len(run)),gap,f'{lag:.2f}')==(r['clicks'],r['gaps_ms'],r['spacing_ms']),r
        F = np.fft.rfft(w[run],g.N,axis=1)
        np.testing.assert_allclose(g.laid(F,list(range(len(run)))).sum(0),total,atol=1e-10,rtol=1e-12)
        found[key] = F
    assert set(found)==set(MARKS)
    return g,[found[key] for key in MARKS]


def estimate(g,F,order=None):
    order = list(range(len(F))) if order is None else list(order)
    lag,lead = g.spacing(g.laid(F,order).sum(0))
    return round(100*lag),lead


def as_text(value):
    return f'{value[0]/100:.2f}/{value[1]:.2f}'


def audit(g,pair,a,b):
    assert len(a)==5
    full = estimate(g,a)
    follow = estimate(g,b)
    left = estimate(g,a,[0,1])
    right = estimate(g,a,[2,3,4])
    leave = [estimate(g,a,[j for j in range(5) if j!=i]) for i in range(5)]
    orders = [estimate(g,a,p)[0] for p in permutations(range(5))]
    def split(z):
        return abs(z-follow[0])>=20
    fixed = all(abs(v[0]-full[0])<=10 for v in [left,right])
    change = left[0]-right[0]>=15 and left[0]-follow[0]>=20 and not split(right[0])
    omit = sum(split(v[0]) for v in leave)
    n = sum(split(v) for v in orders)
    robust = all(split(v[0])==split(full[0]) for v in leave) and sum(split(v)!=split(full[0]) for v in orders)<12
    print('pair',pair,'A B first2 last3 spacing/lead',*(as_text(v) for v in (full,follow,left,right)))
    for role,F in zip('AB',[a,b]):
        print('single',role,*(as_text(estimate(g,F,[j])) for j in range(len(F))))
    print('omit',*(as_text(v) for v in leave))
    print('orders',f'{min(orders)/100:.2f}',f'{max(orders)/100:.2f}','split',n,'of 120','omit split',omit,'of 5')
    print('decision',pair,'stable spacing',fixed,'transition',change,'full split',split(full[0]),'flag robust',robust)


if __name__=='__main__':
    g,F = recover(Path(sys.argv[1]),Path(sys.argv[2]))
    for i in range(3):
        audit(g,i+1,*F[2*i:2*i+2])
