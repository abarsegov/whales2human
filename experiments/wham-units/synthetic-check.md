# Peleng · Frozen WhAM on synthetic inputs

**W v1.0 engineering addendum · 2026-12-26 UTC · @abarsegov · Peleng**

The narrow loading and extraction test passed for the two pinned files. **Field protocol [v1.0](plan.md) remains stopped.** The released LAC codec declares **44,100 Hz**, while the paper describes a 16 kHz preprocessing step and v1.0 explicitly requires a 16 kHz native interface. There is no silent override. This addendum tests the released native path only. Do not send a 16 kHz array with a 44.1 kHz label. Any future field use needs a dated decision on the conversion and timing, followed by the original provenance, rights and independent review gates.

## What was loaded

[Orr Paradise, Zenodo 17633708](https://zenodo.org/records/17633708), CC BY-NC-ND 4.0, accompanying [Paradise et al., NeurIPS 2025](https://arxiv.org/html/2512.02206v1). The verified pair came from [Spatenfe's mirror, pinned revision](https://huggingface.co/Spatenfe/animal-live-weights/tree/dd038d83c31b5ebe0ac99bfbf4170beb482b485d/wham). Both lengths and MD5 values matched the Zenodo record and both SHA-256 values matched the mirror's LFS metadata. The independent identifiers check file consistency. They do not provide an author signature. No audio, fine model or beat model was acquired.

| File | Bytes | SHA-256 |
|---|---:|---|
| codec.pth | 600,996,465 | `3db3fa43ab5d160439ddb81fc540b5573ad5ae962230de3fc5b47d218845b855` |
| coarse.pth | 1,343,719,071 | `3a79ff1a8d18136859d2a536aa42cec9a388f287d1f4488d86a64420d05eed49` |

[checked_weights.py](checked_weights.py) checks both digests before opening the ZIP. The reader walks a limited metadata grammar using `pickletools.genops`. Names are inert values. No checkpoint function, persistent object or reducer is imported or called. Only exact archive entries, fixed configuration, dense little-endian float32 arrays, zero offsets, expected strides and finite weights are accepted. The checkpoint path uses neither `torch.load` nor a pickle deserializer. Three negative metadata fixtures cover an unexpected global, trailing bytes and malformed storage. This is a narrowly constrained reader for these files, with no general safety claim for other model files.

[native.py](native.py) takes the reviewed Python forward definitions from separately hash-pinned [Project CETI WhAM](https://github.com/Project-CETI/wham/tree/00a8b787c040db23cd51ac4417481a09ac354985) and [Hugo Flores García's LAC repository](https://github.com/hugofloresgarcia/lac/tree/7761206878d1fba79aad314a38f975e9589af0a4). It compiles selected definitions only, with plain `nn.Module` bases in place of checkpoint mixins, no JIT decorator, no app or generation path. No code comes from weight metadata. The archive does not identify the precise LAC checkout used in training. This verifies the released inference path under the stated build, without certifying identity with any separate downstream classifier run.

The two state dictionaries mapped strictly (680 codec and 368 coarse tensors), with no missing, extra or randomly supplied values. Every one of the 100 rank-eight LoRA pairs produced a nonzero effective change in its matrix at evaluation. Each merged matrix was checked against its stored base plus `(B @ A)/8`. This supports the presence of adapted parameters in the release. It does not identify their training examples.

## Observed behavior on 2026-12-26 UTC

[synthetic.py](synthetic.py) creates deterministic Gaussian noise, a 2.4–7.1 kHz linear chirp and ten isolated impulses (one per second at half-second offsets). The first 10 s are cut before 2–7.5 kHz filtering and level normalization. All samples are generated in memory. A separate 10 s zero input supplies the encoder reference, bypassing variance normalization.

- At 44,100 Hz the hop is 768 samples (17.415 ms). The codec right-pads 441,000 samples by 600 to yield 575 frames and 14 codebooks. Four coarse codebooks give 32 latent channels per frame.
- Frozen CPU FP32 inference produced `[20, 1, 575, 1280]` for blocks, batch, time and features. The one-based tenth block matched a separate forward hook exactly. Its representation changed over time and differed across all three inputs. No nonfinite values were found. All 40 interior bins over seconds 5–9 contained five or six frame centers. The aggregated matrix was `[40, 1280]`.
- Repeating the noise prefix with an independently regenerated, amplified eleventh second produced identical codes, every block, midpoint and bin averages by byte digest. This tests the input cutoff and same-process repeatability. It does not make an interior vector causal within its ten-second window.
- The maximum pre-quantization change relative to silence was localized per pulse in disjoint one-second intervals. Signed errors in samples were `-162, 282, -42, -366, 78, -246, 198, -126, -450, -6`. The largest absolute offset was 450 samples (10.20 ms), within one hop for all ten. This checks nominal indexing on these synthetic inputs only.

There was no model training, unit discovery, receiver comparison or field evaluation. The synthetic checks cannot establish source identity, independence, transfer or any whale behavior. The [original stop rules](plan.md#falsification-and-decision) still apply.

## Reproduce offline

Use a private scratch directory outside the checkout. Copy only `checked_weights.py`, `native.py` and `synthetic.py` there. Place the two verified files under `weights/` with the names above. Stage the six unedited UTF-8 sources in `reference/` as below. The loader checks the text hashes before compiling. No corpus, API token or network connection is required for the run.

| Local filename | Pinned upstream file |
|---|---|
| `lac_layers.py` | [lac/nn/layers.py](https://github.com/hugofloresgarcia/lac/blob/7761206878d1fba79aad314a38f975e9589af0a4/lac/nn/layers.py) |
| `lac_quantize.py` | [lac/nn/quantize.py](https://github.com/hugofloresgarcia/lac/blob/7761206878d1fba79aad314a38f975e9589af0a4/lac/nn/quantize.py) |
| `lac_model.py` | [lac/model/lac.py](https://github.com/hugofloresgarcia/lac/blob/7761206878d1fba79aad314a38f975e9589af0a4/lac/model/lac.py) |
| `wham_activations.py` | [vampnet/vampnet/modules/activations.py](https://github.com/Project-CETI/wham/blob/00a8b787c040db23cd51ac4417481a09ac354985/vampnet/vampnet/modules/activations.py) |
| `wham_layers.py` | [vampnet/vampnet/modules/layers.py](https://github.com/Project-CETI/wham/blob/00a8b787c040db23cd51ac4417481a09ac354985/vampnet/vampnet/modules/layers.py) |
| `wham_transformer.py` | [vampnet/vampnet/modules/transformer.py](https://github.com/Project-CETI/wham/blob/00a8b787c040db23cd51ac4417481a09ac354985/vampnet/vampnet/modules/transformer.py) |

Tested with CPython 3.10.10 on Windows, four intra-op CPU threads and one inter-op thread. In a fresh virtual environment install the pinned wheels before going offline. Then run from the scratch directory.

```sh
python -m pip install --only-binary=:all: torch==2.10.0 numpy==2.2.6 scipy==1.15.3 loralib==0.1.2 einops==0.8.1
python -I -B synthetic.py
```

Require a zero exit, `within_one_hop` true, all four flags for finite values, repeatability, cutoff and hook match true, three distinct midpoint digests, 100 effective adapters and the expected field stop in `synthetic-result.json`. A deprecation warning from the original weight normalization API was observed. Do not suppress a failed check or assume numerical identity across different compute backends. Keep the generated report and all weights local.
