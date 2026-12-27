"""Full-spectrum features and learned receiver. No generator, labels or frequency partition."""
from pathlib import Path
from hashlib import sha256
import numpy as np
import json

ROOT=Path(__file__).resolve().parent
CAL=ROOT/'s41-calibration.npz'
MODEL=ROOT/'s41-acoustic.npz'
PIN=ROOT/'s41-calibration.json'


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def code(path):
    return sha256(path.read_text('utf8').encode()).hexdigest()


def powers(x,centers):
    window=x[centers[:,None]+np.arange(-256,256)]
    y=np.abs(np.fft.rfft(window,axis=1))**2
    assert y.shape==(len(centers),257) and np.isfinite(y).all()
    return y


def frozen():
    meta=json.loads(PIN.read_text())
    assert sha(MODEL)==meta['weights'] and sha(CAL)==meta['examples']
    assert code(ROOT/'s41_acoustic.py')==meta['acoustic'] and code(ROOT/'s41_fit.py')==meta['fit']
    with np.load(MODEL,allow_pickle=False) as f:
        return f['W'],f['ref'],f['bias']


def continuation(x,model):
    W,ref,bias=model
    centers=np.arange(160000-768,320000+768,256)
    y=powers(x,centers)@W-ref+bias
    windows=np.lib.stride_tricks.sliding_window_view(y[:,0],7)
    take=3+np.flatnonzero((windows[:,3]>=2.)&(np.argmax(windows,1)==3))
    t=centers[take]
    assert np.all((t>=160000)&(t<320000)) and np.all(np.diff(t)>=1024)
    assert np.all(t[t>=192000]-1024>=176000)
    return t,np.where(y[take,1]>=0,1,-1)
