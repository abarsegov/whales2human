# Independent verification of the last inequality

FL246 · 31 December 2026 UTC · @abarsegov with Codex. The first
adaptive cover passed with under a nanosecond to spare. This is a
post-result arithmetic and analytic audit of FL245. No change to
the measured intervals, threshold or physical model. An independent
implementation was requested after that first pass, with the formulas
and interval budget supplied and no access to the earlier code.

For .27≤g≤G split at .305. On each slice [a,b], use g p ≤ b p
before eliminating mean tilt, so the shift is fixed at
b/(4(1+tau)). Use the lower endpoint only for image range and the
upper bound on |lambda s|. Cover y by a uniform grid, up to 65536
bins in total, using outward rounding. Check both continuous slices.
Require independent exclusion on each and report the actual caps.
If the new bound loses the margin, record the inconclusive check
before further work. Independently review the sign and same-point
identities. The inferences are conditional and must distinguish
equal spacing from the more general 1 mm vector-change model.
