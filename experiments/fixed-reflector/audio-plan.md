# Can the early timing witnesses be seen in the recorded pressure?

FL292 · 31 December 2026 UTC · @abarsegov with OpenAI Codex.
Audit [FL290](timing-plan.md) and [FL291](rates-plan.md) using
native samples, without reusing direction templates or separating
overlapping pulses. This is targeted verification after inspecting
the timing results.

## Inputs and reuse

Use the [four FLACs](audio.tsv) from the NOAA NCEI ADEON archive,
Blake Escarpment. #5438 events.tsv at 479b27ef94182655e8f72458f859ca51bd9ac5ec
defines IDs, files and expected marks. Full file digests in that
table. Hold all four channels on each receiver, A (AMAR384) and
B (AMAR705), and both receivers together per UTC day. Native
frames, 16 kHz, no resampling, offsets between stations free.
File 230 on 1 November 2019 has five selected windows and file
446 on 5 November has seven. Keep all parent and forward cases.
Both days have already been searched and used for calibration in
#5438, including parent data related to #3063. No split or
prospective validation. Repeated emitters or equipment effects
across days possible. Store no waveform in the repository.

Known faults checked at tools/known-faults.csv Git blob
8dbdb7b6efee2d3a16fcdfc8b253a77e69cfa93f. Avoid estimated
ranges, positions, deployment depths, compass headings and track
IDs. No inference from internal pulse spacing, start of activity
or silent times. Keep a 20 dB local contrast check. Unrelated
animals, propellers, masking and hum remain possible. These are
anonymous pressure landmarks with no assigned whale, behavioral
state or verified reception. The original event links are inputs
and never validated as communication by this check.

## Prespecified extraction

Use three landmarks per trigger. On the merged station take the
earlier of t1 and t2 as a target for a **single** observed peak.
On the other station take p1 and p2 separately in time order.
At each target inspect ±512 frames (32 ms). Select the largest
sum of squared first differences over four channels and twelve
consecutive frames [f−6,f+6), differences indexed by the later
sample. Break ties toward the earlier frame. Compare to the median
energy over that same search window. No denoising or tuning.
Check for PCM rails, plateaus and secondary local maxima outside
±64 frames that are within 3 dB of the winner. Report shifts and
pressure contrast for every target. Count as a recovered time
with |shift| ≤64 frames, ≥20 dB, no rails and a unique winning
frame. Report a stricter subset without a near rival. Repeat
the count at offsets −4000, −2000, +2000 and +4000 frames using
identical search rules without assigning echoes or evaluating
statistical significance. Overlapping windows count as dependent.

Replace the two earlier timestamps per launch by their detected
peaks and use all rows for each file. Apply the joint rate bound
at 4 and 8 ms with and without clock limits. Require recovery of
every contributing earlier time for a file-level verification,
otherwise mark that comparison unverified. Also check the original
two-launch witnesses B6101735 with A911000 and B7992945 with
A2758737 separately with their four earlier peaks. Retain only
the >20 m/s claim if its recalculated lower bound exceeds 20
with the corresponding timing and rate assumptions and the needed
peaks pass. State whether near rivals affect either witness. Do
not silently replace a failing peak, select new dates or claim
these peak measurements validate the presence of two arrivals at
the merged end. Include a failure if any required FLAC is missing.
