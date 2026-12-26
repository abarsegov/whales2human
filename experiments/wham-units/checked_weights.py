"""Data-only reader for the two pinned WhAM ZIPs. No pickle or torch deserialization."""
import hashlib
import math
import pickletools
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path

import torch

# Published lengths and MD5 from Zenodo 17633708, SHA-256 from HF LFS.
PINS = {
    "codec": (600996465, "478875644e1591ea771903c18e8b71c7",
              "3db3fa43ab5d160439ddb81fc540b5573ad5ae962230de3fc5b47d218845b855", 680),
    "coarse": (1343719071, "0c1194ac517cd969aee295a362f60761",
               "3a79ff1a8d18136859d2a536aa42cec9a388f287d1f4488d86a64420d05eed49", 368),
}
CONFIG = {
    "codec": dict(encoder_dim=64, encoder_rates=[2,6,8,8], decoder_dim=1536,
                  decoder_rates=[6,4,4,2,2,2], n_codebooks=14, codebook_size=1024,
                  codebook_dim=8, quantizer_dropout=False, sample_rate=44100),
    "coarse": dict(n_heads=20, n_layers=20, r_cond_dim=0, n_codebooks=4,
                   n_conditioning_codebooks=0, latent_dim=8, embedding_dim=1280,
                   vocab_size=1024, flash_attn=False, noise_mode="mask", dropout=0.1),
}

def require(condition, where):
    if not condition:
        raise ValueError(where)

@dataclass(frozen=True)
class Record:
    index: str
    size: int
    shape: tuple

@dataclass(frozen=True)
class Symbol:
    name: str

def descriptors(raw):
    """Interpret only the value grammar of the pinned files. Symbols stay inert."""
    require(len(raw) < 250000, "metadata too large")
    stack, marks, memo = [], [], {}
    for op, v, pos in pickletools.genops(raw):
        k = op.name
        if k == "PROTO":
            require(pos == 0 and v == 2, "protocol")
        elif k == "MARK":
            marks.append(len(stack))
        elif k in ("BININT", "BININT1", "BININT2", "BINFLOAT", "BINUNICODE"):
            stack.append(v)
        elif k == "NEWFALSE":
            stack.append(False)
        elif k == "EMPTY_DICT":
            stack.append({})
        elif k == "EMPTY_LIST":
            stack.append([])
        elif k == "EMPTY_TUPLE":
            stack.append(())
        elif k in ("BINPUT", "LONG_BINPUT"):
            require(v not in memo, "duplicate memo index")
            memo[v] = stack[-1]
        elif k in ("BINGET", "LONG_BINGET"):
            stack.append(memo[v])
        elif k == "GLOBAL":
            require(v in ("collections OrderedDict", "torch FloatStorage",
                          "torch._utils _rebuild_tensor_v2"), "unexpected symbol")
            stack.append(Symbol(v))
        elif k in ("TUPLE", "SETITEMS", "APPENDS"):
            j = marks.pop()
            vals = stack[j:]
            del stack[j:]
            if k == "TUPLE":
                stack.append(tuple(vals))
            elif k == "APPENDS":
                require(type(stack[-1]) is list and all(type(t) is int for t in vals), k)
                stack[-1].extend(vals)
            else:
                require(type(stack[-1]) is dict and len(vals) % 2 == 0, k)
                for key, value in zip(vals[::2], vals[1::2]):
                    require(type(key) is str and key not in stack[-1], "dict key")
                    stack[-1][key] = value
        elif k in ("TUPLE1", "TUPLE2", "TUPLE3"):
            count = int(k[-1])
            stack[-count:] = [tuple(stack[-count:])]
        elif k == "SETITEM":
            value, key = stack.pop(), stack.pop()
            require(type(stack[-1]) is dict and type(key) is str and key not in stack[-1], k)
            stack[-1][key] = value
        elif k == "BUILD":
            # OrderedDict state metadata is never applied to an object.
            obj = stack.pop()
            require(type(obj) is dict and set(obj) == {"_metadata"}, k)
        elif k == "BINPERSID":
            tag, kind, idx, device, size = stack.pop()
            require(tag == "storage" and kind == Symbol("torch FloatStorage")
                    and idx.isdecimal() and device == "cuda:0" and 0 < size <= 32000000, k)
            stack.append(Record(idx, size, ()))
        elif k == "REDUCE":
            args, tag = stack.pop(), stack.pop()
            if tag == Symbol("collections OrderedDict") and args == ():
                stack.append({})
            else:
                require(tag == Symbol("torch._utils _rebuild_tensor_v2"), k)
                storage, offset, shape, stride, grad, hooks = args
                require(isinstance(storage, Record) and not storage.shape and offset == 0
                        and grad is False and hooks == {} and 1 <= len(shape) <= 3
                        and all(type(x) is int and x > 0 for x in shape)
                        and math.prod(shape) == storage.size, "tensor layout")
                require(stride == tuple(math.prod(shape[j+1:]) for j in range(len(shape))),
                        "tensor strides")
                stack.append(Record(storage.index, storage.size, shape))
        elif k == "STOP":
            require(pos == len(raw)-1 and not marks and len(stack) == 1, k)
            return stack[0]
        else:
            raise ValueError("unsupported instruction " + k)
    raise ValueError("missing end")

def read_weights(path, name):
    n, md, sha, count = PINS[name]
    require(sys.byteorder == "little" and path.stat().st_size == n, "length or endian")
    with path.open("rb") as f:
        h, h2 = hashlib.md5(usedforsecurity=False), hashlib.sha256()
        while block := f.read(4 << 20):
            h.update(block)
            h2.update(block)
        require(h.hexdigest() == md and h2.hexdigest() == sha, "file digest")
        with zipfile.ZipFile(f) as z:
            root = {"codec":"archive/", "coarse":"weights/"}[name]
            paths = {root+"data/"+str(i) for i in range(count)}
            paths.update([root+"data.pkl", root+"version"])
            if name == "coarse":
                paths.update(root+s for s in (".format_version", ".storage_alignment",
                                               "byteorder", ".data/serialization_id"))
            require(len(z.infolist()) == len(paths) and set(z.namelist()) == paths
                    and all(i.compress_type == zipfile.ZIP_STORED for i in z.infolist()),
                    "ZIP directory")
            meta = descriptors(z.read(root+"data.pkl"))
            require(set(meta) == {"state_dict","metadata"} and
                    meta["metadata"] == {"kwargs":CONFIG[name]}, "configuration")
            specs = meta["state_dict"]
            require(len(specs) == count and {r.index for r in specs.values()} ==
                    {str(i) for i in range(count)}, "one storage per tensor")
            tensors = {}
            for key, r in specs.items():
                entry = z.getinfo(root+"data/"+r.index)
                require(entry.file_size == 4*r.size, "storage size")
                data = bytearray(z.read(entry))
                t = torch.frombuffer(data, dtype=torch.float32).reshape(r.shape)
                require(torch.isfinite(t).all().item(), "nonfinite parameter")
                tensors[key] = t
    return tensors, dict(bytes=n, md5=md, sha256=sha, tensors=count,
                         parameters=sum(x.numel() for x in tensors.values()),
                         config=CONFIG[name])
