"""Offline WhAM engineering check. Only deterministic, generated test vectors."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from importlib.metadata import version
import hashlib
import json
import math
import platform
import numpy as np
import torch
from scipy import signal
from checked_weights import descriptors, require
from native import load_model

FS = 44100
N = 10 * FS
HOP = 768
T = math.ceil(N/HOP)
SEED = 260126

def preprocess(x):
    # Cut before filtering. This engineering test runs at the released native rate.
    b = signal.firwin(257, [2000,7500], pass_zero=False, fs=FS, window="hamming")
    z = np.convolve(x[:N], b, mode="same")
    z -= z.mean()
    scale = z.std()
    require(scale > 0, "empty test vector")
    z *= 0.05/scale
    z *= min(1,0.99/np.abs(z).max())
    return torch.from_numpy(z.astype(np.float32)).reshape(1,1,N)

def vectors():
    rng = np.random.default_rng(SEED)
    times = np.arange(11*FS)/FS
    noise = rng.standard_normal(times.size)
    sweep = signal.chirp(times,f0=2400,f1=7100,t1=10,method="linear")
    impulses = np.zeros_like(times)
    peaks = np.arange(10)*FS + FS//2
    impulses[peaks] = 1
    changed = noise.copy()
    changed[N:] = rng.standard_normal(FS)*1000
    a,b = preprocess(noise),preprocess(changed)
    require(torch.equal(a,b), "future samples crossed cutoff")
    return {"noise":a,"sweep":preprocess(sweep),"impulses":preprocess(impulses),
            "same_prefix_new_tail":b}, peaks

def fingerprint(x):
    return hashlib.sha256(x.contiguous().numpy().tobytes()).hexdigest()

def reject_untrusted():
    # No callable resolution allowed, including an otherwise harmless built-in.
    bad = [b"\x80\x02cbuiltins\nlen\n.", b"\x80\x02K\x01.ignored", b"\x80\x02K\x01Q."]
    for raw in bad:
        try:
            descriptors(raw)
        except (ValueError,TypeError):
            continue
        raise ValueError("malformed metadata accepted")
    return len(bad)

@torch.inference_mode()
def measure(codec, coarse):
    require(codec.sample_rate==FS and int(codec.hop_length)==HOP, "unexpected timebase")
    data, peaks = vectors()
    # Use the same padded encoder as the public encode() path for the zero control.
    silence = torch.zeros_like(data["noise"])
    zero = codec.encoder(codec.preprocess(silence,FS)[0])
    require(torch.isfinite(zero).all() and zero.shape[-1]==T, "silence reference")
    centers = (np.arange(T)+0.5)*HOP
    edges = 5*FS + np.arange(41)*(FS//10)
    counts = [int(((centers>=a)&(centers<b)).sum()) for a,b in zip(edges,edges[1:])]
    require(min(counts)>0, "empty 100 ms bin")
    stats = dict(frames=T, width=1280, layers=20, readout_one_based=10,
                 duration_s=10, hop_samples=HOP, hop_ms=HOP*1000/FS,
                 right_padding=T*HOP-N, interior_counts=counts,
                 seed=SEED, signals={})
    reference = {}
    for label,x in data.items():
        capture = {}
        def prequant(module, inputs, result):
            capture["encoder"] = result.detach().clone()
        def midpoint(module, inputs, result):
            capture["midpoint"] = result[0].detach().clone()
        handles = [codec.encoder.register_forward_hook(prequant),
                   coarse.transformer.layers[9].register_forward_hook(midpoint)]
        try:
            raw = codec.encode(x, FS)
            codes = raw["codes"]
            require(list(codes.shape)==[1,14,T] and 0<=int(codes.min()) and
                    int(codes.max())<1024, "code indices")
            latents = coarse.embedding.from_codes(codes[:,:coarse.n_codebooks],codec)
            logits, blocks = coarse(latents,return_activations=True)
        finally:
            for handle in handles:
                handle.remove()
        require(list(latents.shape)==[1,32,T] and list(logits.shape)==[1,1024,T*4]
                and list(blocks.shape)==[20,1,T,1280], "output axes")
        for y in (capture["encoder"],latents,raw["z"],logits,blocks):
            require(y.dtype==torch.float32 and torch.isfinite(y).all().item()
                    and not y.requires_grad, "nonfinite or unfrozen")
        mid = blocks[9,0]
        require(torch.equal(capture["midpoint"][0],mid), "readout index")
        pooled = torch.stack([mid[(centers>=a)&(centers<b)].mean(dim=0)
                              for a,b in zip(edges,edges[1:])])
        require(list(pooled.shape)==[40,1280] and torch.isfinite(pooled).all(), "pooling")
        item = dict(midpoint_sha256=fingerprint(mid), all_blocks_sha256=fingerprint(blocks),
                    codes_sha256=fingerprint(codes), pooled_sha256=fingerprint(pooled),
                    temporal_rms=float((mid-mid.mean(0)).square().mean().sqrt()))
        require(item["temporal_rms"]>0, "constant sequence")
        stats["signals"][label] = item
        if label=="impulses":
            change = (capture["encoder"]-zero).norm(dim=1).squeeze(0).numpy()
            errors = []
            for peak in peaks:
                js = np.flatnonzero(abs(centers-peak)<FS/2)
                idx = js[change[js].argmax()]
                require(change[idx]>0, "silent impulse")
                errors.append(int(centers[idx]-peak))
            stats["impulse_error_samples"] = errors
            stats["within_one_hop"] = max(map(abs,errors)) <= HOP
        if label=="noise":
            reference = item
        elif label=="same_prefix_new_tail":
            require(item==reference, "determinism or cutoff")
        else:
            require(item["midpoint_sha256"]!=reference["midpoint_sha256"],"unchanged input response")
        print(label, list(blocks.shape), "finite, midpoint checked", flush=True)
        del blocks, raw, logits, capture, mid
    require(len({v["midpoint_sha256"] for v in stats["signals"].values()})==3, "distinct outputs")
    stats.update(bitwise_repeat=True, cutoff_invariant=True, hook_match=True,
                 finite=True, distinct_midpoints=3, pooled_shape=[40,1280])
    return stats

def main():
    torch.manual_seed(SEED)
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    report = dict(python=platform.python_version(),device="CPU",threads=4,
                  packages={p:version(p) for p in ("torch","numpy","scipy","loralib","einops")},
                  rejected_metadata_fixtures=reject_untrusted())
    codec,coarse,info = load_model(ROOT)
    require(info["coarse"]["adapters"]==info["coarse"]["effective_adapters"]==100,
            "missing or inactive adapter")
    report["weights"] = info
    report["synthetic"] = measure(codec,coarse)
    report["field_protocol_v1_0"] = "STOP: native rate differs from 16 kHz"
    out = ROOT/"synthetic-result.json"
    out.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf8")
    print("Check finished. Impulse errors (samples):",report["synthetic"]["impulse_error_samples"])
    print(report["field_protocol_v1_0"])

if __name__ == "__main__":
    main()
