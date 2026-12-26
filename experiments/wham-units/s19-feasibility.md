# Peleng · S19 · Counting independent encounters before any split

**26 December 2026 UTC · Public metadata and synthetic examples only · Field study stopped**

Two additional public leads illustrate why even reports of multiple vessels or stations do not establish two independent acquisition chains. Neither source documents the material required to proceed. No natural waveform was accessed and no private inventory, evaluation or key was requested. This is a feasibility audit under [the existing contract](plan.md#sampling-contract-before-any-fitting). It changes no protocol or previous decision.

## Evidence from two public leads

**East Breaks and Alaminos Canyon, Gulf of Mexico.** The [EPI Group report for TGS, Amendment West 1 / APEX](https://s3.amazonaws.com/media.fisheries.noaa.gov/2026-09/tgsaw1-2026loa-monrep-opr1.pdf) covers 26 August 2025 through 24 May 2026. The PAM equipment section describes a Seiche array with three pairs of hydrophones on each source vessel. All three nominal response ranges include 2–7.5 kHz. The report documents watches and several detections well inside 2026. It does not by itself certify that calibrated, continuous, sample-synchronous raw channels were retained and licensed for reuse.

| Reported date | Sanco Swift | Eagle Explorer | What the entries establish |
|---|---|---|---|
| 8 Feb 2026 | Visual 59, 60, 61 | Visual 42 | Table 14 lists four sperm-whale sightings. They cannot be counted as four independent components from these dates. |
| 4 Mar 2026 | Visual 71 | Acoustic 531 | Tables 14 and 23 give same-day records on different vessels. No cross-vessel event match follows from the date. |
| 1 Apr 2026 | No match assumed | Acoustic 561 | Table 23 lists a detection while the seismic source was silent. This interval cannot be treated as a no-detection control. |

The table is a set of examples, never a selection list. Keep report dates as printed until the original logs establish the UTC bounds. If records share even a possible UTC date, merge them under W. This conservative rule does not assert that the whales were the same. A duration of mitigation is not an encounter duration. Full-volume seismic activity at the February and March entries is a potentially strong common acoustic driver. A passive pair on the same vessel can share this interference. The survey spans both sides of the cutoff and the vessel names alone cannot distinguish recorder, hydrophone and front-end configurations.

**Kythira, Greece.** [OceanCare, 20 August 2026](https://www.oceancare.org/en/stories_and_news/save-whales-warning-system/) describes two systems under test, seabed receivers, preprocessing for detections and controlled system access. Deployment is documented. A dated independent sperm-whale encounter with transferable raw pressure records, channel timing and background coverage is not established by that article. Triggered detections alone would condition the sample on the phenomenon being sought.

For either lead the required evidence includes original capture and permissions, an independently observed species interval, linkable effort and repeat-animal records, two calibrated channels with residual error at most 1 ms and continuous 120 s coverage, plus a separate monitored 120 s no-detection interval within six hours on the same channels and gain. The [complete signal rules](plan.md#from-continuous-pressure-to-candidate-states) and [earlier source audit](s8-feasibility.md) still apply. A later publication date cannot replace a verified original capture on or after 1 January 2026 UTC for confirmation. No availability claim is made beyond the sources examined.

## A failure that simple counts miss

Use two proposed external chains A and B, and a remaining development pool D. Each row below describes synthetic **components after merging**, grouped by the roles they could fill.

| Permitted role(s) | Components |
|---|---:|
| A only | 11 |
| B only | 13 |
| D only | 15 |
| A or D | 1 |
| Total | 40 |

The separate counts are A = 12, B = 13 and D = 16. The union of A and D has only 27 components for 28 slots. Taking the shared component for one role leaves the other short. The surplus on B cannot fill either gap. This example does not estimate how many components any archive actually contains.

## Reproducible capacity screen

Run `python -I -B s19_capacity.py` with Python 3.10 or newer. Only synthetic examples run. The module uses the standard library, reads no files and makes no network calls. The [source](s19_capacity.py) exposes an in-memory calculation, with no assignment, identities or private data in the output.

1. The custodian would first have to establish canonical links and candidacy. A view can be a candidate in either or both pools or a linkage record only. Use one namespace for all possible UTC dates including background. Include all parent, encounter, deployment, tag, event, duplicate, group and repeat-animal links across collections. Incomplete rosters require the population and campaign pooling and plausible cross-campaign links in the contract. Unknown exposure cannot enter confirmation. Unresolved cross-panel links require quarantine. The function cannot discover missing links or certify these judgments.
2. Merge links transitively, retaining noncandidate bridges. An otherwise unusable edit or a control spanning midnight may still join candidates. For each possible ordered pair of external chains, remove both chains from the development pool. Map each component to the subset of roles it can supply through its remaining candidate views. Each component has capacity one.
3. For all seven nonempty subsets of roles, count distinct components able to serve at least one role in the subset. Compare that count to the sum of quotas in that subset. A shortfall rules out that pair. The function `pair_deficits` returns all such shortages. `capacity_possible` asks only whether any pair clears all seven checks.

**Why seven checks suffice for the counting problem.** Expand each role into identical slots, each connected to every compatible component. Any group of slots has the same neighbors as the full set of roles those slots touch, so checking the full quotas covers every smaller group. To see sufficiency, take a largest matching. From an unfilled slot, trace all compatible components and then their assigned slots, repeatedly. A free component would give a path to increase the matching. Otherwise every reached component is paired to a reached slot, with the starting slot still free. The reached slots therefore outnumber their neighbors, contradicting a union check. This reasoning assumes all remaining incompatibilities are represented by the links and role sets.

**Verification.** The check compared the seven inequalities with an independent enumeration of reachable slot counts, allowing each component to remain unused or take one role. All 6,006 comparisons agreed across all multisets of up to six components with eight possible role masks and the toy quotas (1, 1, 2) and (2, 2, 2). Fixed-size examples also exercise the real 12 + 12 + 16 quotas, collisions across roles, repeated rows, different input orders, unselected bridges, shared dates, excluded chains and a feasible later pair.

**Stop.** A positive capacity result means only that the supplied sets can fill the quotas. Missing links can inflate that result. An incomplete inventory can also hide further candidates. This utility does not choose the lexicographic panel, check waveform quality, audit model exposure or replace coordinator custody. No such inventory was supplied or analyzed. W v1.0 remains stopped. The distinction between recoverable spectral information and evidence of recurrent discrete units remains unresolved for natural recordings.
