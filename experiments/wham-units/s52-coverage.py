"""S52 input coverage only. No readout, scene selection or additional decision."""
import csv
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent


def main():
    if not __debug__:
        raise ValueError('Assertions required')
    with np.load(ROOT/'s52-tracks.npz',allow_pickle=False) as archive:
        up,mask,refs=(archive[k] for k in ('upstream','masks','targets'))
    # Compare the donor sequences at each edit separately.
    delta=(up[:,:,:2]!=up[:,:,6:8]).any(axis=-1)
    assert delta.shape==(24,2,2,2,575)
    assert not np.any(mask[:,:,0]&~mask[:,:,1])
    rows=[]
    for i,(name,lo,hi) in enumerate((('Core',-190,-50),('Wide',-320,300))):
        region=mask[:,:,i]
        clock=(16000-7000*np.arange(2)[:,None])*88200+(2*np.arange(575)+1)*768*16000
        rel=clock[None,None]-refs[:,:,None,None]*88200
        fixed=np.any((rel>=lo*16*88200)&(rel<=hi*16*88200),axis=1)
        assert not (fixed[:,None]&~region).any()
        # Per receiver pair of edits, then per individual edited waveform.
        inside=(region[:,:,None]&delta).sum(-1)
        outside=(~region[:,:,None]&delta).sum(-1)
        assert np.array_equal(inside+outside,delta.sum(-1))
        for quantity,values in [('protected',region.sum(-1)),('added',(region&~fixed[:,None]).sum(-1)),
                                ('changed_inside',inside),('changed_outside',outside)]:
            rows.append(dict(mask=name,quantity=quantity,n=values.size,minimum=int(values.min()),
                             median=float(np.median(values)),maximum=int(values.max()),
                             nonzero=int((values>0).sum())))
    path=ROOT/'s52-coverage.csv'
    if path.exists():
        with path.open(newline='') as f:
            assert list(csv.DictReader(f))==[{k:str(v) for k,v in row.items()} for row in rows]
    else:
        with path.open('x',newline='') as f:
            out=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            out.writeheader()
            out.writerows(rows)
    print('PASS 384 donor comparisons and 192 protected regions')


if __name__=='__main__':
    main()
