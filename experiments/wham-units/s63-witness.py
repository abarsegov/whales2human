"""Algebraic checks. No study arrays, audio, labels from the study or model."""
from pathlib import Path
import sys,json
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s63_predict import compare,infer
from s63_check import paired
from s63_gram_check import components
from s63_score import scores
from s61_predict import axis


def witness():
    # Fifteen positions of each sign, one full cycle per group.
    i=np.arange(30)
    b=np.where(i<15,-1.,1.)
    z=np.sin(2*np.pi*(i%15)/15)
    v=np.roll(z,4)
    assert max(abs(z@b),abs(z.sum()),abs(v@b),abs(v.sum()))<1.e-12
    u=b+.2*z
    w=b+.2*v
    assert np.array_equal(np.sign(u),np.sign(w))
    gap=1-float((v@z)**2/((v@v)*(z@z)))
    out=[]
    for eps in (0.,.01,.001,.0001):
        # Two-dimensional observations [sign, small common variation].
        features=np.column_stack((b,eps*z))
        g=features@features.T
        a=axis(g)
        assert np.max(abs(np.outer(a,a)-np.outer(b,b)))<1.e-12
        t=(35000+i*3500)*88200
        decisions=[infer(k,'H',t,g) for k in range(4)]
        compare(decisions,[g]*4)
        paired(decisions,[g]*4)
        assert all(p['call']==1 and p['veto']==int(eps>0) for p in decisions)
        q=(z/np.linalg.norm(z))[None,:]
        alt=(v/np.linalg.norm(v))[None,:]
        s=scores(g,a,u,q,alt)[0]
        target=np.array([gap,0,gap]) if eps else np.zeros(3)
        assert np.max(abs(s-target))<2e-7
        # Check direct projected quadratic forms rather than PSD truncation
        # on the ill-conditioned small-amplitude example.
        if eps>=.01 or eps==0:
            assert np.max(abs(s-components(g,a,u,w)))<2e-8
        ratio=float((eps**2)*(z@z)/(b@b))
        out.append(dict(amplitude=eps,energy_ratio=ratio,full=float(s[0]),first=float(s[1]),
                        residual=float(s[2]),cosine=decisions[0]['cos'][0],
                        original=decisions[0]['call'],kept=decisions[0]['kept']))
    return dict(ideal=gap,examples=out)


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        out=witness()
    path=ROOT/'s63-witness.json'
    if sys.argv[1:]==['--check']:
        saved=json.loads(path.read_text())
        assert len(saved['examples'])==4 and abs(saved['ideal']-out['ideal'])<1.e-10
        for a,b in zip(saved['examples'],out['examples']):
            for k,x in a.items():
                if x is None or k in ('kept','original'):
                    assert b[k]==x
                else:
                    assert abs(x-b[k])<3.e-7
    else:
        assert not sys.argv[1:]
        with path.open('x') as f:
            json.dump(out,f,indent=2,allow_nan=False)
    print('PASS algebraic examples of shared variation and a sign-only first coordinate')
