"""After-the-fact S7 diagnostic for the noise reference. No retrieval rerun."""
from pathlib import Path
import json
from hashlib import sha256
import numpy as np
from scipy.signal import firwin

ROOT = Path(__file__).resolve().parent


def predicted_power():
    # Unit variance white input convolved with the fixed S4 FIR.
    taps = firwin(257, [2000,7500], pass_zero=False, window='hamming', fs=16000, scale=True)
    n = 160
    ac = np.correlate(taps,taps,'full')[len(taps)-1:][:n]
    k = np.arange(n//2+1)
    t = np.arange(1,n)
    spec = (n*ac[0]+2*np.cos(2*np.pi*np.outer(k,t)/n)@((n-t)*ac[1:]))/(n*n)
    # Check the same expectation directly by applying the windowed DFT
    # to each column of the finite convolution matrix.
    conv = np.zeros((n,n+len(taps)-1))
    for j in range(n):
        conv[j,j:j+len(taps)] = taps[::-1]
    check = (np.abs(np.fft.rfft(conv,axis=0))**2).sum(1)/n**2
    if not np.allclose(check,spec,atol=1e-14,rtol=1e-12):
        raise ArithmeticError('autocorrelation and basis predictions disagree')
    e = np.linspace(2000,7500,5)
    bands = [(100*k>=l)&(100*k<h) for l,h in zip(e,e[1:])]
    return [int(b.sum()) for b in bands], np.array([spec[b].sum() for b in bands])


def main():
    counts, bands = predicted_power()
    vector = (bands[:2]-bands[2:])/bands.sum()
    # The contrast of expectations approximates the mean of a normalized
    # contrast. Noise scale cancels in the former. No latent values needed.
    expected = json.loads((ROOT/'s7-ledger.json').read_text())['inputs']
    means = []
    for i in range(8,24):
        f = ROOT/'s6_cache'/f'{i:02d}-noise.npz'
        if sha256(f.read_bytes()).hexdigest()!=expected[f'{i}-noise']['cache']:
            raise ValueError('invalid cache')
        with np.load(f,allow_pickle=False) as data:
            means.append(data['P'].mean(axis=(0,1)))
    means = np.array(means)
    projection = means@vector
    print('FFT bins',counts,'band powers',bands.round(6).tolist())
    print('ratio of expectations', vector.round(6).tolist())
    print('mean of stored ratios',means.mean(0).round(6).tolist())
    print('positive projections',int((projection>0).sum()),'of',len(means))


if __name__=='__main__':
    main()
