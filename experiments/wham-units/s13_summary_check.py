from pathlib import Path
from statistics import median
from hashlib import sha256
import json,csv
p=Path('work')
L=json.loads((p/'s13-ledger.json').read_text())
sha=lambda path:sha256(path.read_bytes()).hexdigest()
for name,key in [('s13-choices.json','seal'),('s13-table.csv','table'),('s13-maps.npz','maps')]:
    assert sha(p/name)==L[key]
with (p/'s13-table.csv').open(newline='') as f:
    rows=list(csv.DictReader(f))
assert len(rows)==1080
for x,y in zip(rows,json.loads((p/'s13-choices.json').read_text()),strict=True):
    assert all(str(q)==x[k] for k,q in y.items()) and int(x['draw'])%4==int(x['fold'])
def col(a,c,k):
    r=sorted((x for x in rows if x['arm']==a and x['case']==c),key=lambda x:int(x['draw']))
    assert [int(i['draw']) for i in r]==list(range(24))
    return [float(i[k]) for i in r]
for a,dat in L['tracking'].items():
    ok=True
    for c,values in dat['stats'].items():
        aligned=col(a,c,'r')
        lagged=col(a+'L',c,'r')
        delta=[u-v for u,v in zip(aligned,lagged)]
        n=sum(u>=.5 and v>=.2 for u,v in zip(aligned,delta))
        assert values==[median(aligned),median(lagged),median(delta),n]
        ok &= c=='noise' or n>=20
    assert ok==dat['passed']
for a,dat in L['levels'].items():
    assert dat['calls']=={c:sum(col(a,c,'called')) for c in dat['calls']}
    passed=dat['calls']['noise']<=3 and dat['calls']['shuffle']<=3
    for c,stats in dat['views'].items():
        hit=col(a,c,'recovery')
        fp=col(a,c.replace('binary','phase'),'called')
        paired=sum(min(hit[i:i+2]) for i in range(0,24,2))
        joint=sum(u>v for u,v in zip(hit,fp))
        assert stats==[sum(hit),paired,joint,median(col(a,c,'accuracy')),median(col(a,c,'f1'))]
        passed &= sum(hit)>=20 and paired>=10 and sum(fp)<=3 and joint>=20
    assert passed==dat['regimes'] and (passed and dat['calls']['saturated']<=3)==dat['exact']
print('Checks passed',len(rows),'rows, 18 tracking and 15 positive groups, 45 call counts')
