"""S43. Lock the unchanged S34 Full Conditional rule on every track."""
import sys,time,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s43_select import ARMS,VIEWS,WINDOWS,spans,TRACKS,LOCK,sha,code
from s34_propose import choose,read,save
PROP=ROOT/'s43-proposals.csv'
PROPOSED=ROOT/'s43-proposed.json'


CROSS=ROOT/'s43-cross.csv'


def conditional(signs):
    _,c=choose(signs)
    assert c['rule']=='Conditional'
    return c


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    start=time.process_time()
    assert code('s34_propose.py')=='d73ceca4f4d8de6b7b9d8b48051fb6fdc3bd466e75d00ab4ba68d683f1a3c624'
    lock=json.loads(LOCK.read_text())
    assert sha(TRACKS)==lock['predictions'] and code('s43_select.py')==lock['script']
    with np.load(TRACKS,allow_pickle=False) as z:
        keys=list(zip(z['draw'],z['case'],z['view']))
        scores=z['pred'][:,:,:,1]
        masks=z['keep'].astype(bool)
        assert tuple(z['arms'])==ARMS
    tasks=[]
    for i,(d,c,v) in enumerate(keys):
        for a,arm in enumerate(ARMS):
            x=np.where(scores[i,a,masks[i,a]]>=0,1,-1)
            tasks.append((dict(draw=d,case=c,arm=arm,view=v,window='Full',L=len(x)),x))
    for i,(d,c,v) in enumerate(keys):
        for label,peak,mark in [('HA',0,2),('AH',2,0)]:
            x=np.where(scores[i,mark,masks[i,peak]]>=0,1,-1)
            tasks.append((dict(draw=d,case=c,arm=label,view=v,window='Full',L=len(x)),x))
    rows=[dict(**meta,**conditional(x)) for meta,x in sorted(tasks,key=lambda x:len(x[1]))]
    assert len(rows)==5760
    by={(int(r['draw']),r['arm'],r['view'],r['case']):r for r in rows}
    for d in range(24):
        for a in (*ARMS,'HA','AH'):
            for v in VIEWS:
                prefix=by[d,a,v,'Binary']
                twin=by[d,a,v,'Flip']
                assert all(prefix[k]==twin[k] for k in prefix if k!='case')
    save(PROP,[r for r in rows if r['arm'] in ARMS])
    save(CROSS,[r for r in rows if r['arm'] not in ARMS])
    with PROPOSED.open('x') as f:
        json.dump(dict(lock=sha(LOCK),proposals=sha(PROP),cross=sha(CROSS),code=code('s43_propose.py'),
                       counter=code('s34_propose.py'),cpu=time.process_time()-start),f,indent=2)
    print('Sealed 3840 main and 1920 crossed searches',sha(PROPOSED))


if __name__=='__main__':
    main()
