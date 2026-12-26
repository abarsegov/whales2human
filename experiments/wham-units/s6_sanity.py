"""Engineering checks on elementary signals only. Run before S6 scoring."""
from pathlib import Path
import math
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from s6_test import predict, component, adjusted_rand_score, require
from s6_audit import classify, AuditError


def unit(theta):
    return np.stack([np.cos(theta),np.sin(theta)],axis=-1)


def fixtures():
    for k, step, stride in [(5,4,2),(8,5,3)]:
        truth = np.broadcast_to((np.arange(40)//step*stride)%k, (8,40))
        for sign in (-1,1):
            for angle in (.031,1.23,4.546):
                pred, labels = predict(unit(angle+sign*2*np.pi*truth/k))
                require(pred['call']==str(k), 'grid')
                require(adjusted_rand_score(truth.ravel(),labels.ravel())==1, 'partition')
                require(component(labels,truth)['f1']==1, 'boundaries')
    for turn,expected in [(np.pi/6,'diffusion'),(np.pi/2,'none')]:
        pred,_ = predict(unit(np.broadcast_to(np.arange(40)*turn,(8,40))))
        require(pred['call']==expected, 'continuous turns')
    require(predict(np.zeros((8,40,2)))[0]['call']=='abstain','degenerate')
    values = {'c':'0.75', 'd':'0.75', **{f'product{k}':'0.00' for k in range(3,13)}}
    values['product8'] = '0.6'
    require(classify(values)==('jump','8'), 'audit')
    values['product8'] = '0.16'
    try:
        classify(values)
    except AuditError:
        return
    raise AssertionError('ambiguous rounded product accepted')


def bound():
    count = (16000*80-513-512)//720+1
    energy = np.sum(np.hanning(129)**2)
    require(count==1777 and np.isclose(energy,48), 'pulse bound')
    lipschitz = .09*4*.9/(2*math.sqrt(.1))
    tv = 1e-6*lipschitz*math.sqrt(energy*count*16)/(.003*math.sqrt(2*math.pi))
    require((1+tv)/2<.540, 'TV bound')
    print('TV bound at 1e-6 rad',round(tv,8),'jitter population product',
          round(math.exp(-64*(math.pi/32)**2),6))


if __name__=='__main__':
    fixtures()
    bound()
    print('S6 engineering and arithmetic checks passed')
