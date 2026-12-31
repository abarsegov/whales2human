"""S94 terminal record and exact design check. No generation, encoder or scoring."""
import json
import hashlib
import sys
from datetime import datetime,timezone
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s94_gap import FILES
from s94_score import planning,as_csv

PLAN='b6161cc2d213be3dbdc11f5d30161a052d626855'
CODE='cb58179b963942fefdc2cea40aefc5d6f7acf9f8'
LOG='12acd36739a39c808e9fb4696b2e6d2f574edecd7d9bb45609b40ca11ae66134'
NAME='s94-certificate.json'
META='s94-stop.json'
TABLE='s94-bound.csv'


def digest(n):
    return hashlib.sha256((ROOT/n).read_bytes()).hexdigest()


def encoded(v):
    return (json.dumps(v,indent=2,ensure_ascii=True)+'\n').encode()


def write(n,b,check):
    if check:
        assert (ROOT/n).read_bytes()==b,n
    else:
        with (ROOT/n).open('xb') as f:
            f.write(b)


def missing():
    patterns=('s94-preflight.json','s94-preflight.sha256','s94-start.json','s94-collect.log',
              's94-chunk-*.npz','s94-seal.json','s94-truth.json','s94-lock.log',
              's94-events.npz','s94-lock.json','s94-blind.json','s94-score.log','s94-ledger.json',
              's94-gates.json','s94-draws.csv','s94-paired.csv','s94-summary.csv','s94-noise.csv')
    for p in patterns:
        assert not any(ROOT.glob(p)),p
    return list(patterns)


def stop():
    assert digest('s94-preflight.log')==LOG
    raw=(ROOT/'s94-preflight.log').read_bytes().replace(bytes([0]),b'').decode('utf8',errors='ignore')
    assert 'AssertionError' in raw and 'line 90, in main' in raw and 'line 71, in verify_layout' in raw
    assert 'np.nextafter(ref,aligned)==aligned' in raw and 'PASS' not in raw
    progress=[int(s.split()[2]) for s in raw.splitlines() if s.startswith('Preflight draws')]
    assert progress==[6,12]
    start=float((ROOT/'s94-preflight-start.txt').read_text())
    assert digest('s89_checks.py')=='1183889d2d4ca9dd4e4c5ab17b0a8f967ef7ba0ff6852fb91b3d7ae80a8fc9db'
    return dict(plan=PLAN,implementation=CODE,stage='preflight',state='stopped',
        start_utc=datetime.fromtimestamp(start,timezone.utc).isoformat(),
        notice='No preflight manifest, collection, lock or empirical evaluation. No restart.',
        preflight_log_sha256=LOG,progress_markers=progress,
        outer='s94_preflight.py:90',inner='s89_checks.py:71',error='AssertionError',
        predicate='worst<=1.e-7 and np.all((diff==0)|(np.nextafter(ref,aligned)==aligned))',
        diagnostics='Neither magnitude nor failing sample nor failed conjunct was logged.',
        absent=missing(),checks_sha256=digest('s89_checks.py'),
        files={k:digest(k) for k in FILES})


def prove():
    # Independent rational arithmetic. Check both sides of each integer cutoff.
    rows=planning()
    assert len(rows)==12
    for row,(a,n) in zip(rows,[(i,n) for i in (1,5,10,20,50,100) for n in (30,60)]):
        p=F(a,1000)
        assert p==F(str(row['p'])) and row['n']==n
        q=(1-p)**n
        for key,value in [('miss',q),('power_max',min(1,F(1,20)/q)),('fp_min_at_80',F(4,5)*q)]:
            assert abs(F(str(row[key]))-value)<=F(1,2*10**10)
        for key,level in [('necessary_n',F(1,16)),('n_miss_05',F(1,20))]:
            count=row[key]
            assert (1-p)**count<=level<(1-p)**(count-1)
    q=F(99,100)**60
    # Probability of at most one unchanged R among any 20 recovered G draws.
    tail=(1-q)**20+20*q*(1-q)**19
    assert F(33,10**7)<tail<F(34,10**7)
    assert tail==sum((1-q)**(20-i)*q**i*(1 if i==0 else 20) for i in (0,1))
    assert q*F(4,5)>F(1,20) and F(1,20)/q<F(4,5)
    return rows,dict(scope='design only, independent of all empirical stages',rows=len(rows),
                    exact_q_60=str(q),exact_call_upper_60=str(F(1,20)/q),
                    exact_false_lower_60=str(F(4,5)*q),
                    coupled_gate_probability_upper=float(tail))


def main(check):
    if not check:
        write(META,encoded(stop()),False)
    rec=json.loads((ROOT/META).read_bytes())
    assert rec['files']=={k:digest(k) for k in FILES}
    assert (rec['plan'],rec['implementation'],rec['preflight_log_sha256'])==(PLAN,CODE,LOG)
    assert rec['state']=='stopped' and rec['absent']==missing()
    rows,proof=prove()
    write(TABLE,as_csv(rows),check)
    proof['digests']={n:digest(n) for n in (TABLE,META,'s94_certificate.py')}
    write(NAME,encoded(proof),check)
    print('PASS S94 stop and 12 analytic rows. No empirical scores.',digest(NAME))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use assertions')
    main(len(sys.argv)>1)
