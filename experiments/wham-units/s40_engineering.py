"""Engineering draw only. Check the prespecified additive-noise intervention."""
from pathlib import Path
import sys
import numpy as np
from scipy.signal import fftconvolve
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s40_pair_audit import load,same


def check():
    a,b=[load(ROOT/('s40-'+n),'test_'+n) for n in ('projected','intact')]
    assert a.PROJECTED and not b.PROJECTED
    draw=24
    assert same(a.latent(draw),b.latent(draw))
    centers=a.latent(draw)[0]
    aa,fp,ea=a.render(draw)
    bb,fb,eb=b.render(draw)
    assert fp==fb and max(ea,eb)<1e-10
    samples=centers[:,None]+np.arange(-192,193)
    quiet=np.ones(b.LENGTH,bool)
    quiet[samples]=False
    for j in range(2):
        sigma=b.rng(draw,8).uniform(.003,.0044)*[1.,1.1][j]
        noise=fftconvolve(b.rng(draw,j+2).normal(0,sigma,b.LENGTH),b.FIR,mode='same')
        assert np.max(abs(noise-bb['Noise'][j]))<1e-10
        change=bb['Noise'][j]-aa['Noise'][j]
        assert not change[quiet].any() and (np.max(abs(change[samples]),axis=1)>0).all()
        for c in b.CASES:
            assert np.max(abs((bb[c][j]-aa[c][j])-change))<1e-10
    print('PASS paired engineering signals, raw additive background, fixed latent events and quiet samples')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1):
        check()
