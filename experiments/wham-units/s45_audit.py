"""S45. Independently rebuild gates and check precommitted thresholds."""
from pathlib import Path
import csv,json,statistics as st,math,sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s45_score import load,LEDGER,SEAL,sha,decide


def read(key):
    with (ROOT/('s45-'+key+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def near(a,b):
    assert math.isfinite(a) and abs(a-b)<1e-10,(a,b)


def decisions():
    rows=read('effects')
    result=json.loads((ROOT/'s45-decisions.json').read_text())
    u={}
    for key in 'CZSUHA':
        bydraw={int(r['draw']):r for r in rows if r['axis']==key}
        byfield={f:[float(bydraw[d][f]) for d in range(24)] for f in list(rows[0])[2:]}
        for f,col in byfield.items():
            near(st.median(col),result['medians'][key][f])
        u[key]=byfield
    med=lambda key,f:st.median(u[key][f])
    def base(k):
        return med(k,'r0')>=.70 and all(-.10<=med(k,x)<=.10 for x in ('r7','noise'))
    a=base('A') and med('A','only')>=.60 and med('A','dt')>=.50
    b=base('U') and med('U','dc')>=.50 and med('U','r1')>=.60
    victories=sum(x>max(y,0.) for x,y in zip(u['C']['r0'],u['S']['r0']))
    repeat=base('C') and victories>=20
    enough=a and b and repeat
    both=sum(min(x,y)>=.5 for x,y in zip(u['C']['gap'],u['C']['dt']))
    delta=st.median(map(abs,u['C']['dcp']))
    tests=dict(control_A=a,control_U=b,repeat=repeat,wins=victories,valid=enough,
               simultaneous=both,timing=enough and med('C','only')>=.6 and delta<=.15 and both>=20)
    near(result['absolute_change'],delta)
    for field,label in [('dc','contrast'),('dp','phase')]:
        count=sum(x>=.1 for x in u['C'][field])
        assert result['counts'][field]==count
        tests[label]=enough and count>=20 and med('C',field)>=.2
    assert all(result[k]==v for k,v in tests.items())
    preds={(int(r['draw']),r['model']):r for r in read('predictions')}
    assert len(preds)==72
    for key in ['L3','L12','Q3']:
        raw=[r for r in read('regression') if r['model']==key]
        info=result['regression'][key]
        for draw in range(24):
            out=preds[draw,key]
            for f in ('matched','replaced'):
                near(float(out[f]),st.mean(float(r[f]) for r in raw if int(r['draw'])==draw))
            near(float(out['gap']),float(out['matched'])-float(out['replaced']))
        for f in ('matched','replaced','gap'):
            near(info[f],st.median(float(preds[j,key][f]) for j in range(24)))
        wins=sum(float(preds[j,key]['gap'])>=.40 for j in range(24))
        assert info['wins']==wins
        assert info['passed']==(wins>=20 and info['matched']>=.50 and abs(info['replaced'])<=.10)
    print('PASS all prespecified gates and medians')


def toy():
    rows=[]
    for k in 'CZSUHA':
        for d in range(24):
            r0=.75 if k!='S' else .02
            rows.append(dict(draw=d,axis=k,r0=r0,noise=.01,r7=-.01,r1=.7,r3=.7,dt=.6,
                             dc=.6 if k=='U' else .04,dp=.05,dcp=.05,gap=.71 if d<20 else .02))
    pred=[dict(draw=d,model=k,j=j,matched=.6,replaced=0.) for k in ('L3','L12','Q3')
          for d in range(24) for j in range(8)]
    a,_=decide(rows,pred)
    assert a['timing'] and a['simultaneous']==20 and not a['contrast'] and not a['phase']
    rows[19]['gap']=.1
    assert not decide(rows,pred)[0]['timing']
    rows[19]['gap']=.71
    for r in rows:
        if r['axis']=='U':
            r['noise']=-.11
    q,_=decide(rows,pred)
    assert not q['control_U'] and not q['valid'] and not q['timing']
    print('PASS toy gates including negative noise, 19 and 20 simultaneous wins')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    toy()
    if sys.argv[1:]!=['--toy']:
        assert not sys.argv[1:]
        led=json.loads(LEDGER.read_text())
        assert sha(SEAL)==led['seal'] and len(led['files'])==5
        assert all(sha(ROOT/k)==h for k,h in led['files'].items())
        load()
        decisions()
