"""S38 post-lock trace of event indices. No change to times, scores or decisions."""
from pathlib import Path
from collections import Counter
import sys,csv
import numpy as np
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from s38_replay import source


def load_rows(name):
    with (root/('s38-'+name+'.csv')).open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    with np.load(root/'s38-tracks.npz',allow_pickle=False) as z:
        tick,keep=z['ticks'],z['keep']
        ix={key:i for i,key in enumerate(zip(z['draw'],z['case'],z['view']))}
        assert z['arms'][3]=='P'
    cases=('Binary','M0','M2','Uniform')
    events={d:source(d)[:2] for d in range(24)}
    obs={(int(x['draw']),x['case'],x['receiver']):list(map(int,x['samples'].split()))
         for x in load_rows('continuation')}
    per_readout=Counter()
    h_losses=Counter()
    summary=Counter()
    failed=Counter()
    phase_errors=Counter()
    misses=Counter()
    for r in load_rows('results'):
        d,c,v=int(r['draw']),r['case'],r['view']
        if c not in cases:
            continue
        if r['arm']=='H-G' and r['detected']=='0' and r['transfer']=='1':
            misses[c,r['prefix_fit'],r['future_fit']]+=1
        if r['arm'] not in ('P','H-G') or r['prefix_fit']!='1':
            continue
        centers,starts=events[d]
        measured=obs[d,c,r['receiver']]
        b=int(r['bridge'])
        arm=r['arm']
        prefix=tick[('A','B','E','F').index(v)][keep[ix[d,c,v],3 if arm=='P' else 0].astype(bool)]
        assert int(r['L'])==len(prefix) and int(r['k'])==3
        all_times=np.r_[prefix,np.asarray(measured)*88200]
        links=np.abs(all_times[:,None]-centers[None,:]*88200)<=1536*16000
        assert (links.sum(1)<=1).all()
        def indices(lo,hi):
            return set(np.nonzero(links[lo:hi].any(axis=0))[0])
        pre=indices(0,len(prefix))
        nxt=indices(len(prefix),len(all_times))
        duplicated=pre&nxt
        initial=len(prefix)+b
        j,g=np.where(links[initial:])
        residuals=set((initial+j-int(r['a'])-(g-starts[0]))%3)
        passed=int(r['detected'])
        per_readout[arm,passed,len(duplicated)]+=1
        if arm=='H-G':
            if not passed:
                h_losses[d,len(duplicated),tuple(sorted(map(int,residuals))),float(r['future_f1'])]+=1
            continue
        summary[passed,len(duplicated)]+=1
        if not passed:
            extra=len(prefix)+b-int(((centers>=32000)&(centers<192000)).sum())
            repeated=tuple(int(centers[pos]-160000) for pos in sorted(duplicated))
            failed[d,extra,repeated]+=1
            phase_errors[tuple(sorted(map(int,residuals))),float(r['future_f1'])]+=1
    assert sum(summary.values())==384
    print('Correct prefix by arm, detection flag and number twice matched at 10 s',dict(per_readout))
    print('H-G losses after prefix fit by draw, duplicate count, residues and future F1',dict(h_losses))
    print('P misses by draw, excess count before 12 s and twice-matched centers relative to 10 s (samples)',dict(failed))
    print('P misses by residues mod 3 over matched future impulses and future F1',dict(phase_errors))
    print('H-G transfers without full match by case, prefix fit and future fit',dict(misses))


def examples():
    # Illustrate the first view of the fixed-magnitude case for each affected draw.
    selected=[r for r in load_rows('results') if r['arm']=='H-G' and r['view']=='A'
              and r['case']=='Binary' and int(r['prefix_fit']) and not int(r['future_fit'])]
    observed={int(r['draw']):r for r in load_rows('continuation') if r['case']=='Binary' and r['receiver']=='A'}
    known={int(r['draw']):r for r in load_rows('truth') if r['case']=='Binary' and r['region']=='Future'}
    out=[]
    with np.load(root/'s38-tracks.npz',allow_pickle=False) as z:
        ix={key:i for i,key in enumerate(zip(z['draw'],z['case'],z['view']))}
        ticks,keep=z['ticks'],z['keep']
        for r in sorted(selected,key=lambda x:int(x['draw'])):
            d=int(r['draw'])
            ts=source(d)[0]
            last=ticks[0][keep[ix[d,'Binary','A'],0].astype(bool)][-1]/88200
            first=int(observed[d]['samples'].split()[0])
            shared=ts[(abs(ts-last)*88200<=1536*16000)&(abs(ts-first)*88200<=1536*16000)]
            assert len(shared)==1
            bridge=int(r['bridge'])
            marks=observed[d]['signs'].split()[bridge:bridge+11]
            assert marks==known[d]['signs'].split()[:11]
            actual=int(known[d]['starts'].split()[0])
            chosen=int(r['future_a'])
            assert actual==chosen+1 and float(r['future_f1'])==0
            out.append(dict(draw=d,prefix_ms=(last-160000)/16,true_ms=(shared[0]-160000)/16,
                            bridge_ms=(first-160000)/16,planted_offset=actual,chosen_offset=chosen,
                            signs=' '.join(marks),orientation=r['q']))
    assert out
    path=root/'s38-edges.csv'
    if not path.exists():
        with path.open('x',encoding='utf8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=tuple(out[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(out)
    assert load_rows('edges')==[{k:str(v) for k,v in r.items()} for r in out]
    print('Checked affected A-view examples',len(out))


if __name__=='__main__':
    if sys.argv[1:]==['--examples']:
        examples()
    else:
        main()
