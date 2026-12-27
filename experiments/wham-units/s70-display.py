"""S70. First synthetic draw in property order for illustration after scoring."""
from pathlib import Path
import numpy as np
import io,csv,sys,json
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s70_predict import LOCK,SEAL,PRED,sha,matrix
from s70_score import TRUTH,LEDGER,off
from s70_source import ARMS,parameters


def write(name,buf,check):
    path=ROOT/('s70-'+name)
    data=buf.encode('utf8')
    if check:
        assert path.read_bytes()==data
    else:
        with path.open('xb') as f:
            f.write(data)


def table(name):
    with (ROOT/('s70-'+name+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def main(check):
    ledger=json.loads(LEDGER.read_text())
    assert all(sha(ROOT/n)==h for n,h in ledger['files'].items())
    assert sha(LOCK)==ledger['lock'] and json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    assert sha(TRUTH)==json.loads(SEAL.read_text())['truth']
    truth=json.loads(TRUTH.read_text())
    with np.load(PRED,allow_pickle=False) as file:
        z={k:file[k] for k in file.files}
    lookup={}
    for i,bundle in enumerate(z['bundles']):
        rec=truth[bundle[0,0]]
        lookup[rec['draw'],rec['case'],rec['receiver']]=i
    valid={(v['draw'],v['arm'],v['case'],v['view']):v for v in table('records')}
    answer={}
    for case in ('X','Rank'):
        for a in 'HU':
            for r in (0,1):
                row=valid['0',a,case,'pool']
                key=case+'_'+a+str(r)
                answer[key]=[]
                if int(row['valid']):
                    i=lookup[0,case,r]
                    g=off(matrix(z,i,ARMS.index(a),4))
                    order=np.argsort(parameters(0,r)[1][2])
                    gr=g[np.ix_(order,order)]
                    assert abs(np.linalg.norm(gr)-1.)<1.e-9
                    answer[key]=np.round(gr,6).ravel().tolist()
            if answer[case+'_'+a+'0']:
                a0,a1=[np.array(answer[case+'_'+a+str(r)]) for r in (0,1)]
                assert abs(float(a0@a1)-float(row['score']))<1.e-5
    write('example.json',json.dumps(answer,separators=(',',':'))+'\n',check)
    buf=io.StringIO()
    columns='draw arm case available near sides clock valid score excess reach hit extra within grade base_excess gain loss'.split()
    writer=csv.DictWriter(buf,fieldnames=columns,extrasaction='ignore',lineterminator='\n')
    writer.writeheader()
    n=0
    for scene in table('scenes'):
        a,c=scene['arm'],scene['case']
        if a not in 'HDU' or c=='Noise':
            continue
        key=scene['draw'],a,c
        writer.writerow({**scene,**valid[key+('pool',)],'base_excess':valid[key+('base',)]['excess']})
        n+=1
    assert n==288
    write('selected.csv',buf.getvalue(),check)
    print('PASS S70 first example and 288 draw rows')


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Require assertions and optional --check')
    main(bool(sys.argv[1:]))
