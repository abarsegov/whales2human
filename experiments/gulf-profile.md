# Three shared repository identifiers in the Gulf depth catalogue

GC-03 · 23 December 2026 · @abarsegov with OpenAI Codex · [plan](gulf-profile-plan.md) · [script](gulf_profile.py) · [output](gc3.txt)

[#1951](https://github.com/DenisSergeevitch/whales2human/pull/1951) found 2002 filenames under two 14 June 2003 titles. **Each of those filenames has a handle that OpenAlex also assigns to a separate work for the matching 2002 date and tag letter.** A third shared handle connects the first June title to another 2003 date. The original files remain unverified.

Across [the title search](https://api.openalex.org/works?filter=type%3Adataset%2Ctitle.search%3APhyseter%20macrocephalus%20Depth%20Profile&per_page=100&select=id,title,locations,abstract_inverted_index) I get 30 works, 42 locations and 35 distinct repository handles. Eighteen works concern the Gulf. Exactly three handles occur on more than one work. The table lists all three. The date codes are reconstructed from titles as year, day of year and letter.

| Handle | June 14 title | Other title with the same handle |
|---|---|---|
| 1912/2309 | [165a](https://openalex.org/W2601445244) | [September 5, 2002 · 248a](https://openalex.org/W7210176698) |
| 1912/2301 | [165b](https://openalex.org/W2096525913) | [August 26, 2002 · 238b](https://openalex.org/W7209589196) |
| 1912/2401 | [165a](https://openalex.org/W2601445244) | [June 16, 2003 · 167a](https://openalex.org/W7209839832) |

All three shared links have a MAG identifier under the June 14 title and a PMH identifier under the other title. Repeating a handle within one work does not count. The June 14 PMH locations themselves point to 1912/2310 and 1912/2410 for a, and 1912/2306 and 1912/2406 for b. These are leads only. The first direct file request redirected to a human-verification page. No profile was read or joined.

## A second inconsistency

The [Year 2 report, printed p. 40](https://www.govinfo.gov/content/pkg/GOVPUB-I-cc57dd56686aa2aa23b9f299e600ae7b/pdf/GOVPUB-I-cc57dd56686aa2aa23b9f299e600ae7b.pdf#page=51) gives **50 Hz** for type 2 sensors. [Table 3.2.6](https://www.govinfo.gov/content/pkg/GOVPUB-I-cc57dd56686aa2aa23b9f299e600ae7b/pdf/GOVPUB-I-cc57dd56686aa2aa23b9f299e600ae7b.pdf#page=54) assigns both 165 tags to type 2. The 96 kHz column concerns sound. Of the five Gulf 2003 titles corresponding to type 2 in that table, the June 11, 13 and 16 records say 50 Hz original sampling. Only the two June 14 abstracts say **23.53 Hz**. The latter number refers to the original rate in the abstract, distinct from the stated 1 Hz profile export. Processing or mixed metadata could produce a discrepancy. These checks cannot establish which records or bytes belong to the 2003 animals.

Before using this pair, check the source item to file mapping, internal tag IDs, elapsed-time origin, units and gaps through quiet periods. The [field recorder check](gulf-track.md) also rules out one apparent alternative for this interval. No new acquisition request made.

## Replay

Use the [GC-01 setup](gulf-photo.md#replay-and-provenance) and swss.pdf. In that directory run `python -IB /path/to/gulf_profile.py --fetch` and omit the option for a saved family.json. OpenAlex initially returned HTTP 429, then supplied the complete result after the indicated wait. The index can change. The program groups all landing locations, cross-checks shared handles using SQL and compares the indexed original sensor rates with the printed tag types.

Sources are Mark P. Johnson's DTAG depth profile catalogue at Woods Hole Oceanographic Institution as indexed by [OpenAlex](https://openalex.org/), the SWSS field teams and MMS 2004-067. No profiles or raw tables redistributed.
