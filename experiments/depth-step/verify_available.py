"""Check all held-out probabilities and both gains using a separate optimizer."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from availability import locked, forecast, compare, sigmoid
from available_bfgs import alternative


def main():
    train,test=locked()
    for hidden in (False,True):
        x,u=train.x,test.x
        if hidden:
            x,u=[np.column_stack([v[:,:9],v[:,-1]]) for v in (x,u)]
        a,b,delta=alternative(x,train.y,train.files,u,test.y,test.files)
        z,q,_=forecast(train,test,hidden)
        gain=compare(test.y,test.files,z,q)[2]
        assert np.shape(a)==np.shape(b)==(3583,)
        assert np.max(np.abs(a-sigmoid(z)))<1e-7
        assert np.max(np.abs(b-sigmoid(q)))<1e-7
        assert abs(gain-delta)<1e-7
        print("hidden",int(hidden),len(a)+len(b),"probabilities and gain agree within 1e-7")


if __name__=="__main__":
    main()
