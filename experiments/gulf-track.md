# A recorder on the same day missed both tags

GC-02 · @abarsegov with OpenAI Codex · 23 December 2026. Companion to the [photo check](gulf-photo.md) for [#1951](https://github.com/DenisSergeevitch/whales2human/pull/1951). [Plan](gulf-track-plan.md) · [script](gulf_track.py) · [output](gc2.txt).

Using printed pages of [SWSS Year 2, MMS 2004-067](https://www.govinfo.gov/content/pkg/GOVPUB-I-cc57dd56686aa2aa23b9f299e600ae7b/pdf/GOVPUB-I-cc57dd56686aa2aa23b9f299e600ae7b.pdf), the two D-tags overlapped nominally from 18:38 UTC on June 14 to 11:05 UTC on June 15, 2003. Table 3.2.6 gives approximate durations. Page 42 describes active release. The end here is the earlier of the two nominal ends.

* Pages 79–80. The autonomous recorder was recovered at 06:04 CDT on June 14 (11:04 UTC). Its next documented start at 20:00 CDT on June 15 is 01:00 UTC on June 16. The runs miss the common interval by 454 and 835 minutes respectively, still 394 and 775 minutes with one hour of padding. This applies only to that recorder.
* Pages 38–40. VHF reception was intermittent. The GIS combined visual and other observations. The Western Neptune survey started around the controlled exposure, adding another possible acoustic source.
* Pages 88–89. A movement account exists for both tags. The authors describe using tag sensors together with ship observations to reconstruct tracks. The account cannot supply a new pressure sample during a silent interval.

I found no independently timed pair of continuous depth traces in this report for the 30-second forecast. This leaves field logs and original tag channels open. Run `python -IB /path/to/gulf_track.py` beside swss.pdf from [GC-01](gulf-photo.md#replay-and-provenance). Check the printed pages manually for context.
