"""S140 archive checks. No access to held physical labels beyond byte-level integrity."""
from pathlib import Path
import sys
import numpy as np
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from s139_fit import sha,read,save,dump,table,array,source,BANKS
CODE=['s140-plan.md','s140-numerics.md']+['s140_'+k+'.py' for k in ('common','extract','raw','fit','score','verify','examples')]
METHODS='HDUW'
BASE=(2,12,2,2,30)
CELL=BASE+(2,3)
WIDTH={'H':2560,'D':64,'U':4,'W':4}
MS=1411200


def original():
    ledger='s139-ledger.json'
    assert sha(ledger)=='2e28c699c786b43f071f0aa85e6f657f3bc9f289c35de206a98d8160ac7e31a5'
    report=read(ledger)
    assert sha('s139-lock.json')==report['lock']
    lock=read('s139-lock.json')
    files,ids,_=source()
    assert files==lock['inputs'] and lock['methods']=='HDUTRPZK'
    extras={ledger:sha(ledger),'s139-lock.json':report['lock'],'s139-predictions.npy':lock['predictions'],
            's139-summary.csv':report['outputs']['s139-summary.csv'],
            **{k:lock['code'][k] for k in ('s139_fit.py','s139_verify.py')}}
    assert all(sha(k)==v for k,v in extras.items())
    return {**files,**extras},ids


def pin():
    return {k:sha(k) for k in CODE}


def checked():
    base=read('s140-cell-lock.json')
    assert base['code']==pin() and base['cells']==sha('s140-cells.npz')
    files,ids=original()
    assert files==base['inputs']
    return ids
