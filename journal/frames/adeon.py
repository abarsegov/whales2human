"""Shared course at other sites and off Hatteras: tracks made again with the makers' frame of hydrophones.

    python3 adeon.py REPO CLICKS     REPO: a checkout of claude/gulf-water. CLICKS: one folder for each recorder, as scan.py keeps them
"""
import sys,csv,gzip,pickle,numpy as np
from multiprocessing import Pool
from pathlib import Path
R,S=(x.rstrip('/')+'/' for x in sys.argv[1:3])
sys.path[:0]=[R+'experiments/adeon',R+'experiments/aeon',R+'experiments/gulf-water']
import far as F, late as L
SETS={'far-development':['W/vac510','W/hat378','W/jax495','W/chb706'],'far-test':['V/vac510b','V/hat501','V/jax511','V/chb507'],'far-first-test':['Z/vac506','Z/hat381','Z/hat509','Z/jax494','Z/jax504','Z/chb493','Z/chb507']}
known=L.frame([L.UP,L.BUILT,L.BUILT])
if __name__=='__main__':
    for name,ws in SETS.items():
        old=F.read(R+f'experiments/adeon/{name}.csv.gz')[0]; days={}
        for (r,d),v in old.items(): days[r]=d
        with gzip.open(f'{name}.csv.gz','wt',newline='') as f:
            o=csv.writer(f); o.writerow('recording station_day tilt whale second bearing'.split())
            for w in ws:
                site=w.split('/')[1][:3]; paths=sorted(Path(S+w,'clicks').glob('*.npz'))
                if not paths: print(w,'no clicks here'); continue
                with Pool(4) as p:
                    cal,arms,good=L.as_built(np.concatenate(p.map(L.loud,paths,chunksize=8))); n=0
                    for k,v in p.imap(L.track,[(q,cal) for q in paths],chunksize=4):
                        d=days.get(k,site+k.split('.')[1][:8])
                        for i,x in enumerate(v):
                            n+=1
                            for r in x: o.writerow([k,d,0,i,int(r[0]),round(float(r[1]),2)])
                unit={x.split('.')[0] for x,_ in old if _.startswith(site)}
                P=pickle.load(open(S+w+'/far.pkl','rb'))['cal']['T'] if Path(S+w+'/far.pkl').exists() else np.full((3,3),np.nan)
                print(f"{name} {w}: arms {(100*arms).round(1)}, fit {good:.0%}, bent by {abs(P.T@P-known.T@known).max():.2f}, whales {n}, published {sum(len(v) for (r,d),v in old.items() if d.startswith(site) and r in {q.stem for q in paths})}",flush=True)
