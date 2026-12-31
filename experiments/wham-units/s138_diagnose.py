"""Post-stop scalar fixtures and recorded WC-01 sample. Never synthesize study signals."""
from pathlib import Path
import hashlib,sys,time
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s138_common import read,digest,output,encode,tab
from s138_blind import distances,decide,SCALE

PINS={'s138-layout-preflight.json':'0a4354bc4e24ec5bd9759426d62cf7c2624f5b4b0455959c5e1441d269a662d0',
      's138-stop.md':'4b73c05bfad1e2c1a174d0dbf3e2a3a8bc06cb2de90a2172a2850efafa90a231',
      's138_blind.py':'fe7e8b1e24533de11a473e9b5497cac02de1386151b7ecf3f4a03670969592a6',
      's138_common.py':'f50f39da8e13921c1ce59aa7a28004b82d6b7d6a2d320853f3ede2712d8e9534',
      's136_fit.py':'fb667a76162e5479a6b0341de2ff996dab808b261117b57996a57aa74947941a'}


def trace():
    raw=read('s138-layout-preflight.json')
    one,=raw['comparisons']
    record=one['first_step']
    assert one['step_failures']==1 and one['absolute_failures']==0
    assert raw['staged_matches']==[True,True] and one['resampled_equal']
    assert one['peak_absolute']==record and record['resampled'][0]==record['resampled'][1]
    assert one['placements']==[0,3]
    d,rem=divmod(raw['ordinal'],38)
    c,r=divmod(rem,2)
    panel,k=divmod(c,6)
    ix=record['original'][0]
    assert record['original']==[ix,ix] and 981*441<=ix<998*441
    assert record['aligned']==(652+17)*441+ix-981*441
    y=record['resampled'][0]
    coeff=raw['coefficients']
    def f(a,b):
        return np.float32((y-coeff[b]['mean'])*coeff[a]['gain']*coeff[a]['cap'])
    a,b=f(0,0),f(1,1)
    assert [float(a),float(b)]==record['float32'] and a!=b
    assert f(0,1)==b and f(1,0)==a
    assert a<0 and b<0 and coeff[0]['gain']==coeff[1]['gain'] and coeff[0]['cap']==coeff[1]['cap']
    steps=abs(int(a.view(np.uint32))-int(b.view(np.uint32)))
    assert steps==record['step_distance'] and steps>1
    assert abs(float(a)-float(b))==record['absolute_gate_value']<=1.e-7
    return dict(batch=d,sweep='LSJ'[panel],level=[-9,-3,-1,1,3,9][k],slot=r,
                input_index=ix,aligned=record['aligned'],steps=steps,absolute=record['absolute_gate_value'],
                mean_change=coeff[1]['mean']-coeff[0]['mean'],mean_exchange_reverses=True)


def cubic(x,left,right):
    # Integrate the excess derivative, constant 4 then 4*(1 - 3t² + 2t³) then 0.
    r=np.abs(x)
    span=right-left
    t=np.clip((r-left)/span,0,1)
    extra=4*(np.minimum(r,left)+span*(t-t**3+.5*t**4))
    return x+np.sign(x)*extra


def scalar():
    a=1/16
    x=np.array([-9,-3,-1,1,3,9])*a
    jump=x+.75*np.sign(x)
    sat=x+.75*x/np.sqrt(x*x+9/256)
    mimic=cubic(x,.75*a,a)
    nearest=cubic(x,a,5*a)
    midpoint=(nearest+jump)/2
    assert np.max(abs(nearest-jump))==.5
    assert np.max(abs(midpoint-jump))==np.max(abs(midpoint-nearest))==.25
    fixtures=dict(L=x,S=sat,J=jump,F=mimic,B=nearest)
    calls=[]
    points=[]
    for name,y in fixtures.items():
        for xx,yy in zip(x,y):
            points.append(dict(curve=name,x=float(xx),delay=float(yy)))
        z=np.zeros((6,30,1))
        z[:,12,0]=y
        dist=distances(z)
        i,ok,label=decide(dist)
        assert (i,ok)==(12,1)
        assert np.count_nonzero(np.delete(dist,i,0))==0
        u,v,w,l,r,s,t=map(int,dist[i])
        calls.append(dict(curve=name,c1=u/SCALE,c3=v/SCALE,c9=w/SCALE,
                          s1=(l+r)/(2*SCALE),s3=(s+t)/(2*SCALE),call='AGJ'[label]))
    assert [x['call'] for x in calls[:4]]==list('GGJJ')
    assert np.allclose(mimic[3:]/a,[4.5,6.5,12.5],rtol=0,atol=0)
    assert np.array_equal(nearest[3:]/a,[5,13.5,21])
    return points,calls,midpoint.tolist()


def main(check):
    tic=time.process_time()
    assert all(digest(k)==h for k,h in PINS.items())
    failure=trace()
    points,calls,midpoint=scalar()
    hashes={}
    for k,values in [('points',points),('scalar',calls)]:
        name=f's138-{k}.csv'
        output(name,tab(values),check)
        hashes[name]=digest(name)
    record=dict(study='stopped in preflight',encoder_inputs=0,study_scores=0,
                pins=PINS,checks={n:digest(n) for n in ('s138_diagnose.py','s138_witness.py')},
                rejection=failure,scalar_tables=hashes,physical_ms=dict(closest_gap=.5,
                shared_radius=.25,midpoint=midpoint,central_threshold=1.125))
    output('s138-diagnostic.json',encode(record),check)
    print('PASS S138 sample and scalar fixtures',digest('s138-diagnostic.json'),'CPU',round(time.process_time()-tic,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    main('--check' in sys.argv)
