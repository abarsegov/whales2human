"""Portable S100 audit of the logged stop and of the intervention design.
No study stream, waveform or model is evaluated.
"""
import csv,io,json,hashlib,math,struct,sys,itertools
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parent


def digest(n):
    return hashlib.sha256((ROOT/n).read_bytes()).hexdigest()


def word(x):
    return struct.unpack('<I',struct.pack('<f',x))[0]


def value(w):
    return struct.unpack('<f',struct.pack('<I',w))[0]


def roundcheck(x,w):
    # All logged examples are finite, negative, normal numbers.
    assert 0x80800000<w<0xff7fffff
    before,here,after=map(lambda i:F(value(i)),[w-1,w,w+1])
    assert (here+after)/2<x<(here+before)/2


def verify_case(name,z,coefs):
    x=z['resampled'][0]
    assert x==z['resampled'][1]
    y0,y1=z['float32']
    a,b=word(y0),word(y1)
    assert y0==value(a) and y1==value(b)
    diff=abs(F(y0)-F(y1))
    assert diff==F(z['absolute_gate_value']) and diff<F(1,10**7)
    assert abs(a-b)==z['step_distance'] and (abs(a-b)>1)==z['step_failed']
    assert not z['absolute_failed']
    assert diff==abs(a-b)*abs(F(value(a))-F(value(a-1)))
    u,v=z['original']
    j=z['aligned']
    if name=='first_step':
        assert j<652*441 and (u,v)==(j+29*441,j+32*441) and a-b==4
    else:
        assert 652*441<=j<669*441 and u==v==j-651*441 and a-b==1
    rows=[]
    for i,k,l in itertools.product(range(2),repeat=3):
        m,g,c=coefs[i]['mean'],coefs[k]['gain'],coefs[l]['cap']
        predicted=((x-m)*g)*c
        w=word(predicted)
        assert w==[a,b][i]
        # Exact expression on the stored binary64 operands and the
        # rounded intermediate implementation fall inside the same bin.
        roundcheck((F(x)-F(m))*F(g)*F(c),w)
        roundcheck(F(predicted),w)
        rows.append(dict(location=name,mean=i,gain=k,cap=l,value=value(w),
                         steps_from_first=abs(a-w),word=hex(w)))
    return rows


def cos_lower(u):
    # 0 <= u < 1. Taylor lower bound with rational upper pi bound.
    assert 0<=u<1
    return 1-u*u/2+u**4/24-u**6/720


def design():
    # Only possible single-interval offsets, no realization or seed.
    pi_upper=F(22,7)
    out={}
    for j in (0,139,278):
        deficits=[]
        for b in range(3033,3098):
            for sign in (-1,1):
                frac=F((b+sign*j)*147,40960)
                target=round(frac-F(1,2))+F(1,2) if j==139 else round(frac)
                deficits.append(abs(frac-target))
        out[j]=cos_lower(2*pi_upper*max(deficits))
    assert 12*139**2==3*278**2
    a=(24*out[139]-5)/29
    r=-(23*out[0]+6*out[278])/29
    assert a>F(44,100) and r<-F(74,100) and a-r>F(118,100)
    return dict(lower_A=float(a),upper_R=float(r),lower_difference=float(a-r))


def output(name,raw,check):
    if check:
        assert (ROOT/name).read_bytes()==raw
    else:
        with (ROOT/name).open('xb') as f:
            f.write(raw)


def main(check):
    assert digest('s100-stop.json')=='306a5616fc86c81797fd0b9550b9a3ce4236737d0d18bdecb2da6c635579a34e'
    stop=json.loads((ROOT/'s100-stop.json').read_bytes())
    assert all(digest(n)==h for n,h in stop['public'].items())
    assert all(not (ROOT/('s100-'+n)).exists() for n in stop['absent'])
    assert not any(ROOT.glob('s100-chunk-*.npz'))
    assert stop['stage']=='preflight' and stop['model_rows']==0 and stop['observed_scores'] is None
    diagnostic=json.loads((ROOT/'s100-layout-preflight.json').read_bytes())
    assert diagnostic['ordinal']==stop['completed_pairs']==228
    assert stop['failed_pair_one_based']==229 and stop['remaining']==59
    assert stop['planned_pairs']==288 and (stop['draw'],stop['panel'],stop['rendering'])==(19,'B',0)
    assert diagnostic['exception']=='AssertionError' and diagnostic['staged_matches']==[True,True]
    p,=diagnostic['comparisons']
    assert p['resampled_equal'] and p['placements']==[0,3]
    assert p['absolute_failures']==0 and p['first_absolute'] is None and p['step_failures']==2
    cf=diagnostic['coefficients']
    assert all(c['gain']==.05/c['rms'] for c in cf)
    assert cf[0]['mean']!=cf[1]['mean']
    cells=verify_case('first_step',p['first_step'],cf)+verify_case('peak_absolute',p['peak_absolute'],cf)
    f=io.StringIO()
    tab=csv.DictWriter(f,fieldnames=list(cells[0]),lineterminator='\n')
    tab.writeheader()
    tab.writerows(cells)
    output('s100-sites.csv',f.getvalue().encode(),check)
    result=dict(counterfactuals=len(cells),clock_design=design(),logged_rejected_sites=1,
          rejected_sites=2,absolute_failures=0,step_distance_first=4,
          abs_mean_delta=abs(cf[0]['mean']-cf[1]['mean']),
          peak=p['peak_absolute']['absolute_gate_value'],rows=0,scores=None)
    output('s100-certificate.json',(json.dumps(result,indent=1)+'\n').encode(),check)
    print('PASS S100 stop and interval certificate',result['clock_design'])


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use assertions')
    main('--check' in sys.argv)
