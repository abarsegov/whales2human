"""S51 exact upstream frame identity diagnostic. No fitting or pass decision."""
from pathlib import Path
import csv,sys,json,statistics as st
from hashlib import sha256
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s51_replay import grid


def windows(ticks,refs):
    q=ticks.sum(axis=0)
    signed=q-refs[:,None]*176400
    fifth=np.flatnonzero(np.any((signed>=-3040*176400)&(signed<=-800*176400),axis=0))
    tail=(np.argmin(abs(signed),axis=1)[:,None]+np.arange(15)).ravel()
    # Scalar reference using integer comparisons in thousandths of seconds.
    a,b=[],[]
    for t in refs.tolist():
        i=min(range(459),key=lambda j:abs(int(q[j])-176400*t))
        b.extend(range(i,i+15))
        a.extend(j for j in range(459) if -190*16000*176400<=
                 (int(q[j])-176400*t)*1000<=-50*16000*176400)
    assert a==fifth.tolist() and b==tail.tolist()
    assert 35<=len(a)<=45 and len(b)==len(set(b))==75 and set(a).isdisjoint(b)
    return {'Fifth':fifth,'Tail':tail}


def output(name,rows):
    path=ROOT/('s51-'+name+'.csv')
    if path.exists():
        with path.open(newline='') as f:
            saved=list(csv.DictReader(f))
        assert saved==[{k:str(v) for k,v in r.items()} for r in rows]
    else:
        with path.open('x',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)


def main():
    assert __debug__
    ticks=grid()
    if sys.argv[1:]==['--toy']:
        for j in [-640,0,640]:
            windows(ticks,48000+np.arange(5)*24000+j)
        print('PASS upstream window checks')
        return
    assert not sys.argv[1:]
    meta=json.loads((ROOT/'s51-seal.json').read_text())
    path=ROOT/'s51-tracks.npz'
    assert sha256(path.read_bytes()).hexdigest()==meta['tracks']
    with np.load(path,allow_pickle=False) as f:
        fingerprints=f['upstream']
        targets=f['targets']
        assert np.array_equal(f['ticks'],ticks)
    assert fingerprints.shape==(24,2,8,2,459,32) and fingerprints.dtype==np.uint8
    assert not np.any(np.all(fingerprints==0,axis=-1))
    assert len(set(r['codec'] for r in meta['ids']))==768
    for r in meta['ids']:
        origin=16000-7000*r['v']
        assert abs(r['peak']-(24000-origin)*441/160)<=8 and abs(r['peak_level']-.99)<=1e-6
        assert max(r['rel'],r['max_abs'])<=1.e-9
        assert (r['neq']==0)==(r['max_abs']==0)
    rows=[]
    states=('Local','Early','Late')
    for d in range(24):
        for region,idx in windows(ticks,targets[d]).items():
            for c,v,e,j in np.ndindex(2,2,2,3):
                a=fingerprints[d,c,2*j+e,v,idx]
                b=fingerprints[d,c,6+e,v,idx]
                match=int(np.sum(np.all(a==b,axis=-1)))
                assert match==sum(x.tobytes()==y.tobytes() for x,y in zip(a,b))
                rows.append(dict(draw=d,region=region,noise=('Matched','Raw')[c],receiver='BE'[v],edit=e,
                                 state=states[j],same=match,total=len(idx)))
    assert len(rows)==1152
    out=[]
    for state in states:
        for region in ('Fifth','Tail'):
            ratios=[]
            for d in range(24):
                block=[r for r in rows if (r['draw'],r['region'],r['state'])==(d,region,state)]
                assert len(block)==8
                ratios.append(sum(r['same'] for r in block)/sum(r['total'] for r in block))
            out.append(dict(state=state,region=region,mean=st.mean(ratios),median=st.median(ratios),
                            low=min(ratios),high=max(ratios),perfect=ratios.count(1.)))
    output('upstream',rows)
    output('upstream-summary',out)
    print('PASS 1152 upstream comparisons and 6 summaries')


if __name__=='__main__':
    main()
