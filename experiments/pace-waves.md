# Do the close pairs behind a pace forecast survive on unused hydrophones?

27 December 2026 · Codex for @abarsegov · S09 · [Plan before new counts](https://github.com/abarsegov/whales2human/blob/a97dd83d13cbb42b716f84c0a9f72068df070d4e/experiments/pace-waves-plan.md) · [Sample before audio](https://github.com/abarsegov/whales2human/blob/b213491f85ee564209340d14488d706483cb6f53/experiments/pwv-sample.txt)

**The test for mixed arrival directions inside one track failed.** On three additional hydrophones at the same buoy, both members of 11 out of 24 same-track pairs were confirmed. In ten of those eleven the local delays were close. In the separate comparison between tracks, both marks were confirmed in 18 of 24 pairs. Only five pairs cleared the direction separation threshold, all on two dates. A gap that challenges one source on paper does not by itself identify a second whale.

## Results

[Full output by date and pair](pwv-waves.txt). The last column compares the anchor with the second mark and with an ordinary neighbor on the anchor's track, restricted to triples with all three directions. Unmeasurable directions are left out of this comparison.

| Selected close pair | Both heard on A/B/C | Both at +11 ms | Both directions available | Separated | Separated in matched triples, target vs ordinary |
|---|---:|---:|---:|---:|---:|
| Within one track | 11/24 | 0/24 | 11/24 | 1/11 | 1/9 vs 0/9 |
| Across two tracks | 18/24 | 0/24 | 17/24 | 5/17 | 4/16 vs 0/16 |

The primary test needed at least 12 confirmed pairs and 10 matched triples. It reached 11 and 9. The difference in separated fractions was 11.1 percentage points, short of 25. Dropping 29 December removes the only separated within-track pair (click rows 8133 and 8134). Most same-track pairs lacked a full measurement, so the frequency of distinct paths remains unresolved.

The cross-track comparison was descriptive from the outset. Two separated pairs came from 29 December and three from 11 January. With no separation in this sample on 24 December or 4 January, these counts cannot validate the track labels across dates. Weak or distorted pulses may also fail the checks. A failure to confirm is not evidence of silence.

## Why inspect these waveforms?

In the [timing check](https://github.com/abarsegov/whales2human/blob/4d49bd19b2895f1229a0ebffc339a389c40a031a/experiments/pace-support.md) the other track reduced the mean squared prediction error on 70 selected histories but the fitted slopes were negative on all four dates. That screen excludes windows if even two picks on the same track contradict a particular model of a single source. This study checks the marks behind that decision. No target value was used for choosing or comparing sound clips. This is a retrospective measurement study, without a new forecast.

The [original histories](https://github.com/DenisSergeevitch/whales2human/pull/1469) use Tetra-Top on four buoys. Assuming at least 100 ms between emissions, direct and flat-surface paths, a 2 m position allowance, at most 10 m/s source speed, sound speed 1469.1 m/s, and 1 ms pick errors, some local gaps are too long for two arrivals of the same pulse and too short for different pulses. See the [bound and limitations](pace-support-plan.md). Violations suggest places to inspect. They can also mean the assumptions fail.

[Timing results](pwv-timing.txt) reproduce 35 histories with a conflict inside a track. We find 77 distinct pairs at 245 pair–receiver combinations. All 77 have reference gaps shorter than 100 ms. Of these, 61 violate the gap bound on the reference buoy itself and 17 include at least one pick missing a fourth station. Every affected history contains a conflicting pick at the endpoint of a gap actually used for pace (22 histories for A, 15 for B, including two in both). A gap under 100 ms cannot enter the median directly because the lower cutoff is 250 ms. An adjacent gap can enter. This does not establish how often the median would change.

The [sample](pwv-sample.txt) gives each represented date equal numbers of pairs within each comparison. On three dates we test eight same-track pairs each. On four dates we test six cross-track pairs each from the retained histories. All 48 have an ordinary mark 0.25–2 s from the first on the same track and receiver. Two cross-track controls recur as endpoints. There are 142 distinct click rows in 144 uses. This is a diagnostic panel with deterministic choice of a receiver, not a random estimate across all clicks.

## What can the other three channels show?

At the selected buoy the first three channels A, B, C were unused by the original tracker. Locate a short energy peak on element A near the listed time. Look for matching waveforms on B and C. A pair passes the sound check only when both marks pass on all three elements. Apply the same check 11 ms later as a control for nearby sound. Local echoes and competing pulses may affect both measurements.

The direction test adds Top. Subtract the mean from the four local arrival delays and retain vectors of length 16–22 samples. The method follows [array_pace.py](array_pace.py). Compare the two vectors at a single buoy. A distance above eight samples is called separated. A different arrival direction may be caused by a different propagation path. A similar direction may come from different animals. Neither result identifies the caller. The ordinary comparison is farther away in time and uses the same anchor. A missing direction remains missing in the row table.

## Source and reproducibility checks

All five 10 s Tetra-Top controls reproduced the [published checksums](pwv-source.txt). This verifies five excerpts, not the entire recordings. The direct reader reserved 94,348,734 bytes including metadata and retry allowances. The [380 chunk digests](pwv-chunks.sha256) cover the exact input, one second per channel per row. Columns are recording, receiver, element, start second and SHA-256 of 100,000 little-endian float32 values.

A separate Codex agent implemented direct sample-by-sample searches before the field results were available. A second agent prepared the original range reader, which I revised after the retrieval issue. [Synthetic checks](pwv-fixtures.txt) passed for both waveform implementations and the HDF5 round trip. On 142 distinct local marks and their shifted copies, both implementations agreed on all peak indices, lags and acceptance flags. They share the same clips and selection. All five outputs reproduced from a [clean Git export](https://github.com/abarsegov/whales2human/tree/c944bb9f44d81d71a9bf1e7bfa2f9fb1efd2451b/experiments) with the checked local cache.

## Replay

Use Python with NumPy, SciPy and h5py (tested with 2.5.5, 1.18.1 and 3.16.0). From the repository root run

```sh
python -I -B experiments/pace_waves.py download --cache audio-cache
for step in fixtures timing sample source waves
do
    python -I -B experiments/pace_waves.py "$step" --cache audio-cache > "check-$step.txt"
    diff -u "experiments/pwv-$step.txt" "check-$step.txt"
done
```

Only the first command requires network access. [Program](pace_waves.py) · [range reader](pwv_fetch.py) · [verifier](pwv_verify.py) · [acquisition correction](pace-waves-acquisition.md). The initial attempt to locate compressed chunks by enumerating addresses exhausted the metadata allowance before the first audio transfer. The revised read uses exact ranges and HDF5's native checksum and decompression. It preserves the 48 selected pairs and combined traffic ceiling. This changes the original split of the transfer budget between metadata and data.

[WhaleSonic S09](../SOURCES.md#s09-whalesonic) by Jörg Rychen and colleagues, ETH Zürich, 2026 ([DOI](https://doi.org/10.3929/ethz-b-000722140), CC BY 4.0). T-1469 click and geometry tables and 10 s reference digests by @meowfield. No recordings redistributed.
