"""Expose denominators for the two outer halves already tested in S124."""
from pathlib import Path
import sys,csv
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,read,output,tab,digest
from s123_score import reconstruct


def main(check):
    assert digest('s124-ledger.json')=='c7cb765d813d736361be4242f65587b02b7e9de9d6815396a58c1994d0d4da7e'
    for k,v in read('s124-ledger.json')['outputs'].items():
        assert digest(k)==v
    tests={r['stat']:int(r['observed']) for r in csv.DictReader((ROOT/'s124-checks.csv').read_text().splitlines())}
    y,calls=reconstruct()
    m=abs(y[:,:,3])
    ans=calls['all'][:,:,3]*np.sign(y[:,:,3])
    out=[]
    for lo,hi in [(1000,3000),(3000,5000)]:
        vals=ans[(m>lo)&(m<=hi)]
        ok=int((vals==1).sum())
        miss=int((vals==0).sum())
        bad=int((vals==-1).sum())
        out.append(dict(lo_us=lo,hi_us=hi,total=len(vals),correct=ok,wrong=bad,missing=miss,
                        coverage=(ok+bad)/len(vals),accuracy=ok/(ok+bad)))
    assert tests['wrong_outer_high']==bad and tests['missing_outer_high']==miss
    assert [sum(row[k] for row in out) for k in ['total','correct','wrong','missing']]==[1150,772,42,336]
    output('s124-outer.csv',tab(out),check)
    print('PASS S124 plot denominators',digest('s124-outer.csv'))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    main('--check' in sys.argv)
