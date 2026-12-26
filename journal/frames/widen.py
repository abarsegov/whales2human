import sys,numpy as np
"""python3 widen.py REPOSITORY     course off Hatteras, intervals widened for few days (experiments/interval-width of the repository), published tables and those of this folder"""
R=sys.argv[1].rstrip('/')+'/'
sys.path[:0]=[R+'experiments/interval-width',R+'experiments/adeon']
import width as W, far as F, far_first as FF
A=R+'experiments/adeon/'
spent={r["station_day"] for r in FF.csv.DictReader(open(A+"far-spent.csv"))}
for lab,d in (('published',A),('makers frame','./')):
    first=FF.until(F.read(d+'far-first-test.csv.gz')[0],FF.LAST_FIRST); second=FF.until(F.read(d+'far-test.csv.gz')[0],FF.LAST_TEST)
    unread={k:v for k,v in second.items() if k[1] not in spent}
    for name,files in (('2017-2018',first),('2018-2019',unread),('both',first|unread)):
        day,x=F.pairs(files); s,q,n,w=F.agree(day,*x[:,:3].T); n,w=n[w>0],w[w>0]
        f=[W.factor(w,seed=k) for k in range(3)]; f=np.median(f)
        print(f"{lab:13s} {name}: {s:+.2f} ({q[0]:+.2f} to {q[1]:+.2f}), {len(x)} pairs on {len(w)} days worth {w.sum()**2/(w**2).sum():.1f}; widened x{f:.2f} ({s-f*(s-q[0]):+.2f} to {s+f*(q[1]-s):+.2f}); signs of days p {W.flip(n):.3f}",flush=True)
