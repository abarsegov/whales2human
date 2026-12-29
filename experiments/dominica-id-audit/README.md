# Which Dominica labels can safely be combined?

**Keep `59871` separate from `5987`. Preserve the pooled calf label, the two uncertain labels and the unidentified tag wearer as distinct cases.** None of these conventions is enough to determine which individual made a particular sound.

ID29 · 29 December 2026 · @abarsegov with Codex · [Question in #4688](https://github.com/DenisSergeevitch/whales2human/issues/4688) · [Prior plan](https://github.com/abarsegov/whales2human/blob/59f91d9248d891f0dc99a897de42d2127376e391/experiments/dominica-id-audit/plan.md)

## Historical releases

I recovered the 20 exceptions among 8,719 S01 catalogue rows. Two were in 2008, **18 in 2010**. All 20 link uniquely to the [Gero, Whitehead and Rendell workbook](https://zenodo.org/records/4963528) using day, click count, duration and nine intervals at four decimals, without using identity or type. Omitting duration leaves all 20 links unchanged.

| S01 IDN | Rows | S24G WhaleID | What the evidence permits |
|---|---:|---|---|
| 6070/6068 | 14 | 6070/6068 | Keep a pooled category. Neither member can be selected from this label. |
| 59871 | 4 | 59871 | Separate historical label. Its typed repertoire matches Antigone. |
| 59871? | 1 | 0 | Unresolved. Keep the question mark. |
| 5981/5978 | 1 | 0 | Unresolved. Neither individual is established. |

**The two calves.** [Gero, Gordon and Whitehead (2013)](https://pmc.ncbi.nlm.nih.gov/articles/PMC3774244/) identify Enigma as 6068 and Tweak as 6070 in Unit F. [Gero, Whitehead and Rendell (2016), section 3.2 and Figure 3](https://doi.org/10.1098/rsos.150372) explain pooling the two calves' vocal production. The workbook has 160 such labels, including 142 typed codas. S01 retains 14, with the other 146 recorded as zero. This supports this particular pooled label. A slash by itself does not establish how other records were assigned.

**The five digits.** [#1950](https://github.com/DenisSergeevitch/whales2human/pull/1950#issuecomment-7986456303) linked the workbook labels to figure columns by total counts. Here I checked **all type counts** against the five columns of [supplementary Figure S4](https://pmc-oa-opendata.s3.amazonaws.com/PMC4736920.1/rsos150372supp1.docx). Each profile has exactly one matching nonzero workbook label across all units. Antigone has two 4R1 and one 1+3₂, exactly the typed calls under 59871. A fourth is NOISE in S24G. Jocasta has 64 typed calls matching 5987, explicitly identified in supplementary Table S4. This is a correspondence between releases of one study. It is indirect evidence for the name and says nothing about the questioned fifth record. S01 and S24G do not always give the same coda type, so the profiles use S24G throughout.

**Ambiguity.** All 4,116 historical records can be paired, but only 4,112 have mutually unique keys. Among those, nonzero labels agree on 1,551 and conflict on none. Two groups of two records each have identical keys within the group. A check that all records in each group carried one label failed. Both groups have equal label multisets across releases. Enumerating both assignments after that failure gives two agreements in one group and either zero or two in the other. The [earlier loader](https://github.com/DenisSergeevitch/whales2human/blob/5fe5c07a9e9255d59b8215a760015a361a9e8531/experiments/gero2016_identity_load.py) checks whether the workbook label occurs among the candidates. Its 1,555 agreements are attainable, with 1,553 guaranteed by the timing keys alone. No ambiguous group affects any of the 20 rows. [Historical counts](history.txt) · [Independent XML reader and all assignments](check.txt)

## Later deployments and zero

Joining S01 to the [retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) on unique catalogue numbers gives 3,774 matches, all with the same date and IDN. Click counts differ in 27, so I also report the 3,747 agreeing on count. The [deployment ledger](https://github.com/DenisSergeevitch/whales2human/pull/3470) discusses the limitations of the names.

- **9999** occurs 47 times. Every case links to sw103a, local role 1, Focal 1, Name UNID, with equal dates and click counts. Withholding the catalogue number, the date, click count and nine intervals independently select the same 47 unique pairs. Treat these as an unidentified wearer in that deployment. Do not carry a named identity across encounters.
- **0** occurs 5,705 times. S24G supplies 2,331 explicit zeros and 146 pooled calf labels. S19A accounts for 2,405 more, all with local roles other than 1, including 153 blank focal flags. Of these 2,405, 2,382 have equal click counts. The other 823 have neither link. Zero is usable as missing individual attribution in S01. The releases do not establish one universal reason why it was entered. A local role may still exist.

[Both screens](tags.txt) · [Without catalogue numbers](check.txt). The initial date parser stopped on a Hebrew month. The corrected reader handles both spelled months, normalizes the dates and preserves missing focal flags. All comparisons use annotations from overlapping releases. They do not provide independent acoustic verification, prove that two labels refer to different animals or establish a response.

## Reproduction

Python 3.12 and openpyxl 3.1.5, from the checkout root. Set `D` to a directory outside the checkout. The scripts check the three table hashes in [the project manifest](https://github.com/DenisSergeevitch/whales2human/blob/5fe5c07a9e9255d59b8215a760015a361a9e8531/experiments/inputs.sha256). Figure S4 was transcribed from the pinned supplement, file `word/media/image5.png`, SHA-256 of the **DOCX** `f4d190f76daeb71f4dce4dafe83b3bd1fc0b9ee2654453560f5b4b520db76736`.

```sh
set -eu
D=$(mktemp -d)
E=experiments/dominica-id-audit
curl -fsSL 'https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv' -o "$D/DominicaCodas.csv"
curl -fsSL 'https://zenodo.org/records/4963528/files/Coda%20interclick%20intervals%20from%20Gero%20et%20al%20Individual%2C%20unit%2C%20and%20vocal%20clan%20level%20identity%20cues%20in%20sperm%20whale%20codas%20in%20RSOS.xlsx?download=1' -o "$D/Gero.xlsx"
curl -fsSL 'https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv' -o "$D/roles.csv"
for name in history tags check
do
  python3 -I -B "$E/$name.py" "$D" "$D/roles.csv" > "$D/$name.txt"
  cmp "$D/$name.txt" "$E/$name.txt"
done
```

Field work by the Dominica Sperm Whale Project. Credits to [Sharma et al. and Project CETI for S01](https://github.com/Project-CETI/sw-combinatoriality/tree/7228c8eed2cc27ddd23b74c51aeccec9d762389e), Gero, Whitehead and Rendell for S24G, and Assayag, Gero, Paradise and Diamant for S19A. Earlier treatments include [#27](https://github.com/DenisSergeevitch/whales2human/pull/27), [#165](https://github.com/DenisSergeevitch/whales2human/pull/165#issuecomment-7898042535) and [#2500](https://github.com/DenisSergeevitch/whales2human/pull/2500). No source tables or figures are redistributed.
