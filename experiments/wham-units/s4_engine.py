"""Synthetic-only W v1.1 clock and frozen forward pass. No external data loading."""
import os
import sys
import time
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent
os.environ["CUBLAS_WORKSPACE_CONFIG"] = ":4096:8"
sys.path[:0]=[str(ROOT),str(ROOT/"gpu")]
import numpy as np
import torch
from scipy import signal
import clock_check as wc
from native import load_model
from checked_weights import require

RATE=16000
CUT=10*RATE
ADVANCE=7000
STEP=768
FIR=signal.firwin(257,[2000,7500],pass_zero=False,window="hamming",fs=RATE,scale=True)
def band(x):
    return np.convolve(x,FIR,mode="same")

def setup(device):
    torch.manual_seed(260126)
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    require(torch.__version__.split("+")[0]=="2.10.0","torch version")
    if device=="cuda":
        require(torch.cuda.is_available(),"no CUDA device")
        torch.backends.cuda.matmul.allow_tf32=False
        torch.backends.cudnn.allow_tf32=False
        torch.backends.cudnn.benchmark=False
        torch.backends.cudnn.deterministic=True

def frame_groups(early):
    # The native signal in S4 is already 16 kHz. Advance equals exactly 7/16 s.
    shift=ADVANCE if early else 0
    ticks=((2*np.arange(575)+1)*STEP*RATE-2*shift*44100)*10
    den=2*RATE*44100
    groups=[np.flatnonzero((ticks>=i*den)&(ticks<(i+1)*den)) for i in range(50,90)]
    require(all(len(k) in (5,6) for k in groups),"clock coverage")
    return groups

class Encoder:
    def __init__(self,device):
        setup(device)
        self.adapter=wc.adapter()
        codec,coarse,info=load_model(ROOT)
        require(info["coarse"]["adapters"]==info["coarse"]["effective_adapters"]==100,
                "LoRA")
        require(codec.sample_rate==44100 and int(codec.hop_length)==STEP,"codec clock")
        self.device=device
        self.codec=codec
        codec.encoder.to(device)
        codec.quantizer.to(device)
        self.coarse=coarse.to(device)
        self.bins=[frame_groups(early) for early in [False,True]]
        require(all(np.array_equal(a,b) for a,b in zip(self.bins[0],self.adapter.bins(575,44100,STEP))),
                "inconsistent clock")
        self.weights=info

    @torch.inference_mode()
    def encode(self,batch,early=False):
        raw=np.stack([self.adapter.codec_input(w) for w in batch])
        y=torch.from_numpy(raw[:,None]).to(self.device)
        codes=self.codec.encode(y,44100)["codes"][:,:4]
        d=self.coarse.embedding.from_codes(codes,self.codec)
        _,blocks=self.coarse(d,return_activations=True)
        require(tuple(blocks.shape)==(20,len(batch),575,1280) and
                torch.isfinite(blocks).all() and torch.isfinite(d).all(),"invalid model output")
        h=blocks[9].cpu().numpy()
        d=d.transpose(1,2).contiguous().cpu().numpy()
        def pool(x):
            return np.stack([x[:,ids].mean(1) for ids in self.bins[int(early)]],axis=1)
        return {"H":pool(h),"D":pool(d)}

def bench(device):
    enc=Encoder(device)
    rng=np.random.default_rng(26122660)
    noise=band(rng.normal(size=CUT))
    impulse=np.zeros(CUT)
    impulse[np.arange(10)*RATE+RATE//2]=1.
    batch=[noise,band(impulse)]
    start=time.monotonic()
    a=enc.encode(batch)
    t=time.monotonic()
    b=enc.encode(batch)
    elapsed=time.monotonic()-t
    require(all(np.array_equal(a[k],b[k]) for k in a),"backend not deterministic")
    require(not np.array_equal(a["H"][0],a["H"][1]),"constant backend")
    print("backend",torch.__version__,device,"warmup",round(t-start,3),
          "seconds/pair",round(elapsed,3),"repeatable",flush=True)
    if device=="cuda":
        print("peak MiB",int(torch.cuda.max_memory_allocated()/2**20),flush=True)
    with torch.inference_mode():
        sig=torch.from_numpy(enc.adapter.codec_input(batch[1])).view(1,1,-1)
        x,_=enc.codec.preprocess(torch.cat([torch.zeros_like(sig),sig]).to(device),44100)
        z=enc.codec.encoder(x)
        diff=(z[1]-z[0]).norm(dim=0).cpu().numpy()
        centers=(np.arange(575)*2+1)*384
        errors=[]
        for p in np.arange(10)*44100+22050:
            ids=np.flatnonzero(abs(centers-p)<22050)
            errors.append(int(centers[ids[np.argmax(diff[ids])]]-p))
        require(max(map(abs,errors))<=STEP,"encoder timing")
        print("max pulse error",max(map(abs,errors)),flush=True)

if __name__=="__main__":
    bench(sys.argv[1])
