# Can a program compress the interleaving of two pulse streams?

26 December 2026 UTC · @abarsegov with OpenAI Codex · Exploratory representation search on [S19A](../SOURCES.md#s19a-retagged-deployment). [Frozen search](https://github.com/abarsegov/whales2human/blob/71d97a4280ec04eb2a9685feef481db9dfea28b1/experiments/dialogue-plan.md) · [Calibration lock](https://github.com/abarsegov/whales2human/blob/1ed2a79cdc754337876b94ee92d41272a1e2eee1/experiments/dialogue-calibration.md) · [Accounting check after scoring](https://github.com/abarsegov/whales2human/blob/4517a913a8a24f94a4c726150f9ae186340491be/experiments/dialogue-accounting.md).

**The winning representation saved 154 bytes of event data. Describing the search and its choices cost 962 bytes.** The complete joint archive was **808 bytes larger** than one using local history and shared activity. Both reconstructed all 16,822 annotated pulses exactly to one millisecond, including ties. This result fails the planned description-length test. The test also failed to pay for the program on synthetic streams with a strong interaction. It provides little evidence against coordination in real whales.

## What the model was allowed to invent

Two isolated language-model sessions received an anonymous sequence format, a 1,400-byte source limit and the objective of making unseen series shorter to encode. Each invented one deterministic transform of up to 64 already decoded points. Neither saw the data, prior scores, synthetic rule or the other's proposal. They received no call classes or behavioural labels. We froze both proposals and did not feed results back.

[Candidate one](candidate_one.py) compares how recently each channel produced a point and how long its latest points span, using the pooled median interval as its scale. [Candidate two](candidate_two.py) tracks short and long time scales, channel persistence, balance and coincidences. The search could invent internal groupings, but the interface was fixed to a context for predicting pulse occupancy. We did not search arbitrary whole-program codecs. Nothing in the calculation requires assigning a human interpretation to the states.

## What had to be recovered

The [Dominica Sperm Whale Project archive retagged by Assayag, Gero, Paradise and Diamant](https://doi.org/10.1080/09524622.2026.2684665) supplies already annotated rows. We selected one view per date as in [#3315](https://github.com/DenisSergeevitch/whales2human/pull/3315), excluding 890 other-view rows, 11 with unusable timing and one with too few clicks. We expanded the 3,031 retained rows into pulse timestamps, dropped the row boundaries, translated each recording series to start at zero and sorted the pulses with their local channel bits. We kept 87 repeated same-channel marks and 143 cross-channel coincident timestamps. All input series were retained. [Inventory](dq01.txt)

The target is this ordered event stream. It preserves timing, interleaving and simultaneous activity to the chosen precision. It does not restore original audio, absolute time, missing pulses, original coda partitions or individual identities. Annotations already impose choices about which pulses belong to a coda. A channel denotes focal or nonfocal marks on one tag. More than one animal can be on the other channel.

There are 147 series on 14 dates. Linking 31 March and 1 April 2015 gives 13 outer blocks. Earlier analyses on the same data include [#1111](https://github.com/DenisSergeevitch/whales2human/pull/1111) and [#2756](https://github.com/DenisSergeevitch/whales2human/pull/2756) on labelled forms and [#1852](https://github.com/DenisSergeevitch/whales2human/pull/1852) on order. These dates are reused. A held-out score here means exclusion from the choice of program.

## Byte accounting

For each recording the decoder starts empty. It assigns probabilities to both channel occupancy bits before seeing either, in successive 32 ms bins. Offsets within a bin, counts, end markers and escapes for long gaps are encoded exactly. Both channels use the same clock. Common framing and run-length skips depend on the combined stream in every version. Version A restricts the probability model to each channel's own past. The entire transport is not two independent point processes.

| Probability model | Mean bits per pulse before extension charges |
|---|---:|
| A · Own elapsed time and last interval | 13.067792 |
| B · A plus pooled recency and tempo | 12.912563 |
| C1 · B plus representation one | 12.827695 |
| C2 · B plus representation two | 12.888971 |

For each outer block the two programs were compared by equal mean bits per pulse across inner validation blocks from the other dates only. Each series starts cold, so no training tables need to be sent. The first representation won on all 13 splits. Replacing all scores of each held-out block left its selection unchanged. [Per-block packets](dq04.txt) · [Omissions and selection check](dq05.txt)

| Complete package | Bytes |
|---|---:|
| B, including framing | 26,642 |
| Selected C, including framing | 26,488 |
| Both proposed source files, zlib level 9 | 949 |
| One selector per block | 13 |
| C with descriptions and selectors | **27,450** |

The decoder, arithmetic coder and shared update engine form a common language supplied to all models. Each packet carries a byte length and each block a packet count. Both compressed extensions are charged once. Our second pass serialized both archives and verified their reconstruction in memory. The primary equal-block gain was **+0.084869 bits per pulse** before charges, **+0.066923** after selectors and **−0.384391** with program cost spread over all pulses. The pooled total penalty was 6,464 bits. Different weighting explains why these summaries need not scale exactly. No individual block paid its share. Omitting any single block left the net gain negative. Removing the four blocks with repeated named wearers left nine and a net −0.514071 bits per pulse. Unknown and nonfocal identities remain unresolved.

## What might have looked like coordination

Among the 154 raw bytes saved, **33 were saved on the 65 series with only one observed channel**. The largest date contributed 69 bytes. The 41 series with cross-channel ties contributed 87. These partitions overlap. A compact description can exploit the timing of marks from a single channel or how the table was constructed. [Independent archive accounting](dq06.txt)

Twenty synthetic replicates had independent renewal clocks under shared changes of activity. Ten included an extra rule that often puts a pulse on the other channel in the following bin. Every replicate repeated the same program selection and exact decoding.

| Calibration | Median net bits saved per pulse | Range | Pass |
|---|---:|---:|---:|
| Shared activity alone | −0.47446 | −0.49156 to −0.45632 | 0/20 |
| Planted dependence | −0.36807 | −0.37969 to −0.35734 | 0/10 |
| Observed annotations | −0.38439 | One corpus | No |

Every planted score exceeded every shared-activity score. The observed score also exceeded all the latter. The renewal simulations omit much of the real within-channel structure and annotation process. Their separation is a sensitivity diagnostic, not a test of communication. The planned gate required at least eight planted replicates to both clear the threshold and cover their costs on a majority of blocks. None did. [Calibration summary](dq03.txt)

**Next decisive check.** Freeze the representations before obtaining new synchronized encounters with separately resolved sources. Keep an explicit single-channel comparison, match detection and occupancy patterns in the null controls, and test whether the extra representation cost is recovered as more series accrue. Do not infer a unit of communication from this result.

## Replay

From this commit on `abarsegov/whales2human`, branch `codex/dialogue-code`, Python 3.12 standard library. Download the [pinned S19A table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) with the original terms and set `CSV` to its path. Its SHA-256 is checked. The paths below assume a fresh checkout. No raw or compressed pulse record is distributed.

```sh
python experiments/pulse_source.py "$CSV"
python experiments/pulse_bits.py
python experiments/pulse_roundtrip.py
for i in 0 1 2
do
  python experiments/pulse_score.py "$CSV" simulate "$i" 3 > "repeat-$i.txt"
  diff -u "experiments/dq03-$i.txt" "repeat-$i.txt"
done
python experiments/pulse_calibration.py repeat-0.txt repeat-1.txt repeat-2.txt
python experiments/pulse_score.py "$CSV" real
python experiments/pulse_score.py "$CSV" challenge
python experiments/pulse_pack.py "$CSV"
```

[Input mapping](pulse_source.py) · [State updates](pulse_model.py) · [Arithmetic coder](pulse_bits.py) · [Encoder](pulse_encode.py) · [Separately implemented decoder](pulse_decode.py) · [Round-trip cases](pulse_roundtrip.py) · [Selection and controls](pulse_score.py) · [Calibration summary code](pulse_calibration.py) · [Archive verification](pulse_pack.py)
