# Peleng · S28 · Can frozen WhAM recover the order of spectral signs on an irregular clock?

**26 December 2026 UTC · Prospective synthetic experiment · Lock before creating S28 inputs**

[S27](s27-status.md) found different contrast magnitudes with identical codes, but each paired draw shared a sign sequence. Here the target is that coarser sequence. Drop the one-event-per-100-ms assumption. Ask separately whether there is a pulse, which of two frequency bands has more power at the pulse, and which successive pulses change sign. No marked times, event count, run lengths or latent contrast labels enter fitting or blind selection. Acoustic power supplies supervision. This is a measurement probe, not unsupervised discovery.

## Irregular source

Use NumPy PCG64 SeedSequence([26122728, i, stream]). Train on 0–23, test on 24–47 and reserve 48 for engineering. Render 11 seconds at 16 kHz. Stream 0 starts at an integer from 640 through 1919, then draws 200 integer increments from 1280 through 2560 inclusive. Keep centers below 175360 samples. Do not align centers to scoring edges or discard inconvenient examples. Stream 1 draws two phases per pulse and a single gain as in [S12](s12_source.py). Streams 2 and 3 draw receiver noise with the same schedule. Use the same orthogonal carriers and energy matching. Stream 4 draws training marks independently and uniformly on [−.9,.9].

For each test draw stream 4 first draws one fair sign per pulse (2 × integers(0,2) − 1) then independent magnitudes uniform on [.15,.85]. **Spread** multiplies the signs by these magnitudes. **Binary** uses the same signs with magnitude c = √((.15² + .15 × .85 + .85²)/3), matching the expected second moment. **Flat** uses +c throughout. **Noise** removes the pulses. Share phases, gain, timing and background between these cases. Test A, independent receiver error B and an A crop advanced 7/16 s (E). Keep all pulses with centers in the absolute [6,10) s scoring window for evaluation, even at the edges.

## What the fit sees

Use the pinned W v1.1 encoder with its first four streams and the same block 10. Retain the **individual** native frames grouped by the original S4 clock inside [6,10) s. For frame index f (zero based) use absolute center in 16 kHz samples of 16000 − advance + (f + .5) × 768 × 16000 / 44100, advance 0 or 7000. There is no pulse grid. Do not fit a lag. Keep the paired targets and features at that center.

Take 512 pressure samples centered on the nearest native sample (ties to even, 256 samples on either side, right end excluded). Sum squared real FFT magnitudes in bins 64…151 and 152…240 inclusive (2–4.75 and 4.75–7.5 kHz). The acoustic pair P is total power and low minus high, both divided by that record's mean total power across the selected frames. This normalization makes the event threshold relative. The chosen bands and pulse duration favor P.

Use only original-A training records. For H (WhAM block 10, primary) and D (codec embedding), subtract each record's own temporal feature mean. Stack frames, accumulate in float64, and fit the two P coordinates simultaneously by ridge regression with intercept equal to the global training target mean. For X centered as above and centered targets Y, use (XᵀX + λI)⁻¹XᵀY, λ = .1 trace(XᵀX)/dimension. HR is the same WhAM regression with P rolled forward by floor(number of frames / 2) within each training record. Keep P as direct comparator. Freeze and hash all three fits before test extraction. No source labels or fitted calibration threshold. At test, apply each map to one centered record at a time. No across-view pooling.

## Blind calls and scoring

Use A, B and E separately. Visit frames in decreasing predicted total power, earlier frame on ties. Keep scores ≥2 unless within 50 ms inclusive of a retained peak. Sort retained peaks by time. Each receives sign +1 if predicted contrast ≥0 and −1 otherwise. Seal all peaks and continuous predictions before generating the evaluation table. The selector has no access to source event times or signs.

Pair a peak to a true event if within one native frame (768/44100 s inclusive). This matching is unique because true events are at least 80 ms apart and selected events are over 50 ms apart. For each record compute three F1 scores, each twice the number of hits divided by the sum of predicted and actual counts. Count empty versus empty as one.

* **Timing** counts matched peaks. **Marked** counts matched peaks with the right sign, using the same denominator.
* **Switch** compares adjacent sign-changing pairs within the true and predicted event lists. A predicted change is a hit only when both events match consecutive true events and both signs are right. No preceding event outside the scored window is needed.
* **Supplied-time diagnostic** after lock reads the predicted contrast at the frame closest to each true pulse, earlier on ties, irrespective of event score. Count the fraction of correct signs. This cannot rescue blind detection.

A draw passes timing at F1 ≥.90, marked at F1 ≥.90, and switch at F1 ≥.80. Each joint count requires that draw to pass in all three views. Also report ≥.90 supplied-time accuracy jointly. **Blind order recovery** requires timing, marked and switch together on the same ≥20/24 draws across Binary and Spread and their three views, ≥20/24 Flat draws with marked F1 ≥.90 and zero predicted changes in all views, and ≤3/24 Noise records with any peak in each view. Report each component separately. No rescue from another arm. A pass would apply to coarse ordering, not exact discreteness.

## Budget and stops

One frozen fit and pass. Four engineering encodes, 24 training inputs and 288 test inputs. Check the unpooled path by pooling back and comparing to the original S4 encoder on the engineering pair, including repeatability. Check exact ticks, common pressure interior across crops, independent draws, no native input duplicates within the study or against S12, S13, S15, S20, S22, S24, S26 and S27, relative energy error <1e−10, finite features, normal equations to relative tolerance 1e−8 and archive digests. Independently replay selections, source truth, scores, gates and fitted outputs. Limit extraction to one GPU hour, analysis to 25 CPU minutes and derived files to 512 MiB. Fail closed on mismatches, numerical failure or overrun. No retuning. No field data or external assessment materials. Earlier stops stand.
