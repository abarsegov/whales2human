"""Independent scene recount from integer frame indices, coordinates and native samples."""
from pathlib import Path
import sys,csv,json
ROOT=Path(__file__).resolve().parent
NATIVE=88200
CASES=('ShortX','ShortY','LongX','LongY','Noise')
VIEWS='ABEF'


def grid(v):
    origin=16000 if v in 'AB' else 9000
    frames=[origin*NATIVE+(2*j+1)*768*16000 for j in range(575)]
    return [t for t in frames if 32000*NATIVE<=t<160000*NATIVE][-459:]


def error(t,target):
    residual=[a-b for a,b in zip(t,target)]
    return sum(abs(a-b) for a,b in zip(residual,residual[1:]))


def independently(tracks):
    complete=True
    quiet=True
    correct=True
    rotated=True
    totals=[]
    for family in ('Short','Long'):
        coarse=fine=0
        for v in VIEWS:
            frames=grid(v)
            quiet=quiet and not tracks['Noise',v][1]
            for case in (family+'X',family+'Y'):
                native,peak,sub=tracks[case,v]
                est=[frames[i] for i in peak]
                assert len(sub)==len(est) and len(native)==30
                if len(est)!=len(native) or any(abs(a-b)>560*NATIVE for a,b in zip(est,native)):
                    complete=False
                coarse+=error(est,native)
                fine+=error(sub,native)
            x,ix,tx=tracks[family+'X',v]
            y,iy,ty=tracks[family+'Y',v]
            if complete:
                common=[j for j in range(30) if ix[j]==iy[j]]
                def check(offset):
                    wins=0
                    for j in common:
                        h=(j+offset)%30
                        wins+=int((y[h]-x[h])*(ty[j]-tx[j])>0)
                    return len(common)>=15 and wins*4>=len(common)*3
                correct=correct and check(0)
                rotated=rotated and check(7)
        totals.append((coarse,fine))
    coarse,fine=(sum(pair) for pair in zip(*totals))
    improved=coarse>0 and (coarse-fine)*10>=coarse and all(b<a for a,b in totals)
    return dict(complete=int(complete),noise_clear=int(quiet),direction=int(complete and correct),
                sham=int(complete and rotated),interval=int(complete and improved),
                coarse_sum=coarse if complete else -1,fine_sum=fine if complete else -1)


def recount(truth,pred):
    by={r['row']:r for r in truth}
    assert len(by)==len(truth) and set(by)==set(range(len(truth)))
    groups={}
    for p in pred:
        q=by[p['row']]
        key=q['draw'],p['arm']
        track=q['case'],q['view']
        group=groups.setdefault(key,{})
        assert track not in group
        group[track]=[NATIVE*x for x in q['samples']],p['peaks'],p['fine']
    assert all(set(group)=={(c,v) for c in CASES for v in VIEWS} for group in groups.values())
    return {key:independently(group) for key,group in groups.items()}


def toy():
    x={}
    for v in VIEWS:
        peaks=[9+13*i for i in range(30)]
        base=[grid(v)[i] for i in peaks]
        for c in CASES:
            if c=='Noise':
                x[c,v]=([],[],[])
                continue
            sign=1 if c.endswith('Y') else -1
            t=[q+sign*((-1)**i)*32*NATIVE for i,q in enumerate(base)]
            x[c,v]=t,peaks,t
    w=independently(x)
    assert w==dict(complete=1,noise_clear=1,direction=1,sham=0,interval=1,
                   coarse_sum=16*29*64*NATIVE,fine_sum=0)
    x['Noise','B']=([],[1],[1])
    x['LongX','A']=(x['LongX','A'][0],[],[])
    assert independently(x)==dict(complete=0,noise_clear=0,direction=0,sham=0,interval=0,
                                   coarse_sum=-1,fine_sum=-1)
    print('PASS controlled step, interval errors, missing track and noise')


def main():
    if sys.argv[1:]==['--toy']:
        toy()
        return
    truth,pred=[json.loads((ROOT/('s58-'+n+'.json')).read_text()) for n in ('truth','predictions')]
    assert len(truth)==480 and len(pred)==960
    calc=recount(truth,pred)
    assert set(calc)=={(d,a) for d in range(24) for a in ('H','A')}
    with (ROOT/'s58-scenes.csv').open(newline='') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==len(calc)
    seen=set()
    for q in rows:
        k=int(q['draw']),q['arm']
        assert k not in seen
        seen.add(k)
        assert {field:int(q[field]) for field in q if field not in ('draw','arm')}==calc[k]
    g=json.loads((ROOT/'s58-results.json').read_text())
    for a in ('H','A'):
        for flag in ('complete','noise_clear','direction','sham','interval'):
            assert g[a][flag]==sum(calc[d,a][flag] for d in range(24))
    print('PASS 48 scene rows and all registered counts')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
