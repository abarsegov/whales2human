"""S79. Check the shape-only correction on a synthetic stand-in before loading model weights."""
from pathlib import Path
from unittest.mock import patch
import sys
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import s79predict as revised
import s79_predict as initial


def verify_files():
    for name,old,new in (('predict','p.shape==(5185,)','p.shape==(6913,)'),
                         ('score','from s79_predict import','from s79predict import')):
        source=(ROOT/('s79_'+name+'.py')).read_text()
        assert source.count(old)==1
        assert source.replace(old,new)==(ROOT/('s79'+name+'.py')).read_text()


class Arrays(dict):
    def __enter__(self):
        self.files=self.keys()
        return self

    def __exit__(self,*args):
        return False


def probe():
    data=Arrays(groups=np.arange(6912).reshape(576,3,4),
                tracks=np.broadcast_to(0.,(6912,459)),ticks=np.broadcast_to(0,(6912,459)),
                latent=np.broadcast_to(np.float32(0),(6912,459,32)))
    names=('times','H','D','native','B','J','K','U','fH','fD','fJ','fK','fU')
    for k in names:
        data[k]=np.array([0.])
        data[k+'_ptr']=np.r_[np.zeros(6912,dtype=int),1]
    def attempt(module,expected):
        with patch.object(module,'SEAL') as seal,patch.object(module,'sha',return_value='fixture'),patch.object(np,'load',return_value=data):
            seal.read_text.return_value='{"scripts":{},"bank":"fixture"}'
            try:
                result=module.load()
            except AssertionError:
                assert not expected
            else:
                assert expected and all(result[n] is data[n] for n in data)
    attempt(initial,False)
    attempt(revised,True)
    for key in names:
        name=key+'_ptr'
        prior=data[name]
        for bad in (prior[1:],np.r_[0,prior],np.r_[prior[:-1],2],np.r_[prior[:-2],-1,1]):
            data[name]=bad
            attempt(revised,False)
        data[name]=prior
    print('PASS exact source differences, 6913 boundaries, 52 malformed tables rejected')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    verify_files()
    probe()
