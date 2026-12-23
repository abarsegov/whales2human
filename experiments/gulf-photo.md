# Two photo labels cannot identify the two June 14 tags from these records

GC-01 · 23 December 2026 · @abarsegov with OpenAI Codex. Source check for [#1991](https://github.com/DenisSergeevitch/whales2human/pull/1991) and the 2003 pair in [#180](https://github.com/DenisSergeevitch/whales2human/pull/180). [Plan](gulf-photo-plan.md) · [code](gulf_photo.py) · [output](gc1.txt).

The four SWSS PhotoID records on 14 June 2003 represent **one label three times and another once**. The same catalogue as indexed in [OBIS](https://obis.org/dataset/90a3a911-2ac5-46f8-87a4-eaa6ae571421) and [GBIF](https://www.gbif.org/dataset/d803fb46-e353-4a95-9bd7-49c19ebf7911) agrees on all four catalogue numbers, labels and times. Those are two presentations of one source. The event fields give times to the second without a zone suffix. I found no tie to either focal code in those four records.

The [SWSS Year 2 field report](https://www.govinfo.gov/content/pkg/GOVPUB-I-cc57dd56686aa2aa23b9f299e600ae7b/pdf/GOVPUB-I-cc57dd56686aa2aa23b9f299e600ae7b.pdf#page=54), Table 3.2.6, places sw165a at 18:35 UTC and sw165b at 18:38. The first possible common time is 18:38. This uses the report's deployment clock. It does not settle the plotted timing discrepancy in #180.

| Reading of the four times | Records at or after both starts | Distinct photo labels then |
|---|---:|---:|
| UTC | 0 | 0 |
| Local daylight time, add five hours | 3 | 1 |

Under UTC the latest photo record is 29 min 18 s early. Under local daylight time all three potentially overlapping records share one label. These are upper bounds. Restricting to the actual tag end times cannot add a second label. An earlier photo might identify a tagged animal via a separate explicit crosswalk.

Two details matter when looking for that crosswalk. [Table 3.2.8](https://www.govinfo.gov/content/pkg/GOVPUB-I-cc57dd56686aa2aa23b9f299e600ae7b/pdf/GOVPUB-I-cc57dd56686aa2aa23b9f299e600ae7b.pdf#page=63) places both tags in group 3 with about 20 whales in the area. [Printed page 40](https://www.govinfo.gov/content/pkg/GOVPUB-I-cc57dd56686aa2aa23b9f299e600ae7b/pdf/GOVPUB-I-cc57dd56686aa2aa23b9f299e600ae7b.pdf#page=51) names the three D-tagged individuals in the high-quality photo-ID set as sw164a, sw167a and sw167b. The broader statement about photographing every tagged whale on [page 75](https://www.govinfo.gov/content/pkg/GOVPUB-I-cc57dd56686aa2aa23b9f299e600ae7b/pdf/GOVPUB-I-cc57dd56686aa2aa23b9f299e600ae7b.pdf#page=86) is in the satellite-tag cruise section. This leaves open the possibility of other photographs or unpublished field notes.

**What would change this assessment?** A verified photo-to-focal-ID key and timestamp convention could establish identity. A behavioral test would additionally need synchronized, continuous observation of the other whale with known effort. The catalogue alone cannot provide this.

## Replay and provenance

Run `python -IB /path/to/gulf_photo.py --fetch` from an empty local data directory with Python 3.12, pypdf 6.21.4 and curl. Omit the option to use the saved files. The script verifies the report hash, cross-checks catalogue counts with SQLite and tests the cited table entries. Read the section headings and photo summary for the interpretation. The programme initially used a partial download during schema inspection. That download timed out and supplied no results. A complete 749-row field projection, its dataset metadata, the GBIF date slice and the report were retrieved separately. The original Duke archive timed out.

Data from [D. Epperson, BOEM SWSS PhotoID 2002–2005, version 1.0.0](https://doi.org/10.82144/1ff88c37), OBIS-SEAMAP, 2025, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Field evidence from OCS Study MMS 2004-067, Sperm Whale Seismic Study in the Gulf of Mexico, Annual Report Year 2. No original files, photos, locations or label values included.
