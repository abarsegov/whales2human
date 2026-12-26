# Peleng · S8 · Which natural recordings could test the synthetic findings?

**26 December 2026 UTC · Public metadata only · No eligible field panel established**

Two leads document sperm-whale activity in recordings made in 2026. The first has a promising multi-channel acquisition chain. The second has long continuous coverage. Neither documents the combination of independent encounters, paired receiver measurements, access terms and controls needed to proceed. A separate 2026 release from Norway is a useful engineering lead, but its original recordings are older. See the [eight-row evidence table](s8-sources.csv). Rows describe leads and systems, not statistically independent units.

## Criteria retained

The [original sampling contract](plan.md#sampling-contract-before-any-fitting) remains stopped. The [W v1.1 clock change](clock-v1.1.md) did not change the field constraints. The fixed [WhAM weights](https://zenodo.org/records/17633708) were released in December 2025. Only verified original capture on or after 1 January 2026 UTC can pass the external date screen. Replay of earlier sound, derivatives, unresolved exposure or missing evidence of separation still disqualify. An acquisition date says nothing conclusive about whether the model has encountered the same animals.

The protocol needs 16 development components plus 12 external components on each of two other acquisition chains. The custodian must merge dates, deployments, plausible shared events, copies, animals and social groups **before** counting. A qualifying encounter needs independent species evidence, a continuous 120 s interval on two calibrated passive channels with residual timing error at most 1 ms, and a separate 120 s independently monitored no-detection interval within six hours under the same conditions. See the [full signal rules](plan.md#from-continuous-pressure-to-candidate-states). No eligible component is claimed or assigned in this note.

## Leads with compatible dates

### SY Witness, Norwegian Sea

The [September survey report, sections 3.1, 4.1–4.3 and Tables 2–3](https://www.fiskeridir.no/english/marine-scientific-research/cruises-2026/_/attachment/inline/d9445926-330a-4af4-a3ac-ebad1b4e3eec%3A7718dcfbb998656d48b383db31eec0f2dcdb1c35/GRL-AR-2026-06.pdf) documents an expedition on 9–19 May 2026. Four hydrophones fed a common SAIL acquisition card at 500 kHz per channel. The recordings are described as lossless four-channel 16-bit WAV. Channels 0 and 1 have a nominal response spanning the analysis band, with a reported 10 Hz high-pass filter and 6 dB gain. These details support a timing and calibration inquiry. They do not certify an actual end-to-end calibration or the required residual clock bound.

- The acoustic survey records 42 sperm-whale detections. Its grouping rule uses the timing of click trains, including a two-hour silence criterion. Those groups cannot supply independent encounter boundaries for this protocol.
- The visual survey lists six sperm-whale encounters on five reported dates. One animal was photo-identified. These are not six documented, mutually disjoint animal groups. The observation times require clock reconciliation before deriving UTC dates or matching acoustic effort.
- Even crediting all six visual encounters separately would provide at most six candidates from this evidence, fewer than twelve needed to fill a chain. The two on the same reported date cannot automatically be counted separately. A shared deployment or unresolved animal links can collapse the count further. This is a ceiling based on the published visual list, not an estimate of all encounters in the ocean.
- The linked [Zenodo deposit](https://zenodo.org/records/17571111) is a PAMGuard settings record from November 2025. Its public API lists a single PSFX file. Neither that configuration nor the report establishes permission or access to the May 2026 recordings.

**Decision.** Retain as a hardware and encounter-provenance lead only. No raw survey accession with documented reuse, residual timing, paired background intervals and sufficient independent rosters was verified. No attempt was made to reconstruct events from acoustic detections.

### Terceira, Azores

The [Scripps project account](https://sael.ucsd.edu/2026/09/25/listening-to-the-deep-long-term-cetacean-acoustic-monitoring-in-the-azores/) documents a 10–11 September 2026 interval from a year-long mooring. It describes continuous passive recording with a HARP at 200 kHz and an active fisheries echosounder. The latter does not establish a second synchronized passive measurement. The account describes mixed-species periods. No independent single-species encounter interval, full paired-channel access terms, sensor calibration, animal roster or monitored matched background was established.

**Decision.** The dates of the illustrated interval are compatible. Do not assign that date to the whole deployment. The documented mooring contributes at most one connected deployment under the sampling rule, regardless of its hours of coverage. This account alone cannot fill a chain.

## Development lead and overlap risks

[WhaleSonic at ETH Zurich](https://doi.org/10.3929/ethz-b-000722140) is listed in 2026 under CC BY 4.0. The [technical README](https://www.research-collection.ethz.ch/server/api/core/bitstreams/a6133741-708a-4160-90e6-0ccc51df0a5d/content) dates the field season to November 2023 through January 2024. Publication year cannot make these recordings independent under the date rule. Incomplete release training manifests also prevent certification of exposure status. Multiple cetacean species co-occurred.

| System | Public evidence | Consequence |
|---|---|---|
| Drifting buoys | 82 HDF5 recordings, about 78 hours, calibrated 24-bit pressure at 100 kHz, reported timing within a microsecond of UTC | Strongest engineering lead here. Check the specific pair, acquisition clock, gains and linked encounter records before considering development. |
| Bottom array | Seven channels at 200 kHz, about 52 days spanning the buoy campaign, reported RMS timing below 7 ms | The published RMS specification does not certify a 1 ms residual bound. This is not evidence that all pairs fail. |
| Stereo examples and test emissions | Eight short stereo examples at 48 kHz and documented speaker transmissions | Link examples to their parent intervals or quarantine. Exclude artificial transmission periods from natural observations and backgrounds. |

Treat coincident buoy and seabed measurements as potential views of the same event. Recording counts, individual channels and example files do not increase the number of independent encounters. The collection, metadata, accompanying notebooks and example files are one provenance lead. Only text metadata were inspected. No reuse decision for individual third-party content is implied.

## Date and catalogue checks

- [NOAA's account of the Gordon Gunter survey](https://www.fisheries.noaa.gov/science-blog/diving-deep-sperm-whale-clicks) was published in June 2026 and describes June–August **2025** acquisition. The separate [SEFSC moored record](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3ASEFSC_GOM_Moored_Raw_Data) lists 2016–2017 coverage. Do not merge these sources by region or infer that they cover all NOAA activity.
- A [2026 CETI publication](https://doi.org/10.1038/s41598-025-27438-3) describes a birth in July 2023. Multiple media views remain one event. The [S04 project inventory](https://github.com/DenisSergeevitch/whales2human/blob/5672986b2de24ecd17058e619f5063b5ca726175/SOURCES.md#s04-may-recordings) documents May 2018 material and overlapping tag views. Its separately hosted file permissions were not established. Neither is a confirmation source.
- The [NCEI passive archive](https://www.ncei.noaa.gov/products/passive-acoustic-data) lists a [DCLDE 2027 folder](https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?delimiter=%2F&fields=prefixes%2CnextPageToken&maxResults=1000&prefix=dclde%2F2027%2F). The four project prefixes and the [workshop description](https://www.dclde.org/challenges-and-data-sets) concern right whales, fin whales and killer whales. A workshop year does not give original capture dates or establish a qualifying sperm-whale panel. No challenge files or evaluation material were opened.

## Scope, verification and stop

This bounded search covered official survey and project reports, archive metadata and project-level discovery in NOAA/NCEI, ETH, Zenodo and European data catalogues. It is not an exhaustive census. The Witness report, Scripps account, ETH technical README and the [DataCite](https://api.datacite.org/dois/10.3929/ethz-b-000722140) and [Zenodo](https://zenodo.org/api/records/17571111) metadata resolve the key distinctions between acquisition, publication, file type and access. No waveform, annotation file, individual identifier list, assessment, or third-party working copy was used. No external contact was made.

The narrowest missing evidence is a documented set of independently observed, linkable encounter intervals with permitted synchronized recordings and matched background. The [noise diagnostic](s7-status.md#a-noise-floor-effect-in-the-reference) makes a measured receiver background especially important. Any later inventory must link deployment and duplicate risks before splitting and must stay in coordinator custody for confirmation. The previous synthetic stops remain in force. Finding a compatible source would not by itself establish a working discovery method or authorize a field conclusion.
