"""Export a compact Space table and a fixed graphical example after scoring."""
import sys,json,csv,io,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name):
    return json.loads((ROOT/('s69-'+name+'.json')).read_text())


def write(name,buf,check):
    path=ROOT/('s69-'+name)
    data=buf.encode('utf8')
    if check:
        assert path.read_bytes()==data
    else:
        with path.open('xb') as f:
            f.write(data)


def table(name):
    with (ROOT/('s69-'+name+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def main(check):
    ledger=read('ledger')
    assert all(digest(ROOT/n)==h for n,h in ledger['files'].items())
    for target,source in [('locked','ledger'),('predictions','locked'),('seal','locked'),('truth','seal')]:
        assert digest(ROOT/('s69-'+target+'.json'))==read(source)['lock' if target=='locked' else target]
    rows=[z for z in table('scenes') if z['mode']=='Space' and z['arm'] in ('H','D','U')]
    assert len(rows)==360
    buf=io.StringIO()
    keys='draw arm case complete calls candidate ok usable stable move predict predict_issued n minus plus f R M E W'.split()
    writer=csv.DictWriter(buf,fieldnames=keys,extrasaction='ignore',lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    write('selected.csv',buf.getvalue(),check)
    records=table('records')
    pred={p['base']:p for p in read('predictions')['rows'] if p['arm']=='H' and p['mode']=='Space'}
    truth=read('truth')
    demo={}
    for c in ('X','Flat'):
        chosen={int(z['shift']):z for z in records if z['draw']=='0' and z['receiver']=='0'
                and z['mode']=='Space' and z['arm']=='H' and z['case']==c}
        sample=truth[int(chosen[0]['base'])]['samples']
        assert len(chosen)==4 and len(sample)==30
        order=sorted(range(30),key=lambda i:(sample[i]*44100)%(768*16000))
        arrays=[]
        calls=[]
        for s in (0,1393,1347,1439):
            rec=chosen[s]
            output=pred[int(rec['base'])]
            calls.append(output['call'])
            y=output['labels']
            arrays.append([y[i] for i in order] if int(rec['complete']) and len(y)==30 else [])
        if all(arrays):
            for i in range(1,len(arrays)):
                if sum(a!=b for a,b in zip(arrays[0],arrays[i]))>15:
                    arrays[i]=[-a for a in arrays[i]]
        demo[c]=dict(draw=0,receiver=0,order=order,groups=arrays,calls=calls)
    write('example.json',json.dumps(demo,separators=(',',':'))+'\n',check)
    print('PASS S69 Space table and first example')


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Require assertions and optional --check')
    main(bool(sys.argv[1:]))
