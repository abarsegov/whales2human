# The May 2016 attachment time is missing from the checked releases

21 December 2026 UTC · @abarsegov with OpenAI Codex · metadata audit for
[#979](https://github.com/DenisSergeevitch/whales2human/pull/979) and
[#208](https://github.com/DenisSergeevitch/whales2human/pull/208).

**No nominal tag-on clock recovered for sw133a.** The exclusion in
[the implementation notes](https://github.com/lemonleks/whales2human/blob/b3ecb1d28ecb6e495fba534771cd47a843a365cc/experiments/own-tag-reply-run.md)
is supported by the sources below. No calls were paired and no F04 outcomes
were examined. The [plan](attachment-origin-plan.md) called the original
workbook S14. Its ledger ID is S81A. The pinned file is unchanged.

| Release | May 12, 2016, sw133a | Same date, sw133b |
| --- | --- | --- |
| S19A, TagOnTime | Blank on 52/52 | 09:48:56 on 157/157 |
| S81A, TagOnTime | Blank on 52/52 | 09:48:56 on 158/158 |
| S06 v2, MATLAB variable inventory | No absolute clock | No absolute clock |

S81A contains one visible sheet, AllCodas. Column AY has no formulas.
The same 23 tag strings occur in both tables, which may share provenance.
The two MAT inventories each consist of p, M, A, fs, Aw, Mw, pitch,
roll and head. Sensor samples were not loaded. Table 1 in
[Tønnesen et al. 2018](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/09/tonnesen-et-al-2018.pdf#page=5)
reports recording **durations**. Its entry for Jocasta cannot be read as
a time of day. The 7,446.3355 s discrepancy described in
[#295](https://github.com/DenisSergeevitch/whales2human/pull/295) compares
time coordinates in two annotation sources. It does not identify a nominal
clock for this deployment. A deployment log or equivalent metadata tying
sw16_133a to a documented time origin and reference zone would be useful.
A different matching method would require separate assessment.

## Replay

Use Python 3.12, openpyxl and SciPy 1.16.3. Substitute these local inputs.

- CSV is [Assayag, Gero, Paradise and Diamant's S19A](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
- XLSX is [Shane_Annotations.xlsx](https://drive.google.com/file/d/1inSyh4nKBb7OMDxmoIfLDGprkYoWH37f/view)
  by Shane Gero and the Dominica Sperm Whale Project, distributed in
  [the 2014–2016 tag folder](https://drive.google.com/drive/folders/1eEm_6zgBSoBSdwH_q1H4RH_prN5t6eAp).
- D contains sw16_133aprh10.mat and sw16_133bprh13.mat from
  [Jacobs et al., Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2),
  CC BY 4.0. The two file hashes and the table hashes are in
  [the script](attachment_origin.py). Respect the original terms.
  No source files redistributed.

```sh
python -I experiments/attachment_origin.py CSV XLSX D
```

When individual files returned HTTP 403, the public
[v2 ZIP](https://data.mendeley.com/public-api/zip/msvscjgtfp/download/2)
supported byte ranges. Optional small-download replay for this archive
layout, in an empty working folder with the two scripts available.
Use curl with redirects and require HTTP 206 on each range. Retrieve the
last 131072 bytes as s06-index.bin. Run read_members.py to print the
two inclusive byte ranges and local names, then retrieve exactly those
ranges as s06-a.bin and s06-b.bin. Run read_members.py again. It checks
ZIP CRC, sizes and SHA-256 before writing the two expected MAT files.
Use the resulting folder as D. If the layout or source hashes differ,
use the original v2 files and check provenance before comparing results.
