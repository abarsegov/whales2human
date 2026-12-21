# Could the closest Norwegian pair support a shorter-lag test than #1006?

21 December 2026 UTC. Exploratory measurement gate before cross-whale
timing. #1006 used a completed caller minute ending at least 30 s before
forecasting recipient order. #884's exact timing reconstruction needs
fields missing from S160W. #401 identified sustained proximity on 241.
#300 excluded the 241b alternative clock by an early depth support rule.
#505 supplies a different alignment of these two specific exports.
Our earlier double-attachment check (248) found highly unequal recovery.
Do not relax #300's inclusion rule. Test a distinct proxy question only.

**Question.** Do separated bouts of rapid listed clicks locate marked
positive minutes reliably on both tags? Without that agreement even
coarse membership of these candidate onsets is suspect.

Use sw19_241a and b only from S429C clall.txt and Wensveen S160W.
Use #505's pressure clock (08:32:44 and 09:43:14 UTC on 29 August 2019
plus 1.40 s). Require original row counts 1406/1254, detections
168025/91942 and reproduce late pressure agreement from 19:30 UTC
within .02 m median on each, interpolating only over ≤3 s gaps with
at least 200 measurements per tag. Check tag identities by comparing
each depth to the opposite click-depth record. Require median >5 m
for the swapped alignment on ≥30 supported minutes on each tag.
If clocks fail, stop and resolve clock provenance before scoring marks.
No physical time or source inference.

- Mark the first 20-click sequence whose 19 gaps are all ≤100 ms
  following at least five seconds without a similar sequence. Use
  first-click time for localization. Specifically, join overlapping
  qualifying windows and windows beginning <5 s after the preceding
  qualifying window's end. First detection could be known only at the
  twentieth click. Include every listed timestamp. Do not require later
  silence or depth. A gap may be a detector failure.
- Use each tag's entire available minute table, no cross-tag conditioning.
  A minute is [t,t+60) on its own record. Exclude unknown buzz flags.
  Include minutes without clicks. Against recorded BUZZ_pres show
  counts, recall, precision, F1, and rate among negative minutes.
  Show before 15:00, 15:00 to <19:30, later, and the full sample.
  Assign periods by minute start. These reused aggregates do not give
  onset errors, independent truth, or received sounds.
- For each tag require at least 50 marked and 50 unmarked minutes,
  precision and recall both ≥.80, and F1 at least .10 above the best
  shift by ±60 and ±120 s on the same rows. Report clock sensitivity
  moving a whole list by ±2 s, removing the 1.4 s correction, or
  adding .11 s on b. Show worst precision and recall leaving out
  any one UTC hour. Separately show the availability of any qualifying
  sliding window before merging. No choice of merge interval after
  seeing results. Independently reproduce onset times by scanning
  adjacent gaps and recount minute assignments.
- Only if both pass, plan a cross-tag forecast around detected starts
  on this pair. Otherwise report the failed assumption and investigate
  what the failure permits using the reliable side only, or change the
  question. Never interpret this gate as validation within a minute.
