"""Load the reviewed forward definitions from six separately pinned source texts.

No training, file I/O, checkpoint methods, app, generation or remote imports from
upstream. Only local copies of the sources listed in SOURCES are accepted.
"""
import ast
import hashlib
import math
from pathlib import Path
from typing import List, Tuple, Optional, Union

import loralib as lora
import numpy as np
import torch
from torch import nn
import torch.nn.functional as F
from torch.nn.utils import weight_norm
from einops import rearrange

from checked_weights import CONFIG, read_weights, require

LAC = "hugofloresgarcia/lac/7761206878d1fba79aad314a38f975e9589af0a4/lac/"
WHAM = "Project-CETI/wham/00a8b787c040db23cd51ac4417481a09ac354985/vampnet/vampnet/modules/"
# The hash covers UTF-8 text with LF newlines, stripping trailing whitespace at EOF.
SOURCES = {
    "lac_layers.py": (LAC+"nn/layers.py",
        "eebfab5f4f71ec6a772151767326f0ef077b7ecfde516aa2add1e7269613511e",
        "WNConv1d WNConvTranspose1d snake Snake1d"),
    "lac_quantize.py": (LAC+"nn/quantize.py",
        "8f40f72c21d235f4adbb38d6199c9a96feeff2b361848593b7d8ae6924a5c34f",
        "VectorQuantize ResidualVectorQuantize"),
    "lac_model.py": (LAC+"model/lac.py",
        "559465bcf65d1899984f0f28985453b1779a4cdbc81d40c5077fc4f810f8f8f2",
        "init_weights EncoderLayer EncoderBlock Encoder ResidualLayer ResidualBlock MRFBlock Block Decoder LAC"),
    "wham_activations.py": (WHAM+"activations.py",
        "dbe3eb6dbb7b75b5113c0969b59a78e16b1b037a24c40850c613b7bc01af3f9f",
        "NewGELU GatedGELU get_activation"),
    "wham_layers.py": (WHAM+"layers.py",
        "5c5c588aed78f57fae8d2f4730ba5ffd4cb12d41bf36a3c5475cff59c916a7e6",
        "recurse_children SequentialWithFiLM FiLM CodebookEmbedding"),
    "wham_transformer.py": (WHAM+"transformer.py",
        "1b27f440675741c1cf7f69eccee5ca30ada2220693d1e617398d569ccf1ebd9e",
        "RMSNorm FeedForward MultiHeadRelativeAttention TransformerLayer TransformerStack VampNet"),
}

def definitions(ref):
    ns = {k:globals()[k] for k in ("torch","nn","F","math","np","weight_norm","lora",
                                    "rearrange","List","Tuple","Optional","Union")}
    ns["LORA_R"] = 8
    for filename, (_, sha, names) in SOURCES.items():
        text = (ref / filename).read_text(encoding="utf8").rstrip()
        require(hashlib.sha256(text.encode()).hexdigest() == sha, "source digest "+filename)
        tree = ast.parse(text)
        keep = []
        for node in tree.body:
            if not isinstance(node, (ast.ClassDef,ast.FunctionDef)) or node.name not in names.split():
                continue
            node.decorator_list = []
            if node.name in ("VampNet","LAC"):
                node.bases = [ast.parse("nn.Module",mode="eval").body]
                methods = {"__init__", "preprocess", "encode"} if node.name=="LAC" else {"__init__", "forward"}
                node.body = [m for m in node.body if isinstance(m,ast.FunctionDef) and m.name in methods]
            if node.name == "ResidualVectorQuantize":
                node.body = [m for m in node.body if isinstance(m,ast.FunctionDef)
                             and m.name in ("__init__","forward")]
            keep.append(node)
        require([n.name for n in keep] == names.split(), "missing definition "+filename)
        tree.body = keep
        # Only hash-pinned Python definitions, never bytes or expressions from a checkpoint.
        exec(compile(ast.fix_missing_locations(tree), filename, "exec"), ns)
    return {"codec":ns["LAC"], "coarse":ns["VampNet"]}

def load_model(root):
    classes = definitions(root/"reference")
    models, report = {}, {}
    for name, cls in classes.items():
        tensors, info = read_weights(root/"weights"/(name+".pth"), name)
        with torch.device("meta"):
            model = cls(**CONFIG[name])
        expected = model.state_dict()
        require(set(expected)==set(tensors), "parameter names "+str(sorted(set(expected)^set(tensors))[:4]))
        require(all(tensors[k].shape==v.shape and tensors[k].dtype==v.dtype
                    for k,v in expected.items()), "shape/dtype mismatch")
        check = model.load_state_dict(tensors, strict=True, assign=True)
        require(not check.missing_keys and not check.unexpected_keys, "parameter not accounted for")
        model.requires_grad_(False)
        adapters = [(k,m) for k,m in model.named_modules() if isinstance(m,lora.Linear)]
        base = {}
        for k,m in adapters:
            require(not m.merged and m.r == 8 and m.scaling == 0.125, "adapter settings")
            base[k] = m.weight.detach().clone()
        model.eval()
        active = 0
        for k,m in adapters:
            update = (m.lora_B @ m.lora_A)*m.scaling
            require(m.merged and torch.equal(base[k]+update,m.weight), "unexpected LoRA merge")
            active += int(not torch.equal(m.weight,base[k]))
        require(all(not p.requires_grad and p.device.type=="cpu" and torch.isfinite(p).all()
                    for p in model.parameters()), "parameter verification after eval")
        info.update(adapters=len(adapters), effective_adapters=active, strict=True)
        report[name] = info
        models[name] = model
        del base, expected, tensors
        print(name,info["tensors"],"strictly mapped. Active adapters:",active,flush=True)
    return models["codec"],models["coarse"],report
