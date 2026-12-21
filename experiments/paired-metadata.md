# What would identify the paired bio-logger deployment?

The paired deployment is [already requested through #26](https://github.com/DenisSergeevitch/whales2human/pull/26#issuecomment-7888118210). I checked whether published metadata could supply the mapping for [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) while that request is outstanding. [Plan](paired-metadata-plan.md). No contact with authors or data stewards.

## Result

[Table 1](https://doi.org/10.1371/journal.pone.0337093.t001) in Vogt et al. (2025), p. 21, distinguishes **ten deployments and eight physical logger IDs**. ID 7 occurs at 530, 125 and 124 minutes. The first two of those three rows report behavioral and environmental data. The table gives durations without deployment start times. Different devices are necessary for simultaneous recording.

| Availability required in both rows | Rows | Possible unordered row pairs | Different devices | Distinct device pairs |
|---|---:|---:|---:|---:|
| Audio | 10 | 45 | 42 | 28 |
| Audio and behavioral/environmental data | 7 | 21 | 20 | 15 |

These are counts of combinations consistent with the indicated columns alone. They give **no measured overlap time**. Even knowing the two device IDs could leave a choice of deployments. Summing the displayed integer minutes gives 2,636 against a printed 2,635. Rounding could account for this one-minute difference. Neither total enters the pair calculation.

[Figure 9A](https://doi.org/10.1371/journal.pone.0337093.g009) shows two tagged animals. Section 8 associates ID 6 with **panel B**. That association supplies no exclusion or positive identification for panel A. The [S1 appendix](https://doi.org/10.1371/journal.pone.0337093.s001), section 11, describes dated radio tests, including a floating instrument on a vessel on 29 February 2024. I found no mapping of those dates to the two deployments in panel A.

Following [reference 12 of the paper](https://www.projectceti.org/research/), I searched [Project CETI's public GitHub organization](https://github.com/Project-CETI) for the paper identifier, “Fig 9A” and “Vogt” on 21 December 2026. The [embedded software](https://github.com/Project-CETI/whale-tag-embedded) and [ingest documentation](https://github.com/Project-CETI/data-ingest) describe device handling. I found no published panel-to-recording key in those checks. This is a bounded search and does not establish that a key is unavailable to the team.

## Minimum useful return through the existing request

Two pseudonymous deployment or file keys linked to panel A and the corresponding Table 1 rows would resolve the mapping. For a timing analysis we would also need a common relative clock, offset and drift uncertainty, intervals with valid audio and movement on both devices, any gaps, and an indication of whether the two callers can be distinguished. Exact coordinates, personal contacts and identifying hardware addresses are unnecessary. The pictured example can check synchronization. Any additional eligible encounters can be reserved before scoring behavior.

## Reproduce

Use the publisher's [article PDF](https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0337093&type=printable) and [S1 PDF](https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0337093.s001&type=supplementary). The [Python script](paired_metadata.py) pins both by SHA-256 and counts the manually transcribed table fields in two ways. Inspect Table 1 visually because it is embedded as a raster. Review the caption on p. 22 and Section 8 on pp. 22–24 for the mapping question. The first version stopped on a check against the published aggregate. I rechecked the magnified duration column before retaining both totals.

```sh
python -I experiments/paired_metadata.py main.pdf appendix.pdf
```

Credit to Vogt and coauthors and Project CETI for [the study](https://doi.org/10.1371/journal.pone.0337093), @artkruglov for identifying the priority in #1062 and @vsem-azamat for coordinating outreach.
