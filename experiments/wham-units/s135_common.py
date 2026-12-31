"""S135 input and code pins. Keep all original S131 scalar transforms."""
from pathlib import Path
import sys
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s131_common import PRED,output,digest,tab,read,encode,eligible,ranks,US,pins as previous
CODE=['s135-plan.md']+['s135_'+n+'.py' for n in
       ('common','source','preflight','collect','lock','score','examples','raw','verify')]
ARCHIVE={'s131-ledger.json':'5fbd56fc30decd9528f92a6227bf1b70505c84e160993766e736de91b36cbddb',
         's125-lock.json':'f98e71069b5b22893f81eaf93fea5f050040afc39d8c16df52deb1f1245d83e8',
         's134-ledger.json':'9b59084413e7de4d4a9e2db91b55dcec5812d84644d3a7741005fc01126ec543'}


def pins(full=False):
    assert all(digest(n)==v for n,v in ARCHIVE.items())
    assert digest('s131-lock.json')==read('s131-ledger.json')['lock']
    assert previous(full)==read('s131-lock.json')['code']
    assert digest('s134-events.csv')==read('s134-ledger.json')['outputs']['s134-events.csv']
    assert [(v['h'],v['u']) for v in read('s125-lock.json')['splits']]==[(1,-1)]*2
    return {n:digest(n) for n in CODE}


def index():
    return np.random.default_rng([261231135,24,91]).permutation(288).reshape(24,3,2,2)
