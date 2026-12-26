"""Independent time eligibility, DFT and primary optimization checks for PW."""
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
import soundfile as sf

sys.path.insert(0,str(Path(__file__).resolve().parent))
from pt_read import inventory
from past_spectrum import predict


def check_data(path,rows):
    # Explicit DFT at the 144 nonnegative frequencies used by the model.
    k=np.arange(360)
    taper=.5-.5*np.cos(2*np.pi*k/359)
    transform=np.exp((-2j*np.pi/360)*np.outer(k,np.arange(12,156))) * taper[:,None]
    keys=set()
    read={(int(i),int(t)):row for row in rows for i,t in [row[1:3]]}
    peaks=[]
    for s in inventory(path):
        if s.panel!='core':
            continue
        x,_=sf.read(path/(s.name+".flac"),dtype="float64")
        t1={t//32 for t,b in s.points if b==1}
        t0={t//32 for t,b in s.points if b==0}
        a={t+i for t in t0 for i in range(1,5)}
        b={t+i for t in t1 for i in range(1,13)}
        for j in sorted(a & b):
            if (j+1)*1920>len(x):
                continue
            keys.add((s.index,j))
            row=read[s.index,j]
            assert row[3]==int(j in t1)
            last=max(t for t,k in s.points if not k and t<32*j)
            valid=last>=26 and last+8<=32*j
            assert valid==bool(row[14])
            if not valid:
                assert not np.any(row[15:])
                continue
            spans=[]
            for delta in (-2,-10,-18):
                i=60*(last+delta)
                assert i>=0 and i+360<32*j*60
                spans.append(x[i:i+360])
            z=np.array(spans)
            coeff=(z-z.mean(1)[:,None])@transform
            power=(abs(coeff)**2).reshape(3,6,24).sum(axis=2)
            pulse,near,earlier=power
            flat=near+np.full(6,max(0,pulse.sum()-near.sum())/6)
            def shape(u):
                l=np.log(.001+u/max(u.sum(),1e-14))
                return l-np.mean(l)
            direct=np.r_[np.log(power.sum(1)+1e-14),shape(near),shape(flat),shape(earlier),shape(pulse)]
            peaks.append(max(abs(row[15:]-direct)))
    assert keys==set(read) and len(keys)==len(rows)
    assert max(peaks)<1e-8
    print("set enumeration hits and bins",int(rows[:,3].sum()),len(keys),
          "direct DFT rows",len(peaks),"maximum log feature error",f"{max(peaks):.3g}")


def check_prob(rows):
    y=rows[:,3]
    p=predict(rows,y)[:,:,0]
    worst=0.
    for j,extra in enumerate(([],[],list(range(24,30)),list(range(30,36)),list(range(36,42)))):
        cols=list(range(6,15 if j==0 else 24))+extra
        for d in (20,23):
            tr=rows[:,0]!=d
            z=rows[:,cols]
            sd=np.std(z[tr],axis=0)
            sd[sd<1e-10]=1.
            z=np.column_stack((np.ones(len(rows)),np.clip((z-np.mean(z[tr],axis=0))/sd,-3,3)))
            def obj(w):
                r=rows[tr,6]+z[tr]@w
                return np.sum(np.logaddexp(0,r)-y[tr]*r)+32*(w@w), z[tr].T@(expit(r)-y[tr])+64*w
            result=minimize(obj,np.zeros(z.shape[1]),jac=True,method='BFGS',
                            options={'gtol':1e-8,'maxiter':500})
            assert np.max(abs(result.jac))<1e-4
            pr=expit(rows[~tr,6]+z[~tr]@result.x)
            worst=max(worst,np.max(abs(pr-p[j,~tr])))
    assert worst<1e-6
    print("independent BFGS probabilities",p.size,"maximum difference",f"{worst:.3g}")


if __name__=="__main__":
    rows=np.load(sys.argv[2],allow_pickle=False)
    check_data(Path(sys.argv[1]),rows)
    check_prob(rows)
