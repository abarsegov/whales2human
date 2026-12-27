"""Post-lock S65 sign agreement and necessary gap inequalities. No new calls."""
from pathlib import Path
import sys,hashlib,csv,json
from fractions import Fraction
from collections import Counter
from itertools import product
ROOT=Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def equal(a,b):
    assert len(a)==len(b)==30 and set(a)==set(b)=={-1,1}
    n=sum(x==y for x,y in zip(a,b))
    d=sum(x*y for x,y in zip(a,b))
    assert max(n,30-n)==(30+abs(d))//2
    return max(n,30-n)


def gap(p):
    # Exact arithmetic on recorded coordinates. Never sweep a threshold.
    a=sorted(map(Fraction,p['axis']))
    assert p['call'] and len(a)>=10 and a[-1]>a[0]
    out=max(y-x for x,y in zip(a,a[1:]))/(a[-1]-a[0])
    assert 4*out>=1
    return out


def main(check):
    seal,lock,ledger=[ROOT/('s65-'+k+'.json') for k in ('seal','locked','ledger')]
    truth,pred,records=[ROOT/('s65-'+k) for k in ('truth.json','predictions.json','records.csv')]
    assert json.loads(lock.read_text())==dict(seal=sha(seal),predictions=sha(pred))
    assert json.loads(seal.read_text())['truth']==sha(truth)
    stamps=json.loads(ledger.read_text())
    assert stamps['lock']==sha(lock) and stamps['files'][records.name]==sha(records)
    target=json.loads(truth.read_text())
    ps={(p['base'],p['arm'],p['mode']):p for p in json.loads(pred.read_text())}
    by={}
    with records.open(newline='') as f:
        for r in csv.DictReader(f):
            a,m,i=r['arm'],r['mode'],int(r['base'])
            q=target[i]
            by[a,m,q['draw'],q['case'],q['receiver'],q['shift']]=r,ps[i,a,m],q
    assert len(ps)==len(by)==10368
    results={}
    for a in 'HJDKBT':
        result={}
        for m in ('One','Near','Half'):
            n=Counter()
            for d in range(24):
                truth_calls=[]
                errors=[]
                same_sign=[]
                false=0
                for r,s in product((0,1),(0,34)):
                    x,b,t=[by[a,m,d,k,r,s] for k in ('X','Bits','Sat')]
                    assert t[2]['samples']==b[2]['samples']
                    for rec,p,q in (x,b):
                        if int(rec['ok']):
                            truth_calls.append(p)
                    if not t[1]['call']:
                        continue
                    false+=1
                    n['sat_calls']+=1
                    errors.append(t[1])
                    if not int(t[0]['complete']):
                        continue
                    n['sat_complete']+=1
                    agreement=equal(t[1]['labels'],b[2]['labels'])
                    n['sat_exact_sign']+=int(agreement==30)
                    n['sat_at_least_26']+=int(agreement>=26)
                    same_sign.append(agreement)
                    if int(b[0]['ok']):
                        n['matched_binary']+=1
                        n['same_partition']+=int(equal(t[1]['labels'],b[1]['labels'])==30)
                if false:
                    n['sat_draws']+=1
                    n['all_false_exact']+=int(len(same_sign)==false and min(same_sign)==30)
                if len(truth_calls)==8:
                    n['recovered_draws']+=1
                    if errors:
                        n['overlap_draws']+=1
                        # Keeping every required call bounds any revised minimum
                        # from above. Removing all Sat calls bounds it from below.
                        limit=min(map(gap,truth_calls))
                        veto=max(map(gap,errors))
                        n['conflict_draws']+=int(veto>=limit)
            result[m]=dict(n)
        results[a]=result
    path=ROOT/'s65-sign.json'
    if check:
        assert json.loads(path.read_text())==results
    else:
        assert not sys.argv[1:]
        with path.open('x') as f:
            json.dump(results,f,indent=2)
    print('PASS post-lock signs and gap inequalities on recorded axes')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    main(bool(sys.argv[1:]))
