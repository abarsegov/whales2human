"""FL106. Explain failure of the 120 s prefix guard without computing scores."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from offsets import sources,TAGS


def audit(args):
    _,tracks,raw,schedules,_ = sources(*args)
    n = failed = 0
    for tag in TAGS:
        tr = tracks[tag]
        for k,t in enumerate(schedules['parent'][tag]):
            candidates = [(i,float(r['TsTo'])) for i,r in raw.items() if r['Tag']==tag
                          and r['Focal'] and int(float(r['Focal']))==k%2
                          and float(r['TsTo'])+float(r['Duration'])==t]
            assert len(candidates)==1
            i,onset = candidates[0]
            u = t-5.
            n += 1
            assert u < onset
            if not tr.covered(u-120,t+30):
                print(tag,'row',i,'before deployment',u-120<tr.on,'after',t+30>=tr.off,
                      'intersects fault',any(a <= (t+30)*tr.fs and b >= (u-120)*tr.fs for a,b in tr.bad),
                      '60 s covered',tr.covered(u-60,t+30))
                failed += 1
    print('earlier than onset',n,'120 s histories blocked',failed)
    assert failed and n==30


if __name__=='__main__':
    audit(sys.argv[1:])
