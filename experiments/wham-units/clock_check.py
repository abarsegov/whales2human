"""Peleng W v1.1. Offline synthetic-only test on the two local W3 checkpoints.

Run from a private scratch directory with the W3 layout:
python -I -B clock_check.py
Also stage reference/wham_clock.py from abarsegov/whales2human at
e9b3e350c9c301e2c7ec40ffc1e7752a2a68ca8d, experiments/wham_clock.py.
Only the pinned adapter prefix before def smoke() is compiled.
"""
import hashlib
import json
import platform
import sys
from fractions import Fraction
from importlib.metadata import version
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import numpy as np
from scipy import signal
import torch

from checked_weights import require
from native import load_model
from synthetic import fingerprint, reject_untrusted

FS, BASE, HOP, FRAMES = 44100, 16000, 768, 575
N, M = 10*FS, 10*BASE
ENV = {"torch":"2.10.0", "numpy":"2.2.6", "scipy":"1.15.3",
       "loralib":"0.1.2", "einops":"0.8.1"}
SOURCES = {
    "checked_weights.py":"8ec6519a50619093303af2a4e94059c04a1ff4b60389cb339a44408d8ea047bb",
    "native.py":"cb22b8a4b6747c3040367c6e8b9de00517314dc44fdff4300817beb7935ba21f",
    "synthetic.py":"d1448ab1a81026bb929b8fdef9d16ccf1c0b73ac2a1d031ee87e50ee9555671a",
}
ADAPTER = "68a19e3435a7f3c55bb6e955774ea2c58ee700f0a2bea54c0d4a11a322de9ffc"

def digest(b):
    return hashlib.sha256(b).hexdigest()

def adapter():
    path = ROOT/"reference"/"wham_clock.py"
    prefix = path.read_text(encoding="utf8").split("def smoke():")[0].rstrip()
    require(digest(prefix.encode()) == ADAPTER, "unexpected adapter source")
    ns = {"__name__":"pinned_wc01"}
    exec(compile(prefix,"wham_clock.py","exec"), ns)
    return SimpleNamespace(**{k:ns[k] for k in ("codec_input","resample","bins")})

def clock(frames, rate, hop, delta=0):
    """delta is the advance of the crop, measured in native samples at FS."""
    require((frames,rate,hop)==(FRAMES,FS,HOP), "release clock")
    ticks = ((2*np.arange(frames,dtype=np.int64)+1)*hop - 2*delta)*10
    bins = [np.flatnonzero((ticks >= k*2*rate) & (ticks < (k+1)*2*rate))
            for k in range(50,90)]
    exact = [Fraction((j*2+1)*hop,2*rate)-Fraction(delta,FS) for j in range(frames)]
    for k,ids in enumerate(bins,50):
        ref = [j for j,t in enumerate(exact) if Fraction(k,10)<=t<Fraction(k+1,10)]
        require(ids.tolist()==ref and len(ids) in (5,6), "bin mismatch")
    all_ids = np.concatenate(bins)
    require(len(set(all_ids))==len(all_ids) and frames-1 not in all_ids, "padding or reuse")
    return bins, dict(first=int(all_ids[0]), last=int(all_ids[-1]), count=len(all_ids),
                      first_seconds=float(exact[all_ids[0]]), last_seconds=float(exact[all_ids[-1]]),
                      five=sum(len(x)==5 for x in bins), six=sum(len(x)==6 for x in bins),
                      advance_samples=delta, agrees_with_fractions=True)

def clock_checks(a):
    bins, ordinary = clock(FRAMES,FS,HOP)
    native = a.bins(FRAMES,FS,HOP)
    require(all(np.array_equal(u,v) for u,v in zip(bins,native)) and len(native)==40,
            "coordinator bin mismatch")
    # Example: original absolute crop starts at 2 s. Round earlier start to nearest, ties down.
    start = (Fraction(2)-Fraction(7,16))*FS
    left = start.numerator//start.denominator
    advance = 2*FS-(left+int(start-left>Fraction(1,2)))
    require(advance==19294, "native rounding")
    _, earlier = clock(FRAMES,FS,HOP,advance)
    wrong = [j for j in range(FRAMES) if 5<=Fraction((2*j+1)*HOP,2*BASE)<9]
    return dict(original=ordinary, earlier=earlier,
                wrong_denominator_only=dict(first=wrong[0], last=wrong[-1], count=len(wrong),
                    true_span_s=[(i+.5)*HOP/FS for i in (wrong[0],wrong[-1])]))

def adapter_checks(a):
    rng = np.random.default_rng(26122644)
    phase = 2*np.pi*np.arange(M)/BASE
    tone = np.sin(3500*phase)
    y = a.codec_input(tone)
    require(y.shape==(N,) and y.dtype==np.float32 and np.isfinite(y).all()
            and abs(y.mean())<1e-7 and abs(y.std()-.05)<1e-7, "adapter shape or level")
    single = np.zeros(M)
    single[M//2] = 1
    cap = float(np.abs(a.codec_input(single)).max())
    require(abs(cap-.99)<1e-7, "cap")
    invalid = [lambda:a.codec_input(tone,FS),lambda:a.codec_input(tone[:-1]),
               lambda:a.codec_input(tone[:,None]),lambda:a.codec_input(np.zeros(M)),
               lambda:a.codec_input(np.ones(M)),lambda:a.codec_input(np.full(M,np.nan)),
               lambda:a.bins(FRAMES,BASE,HOP),lambda:a.bins(FRAMES-1,FS,HOP),
               lambda:a.bins(FRAMES,FS,512)]
    for fn in invalid:
        try:
            fn()
        except ValueError:
            continue
        raise ValueError("bad input accepted")
    src = np.zeros(M)
    pulses = 1600+961*np.arange(160)
    require(len(set(pulses%160))==160, "phase coverage")
    src[pulses] = 1
    out = a.resample(src)
    errors = []
    for p in pulses:
        left = int(p*441//160)-192
        peak = left+int(np.argmax(np.abs(out[left:left+385])))
        errors.append(abs(peak*160-int(p)*441))
    require(max(errors)<=80, "impulse phase")
    # Independent centered convolution with a separately constructed window.
    radius = 64*441
    offsets = np.arange(-radius,radius+1)
    h = np.sinc(offsets/441)*np.i0(8.6*np.sqrt(1-(offsets/radius)**2))
    h *= 441/h.sum()
    x = rng.normal(size=M)
    out = a.resample(x)
    def literal(j):
        i = 160*j
        return sum(x[k]*h[radius+i-441*k] for k in
                   range(max(0,(i-radius+440)//441),min(M,(i+radius)//441+1)))
    positions = [base+j for base in (0,500*441,N-441) for j in range(441)]
    diff = max(abs(out[j]-literal(j)) for j in positions)
    require(diff<=1e-10, "convolution disagreement")
    left = np.r_[x,rng.normal(size=BASE)]
    right = np.r_[x,rng.normal(size=BASE)*100]
    original = a.codec_input(left[:M])
    require(np.array_equal(original,a.codec_input(right[:M])), "adapter suffix")
    right[M-1] += 1.
    require(not np.array_equal(original,a.codec_input(right[:M])), "retained sample ignored")
    tones = {}
    for f in (2000,4000,7000,7500):
        v = a.resample(np.sin(f*phase))[FS:-FS]
        amp = 2*np.abs(np.fft.rfft(v))/len(v)
        err, image = abs(amp[8*f]-1),amp[8*(BASE-f)]
        require(max(err,image)<=.001, "gain/image")
        tones[f]=dict(gain_error=float(err),image=float(image))
    return dict(invalid_rejected=len(invalid),peak=cap,phases=len(pulses),
                max_phase_samples=max(errors)/160,literal_count=len(positions),
                max_difference=float(diff),tones=tones,adapter_cut=True)

def canonical(raw):
    # Cut in native samples before any data-dependent operation.
    x = np.array(raw[:N],dtype=np.float64,copy=True)
    require(x.shape==(N,) and np.isfinite(x).all(), "native input")
    v = signal.resample_poly(x,160,441,window=("kaiser",5.),padtype="constant",cval=0)
    taps = signal.firwin(257,[2000,7500],fs=BASE,window="hamming",pass_zero=False,scale=True)
    z = np.convolve(v,taps,mode="same")
    require(z.shape==(M,) and np.isfinite(z).all() and z.std()>0, "canonical signal")
    return z

def test_vectors():
    rng = np.random.default_rng(260126)
    t = np.arange(11*FS)/FS
    noise = rng.standard_normal(len(t))
    sweep = signal.chirp(t,f0=2400,f1=7100,t1=10,method="linear")
    peaks = np.arange(10)*FS + FS//2
    impulses = np.zeros_like(noise)
    impulses[peaks] = 1
    changed = noise.copy()
    changed[N:] = rng.standard_normal(FS)*1000
    return {"noise":noise,"sweep":sweep,"impulses":impulses,"changed_tail":changed},peaks

@torch.inference_mode()
def model_checks(codec,coarse,a):
    require(int(codec.hop_length)==HOP and codec.sample_rate==FS, "native timebase")
    zero = codec.encoder(codec.preprocess(torch.zeros(1,1,N),FS)[0])
    require(zero.shape[-1]==575 and torch.isfinite(zero).all(), "silence reference")
    vectors,peaks = test_vectors()
    centers = (np.arange(FRAMES)*2+1)*(HOP//2)
    results = {}
    for name,raw in vectors.items():
        x = canonical(raw)
        source_hash = digest(x.tobytes())
        z = a.codec_input(x,BASE)
        require(digest(x.tobytes())==source_hash and z.dtype==np.float32 and z.shape==(N,)
                and np.isfinite(z).all(), "canonical mutation or codec input")
        audio = torch.from_numpy(z).reshape(1,1,N)
        cap = {}
        def encoder_hook(module,inputs,out):
            cap["encoder"] = out.detach().clone()
        def layer_hook(module,inputs,out):
            cap["mid"] = out[0].detach().clone()
        handles = [codec.encoder.register_forward_hook(encoder_hook),
                   coarse.transformer.layers[9].register_forward_hook(layer_hook)]
        try:
            codes = codec.encode(audio,FS)["codes"]
            require(list(codes.shape)==[1,14,FRAMES] and int(codes.min())>=0
                    and int(codes.max())<1024, "code range or shape")
            # D is a view of the same tensor passed to WhAM, never a new encode.
            latent = coarse.embedding.from_codes(codes[:,:4],codec)
            D = latent[0].T
            logits,blocks = coarse(latent,return_activations=True)
        finally:
            for handle in handles:
                handle.remove()
        require(list(blocks.shape)==[20,1,FRAMES,1280] and list(D.shape)==[FRAMES,32]
                and list(logits.shape)==[1,1024,4*FRAMES], "axes")
        H = blocks[9,0]
        require(torch.equal(H,cap["mid"][0]), "hook")
        bins = a.bins(H.shape[0],codec.sample_rate,int(codec.hop_length))
        def pool(y):
            return torch.stack([y[ids].mean(dim=0) for ids in bins])
        hp,dp = pool(H),pool(D)
        require(list(hp.shape)==[40,1280] and list(dp.shape)==[40,32], "pooling")
        require(all(v.dtype==torch.float32 and torch.isfinite(v).all() and not v.requires_grad
                    for v in (cap["encoder"],D,logits,blocks,dp,hp)), "nonfinite or unfrozen")
        require((H-H.mean(0)).square().mean().item()>0, "constant representation")
        if name=="impulses":
            change = (cap["encoder"]-zero).norm(dim=1)[0].numpy()
            errors=[]
            for peak in peaks:
                ids=np.flatnonzero(np.abs(centers-peak)<FS//2)
                j=ids[np.argmax(change[ids])]
                require(change[j]>0, "no impulse")
                errors.append(int(centers[j]-peak))
            require(len(errors)==10 and max(map(abs,errors))<=HOP, "codec timing")
        results[name]=dict(common=source_hash,input=fingerprint(audio),codes=fingerprint(codes),
                           D=fingerprint(D),H=fingerprint(H),all_blocks=fingerprint(blocks),
                           pooled_D=fingerprint(dp),pooled_H=fingerprint(hp))
        print(name, "finite; hook and pooling checked", flush=True)
        del cap,blocks,H,logits
    require(results["noise"]==results["changed_tail"], "cutoff or repeatability")
    require(len({v["H"] for v in results.values()})==3, "distinct midpoint")
    return dict(impulse_errors=errors, cutoff_invariant=True, finite=True, hook=True,
                distinct_H=3, shape_D=list(dp.shape),shape_H=list(hp.shape),digests=results)

def main():
    env={p:version(p) for p in ENV}
    require(platform.python_version()=="3.10.10" and env==ENV, "environment differs")
    for filename,sha in SOURCES.items():
        require(digest((ROOT/filename).read_text(encoding="utf8").encode())==sha,filename)
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    torch.manual_seed(260126)
    torch.use_deterministic_algorithms(True)
    a=adapter()
    report=dict(version="W v1.1 synthetic",python=platform.python_version(),packages=env,
                source_sha256=digest(Path(__file__).read_text(encoding="utf8").encode()),
                adapter_sha256=ADAPTER,invalid_metadata=reject_untrusted(),
                adapter=adapter_checks(a),clock=clock_checks(a))
    require(report["invalid_metadata"]==3, "reader fixtures")
    print("Adapter and frame clocks passed",flush=True)
    codec,coarse,weights=load_model(ROOT)
    require(weights["coarse"]["adapters"]==weights["coarse"]["effective_adapters"]==100,
            "LoRA count")
    report.update(weights=weights,model=model_checks(codec,coarse,a),field="STOP")
    (ROOT/"clock-result.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",
                                        encoding="utf8")
    print("W v1.1 synthetic pass. Field STOP.",flush=True)

if __name__=="__main__":
    main()
