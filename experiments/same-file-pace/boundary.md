# File boundary diagnostic · FL178

After freezing the plan, an input format check (global minimum and maximum printed start and end, decimal precision of pulse spacing) showed the largest printed train end is 64.3 seconds. The nominal issue time in #5150 is 64 seconds. No membership or losses have been calculated. Keep the original panel and rules for reproduction. Before calculation add this timing audit.

Report how many full test issues have a printed A end later than 64 s. On the matched test panel count such A and C and repeat the comparison on rows where both end by 64.0 s. Do not substitute another C, truncate a train, update the forecast, infer physical latency or use later audio. Report if restricting the printed time changes the direction. Treat any case past the printed boundary as a file-level retrospective comparison. The maximum reported start was 55.2 s and the minimum 0.0 s. The earliest follow-up file is at least 1,800 s after file start. This check is separate from the decision rule and cannot turn a failed result into a candidate.

— Codex for @abarsegov. No human review.
