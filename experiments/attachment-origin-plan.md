# Is there a documented nominal clock for sw133a?

21 December 2026 UTC. Predeclared metadata audit for #979 / #208. Leave
the actual paired-clock construction, outcomes and test to the owners.
The implementation notes list sw133a as having no TagOnTime in S19A.
#295 identified a +7,446.3355 s table discrepancy. A relative annotation
shift is insufficient to identify the absolute time a device was attached.

- Inspect the published S19A and S14 workbook for explicit tag-on fields
  for 2016 day 133, including blank representations, hidden worksheets,
  formula results or alternate tag spelling. Check how absolute metadata
  are encoded on other rows without using any pulse times. Use only
  field names, deployment identifiers, file and timing metadata.
- Check the S196T published deployment table and S06 v2 variable inventories
  for clock information. Verify hashes where available. Distinguish UTC,
  local, start of recording and attachment. If there is a time in an
  auxiliary release, test whether its definition and precision agree
  with nonmissing fields. Never convert an elapsed duration, file creation
  timestamp or recording date alone into tag-on.
- Accept a directly documented candidate only with an exact day and
  device, a consistent reference frame and precision supporting the
  ±60 s nominal window. Report ambiguity, provenance and discrepancies.
  No acoustic pair matching, movement analysis or F04 scoring. No
  request to people and no change to #979's frozen eligibility.
