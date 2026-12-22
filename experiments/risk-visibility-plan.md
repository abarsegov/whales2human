# Can the same first pulse be recovered in comparable risk windows?

22 December 2026 UTC · exploratory. The [previous replay](https://github.com/abarsegov/whales2human/blob/17d945c287c2fafe4716bf190def67a4c7fbf18f/experiments/sw061b-visibility-results.md)
found phase-dependent detection near the wearer's onset. Here ask
whether **after its end** the background makes a fixed detector at
least 20% less likely to recover another voice's first pulse, compared
at the same age of that voice's silence and the same onset exposure.
The parent estimate and the paired coverage gap in #1083 are known.
This compares recording conditions, without imputing missing starts.

1. Rebuild #1083's 957-event far design, including 523 events and
   65 post-end starts on March 2. Verify the existing sw061b 218-clip
   S07 mapping and hashes. Background may come **only** from an
   independently selected wearer-labelled excerpt in the same REC
   as the listener. Require real audio for the entire detector window
   (−75 ms minus one sample to +25 ms), round to nearest sample
   relative to the clip's .5 s mark, prefer the lowest row number.
   Do not join clips or use other-role excerpts to fill gaps.
2. Count coverage for observed starts and for alternative moments in
   their risk sets separately. Check whether an eligible end and a
   newly begun wearer coda were present at every moment against the
   original design. Use only alternatives where no event is scored
   at that instant, omitting ties with a start by the same voice.
   Match within each event's risk set and within the one-second
   wearer-onset indicator. A comparison needs at least one covered
   alternative on both sides of the two-second end indicator.
   Report the loss of support from onset matching.
3. Before mixing require ≥20 distinct events with comparisons across
   ≥2 REC groups, and at least ten distinct sites on either side.
   Otherwise stop and report the coverage gap. Include event counts
   by REC and by onset. Do not substitute untreated time from
   unrecorded intervals or relax the gate.
4. If supported, use the #908 pulse detector as in the earlier study.
   Inject each isolated non-wearer first pulse from every other REC
   once at each site, original level on channel 1. Require the donor
   onset to have no other marked click within 25 ms, unflagged
   donor, >1.1 s from both test sites by excluding donors within
   1.1 s of any eligible site in the stratum. A pre-existing
   detection counts as no recovery. Verify a sample of results on
   directly mixed windows. Report clipping and veto rates. Average
   over donors then sites per side, then matched onset levels per
   event and then events. Challenge with channel 2, half level,
   dropping sites within 25 ms of any existing click and deleting
   each target REC with the same donor sets. Report support losses.
   Require a recovery ratio ≤.80 in the primary and both channel
   and level checks and the same direction on every REC omission
   for a robust deficit.
5. Only one tag, clipped around labelled calls. The primary measure
   is conditional on wearer-selected audio and one artificial pulse.
   Alternatives are reused within the same recording. No conversion
   of detector efficiency to human annotation probability or a
   hazard correction, no causal or identity claims.
