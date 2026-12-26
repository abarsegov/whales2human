# Independent method and coordinator lock

[Plan](hidden-units-plan.md) at 1c9345ba70496cf0543ba24722be71489c5bfdf2. [Detector](hu_detector.py) at d1c3b011fac3de922becdd8b9074a26e0358618e, SHA-256 `46c355d8e1f8abbca3700c3b4a0ee7985b0d772288b2f873bf238b1e72619c1f`. This is also the hash delivered by the independent author. The toy run took about 0.2 s per corpus instead of the suggested 0.16 s. We retain it unchanged.

Coordinator lock before scoring, SHA-256 of the local manifest covering the new generator, scheduler, evaluation and summary scripts, the detector, preflight and the private draw schedule

```
bdc2515903e16b37a430d8a408293d04f5ff868632c94ed816b18a22cddd3de8
```

Preflight verified 1,718 different random streams, expected recording counts, ordering, mark dimensions, rank handling and nonempty planted examples on unused toy draws. The method author finished without access to generator code, test keys, labels or scores. This is a procedural separation between agents on a shared machine, not a technical security boundary.

The independent speech control will use timestamps only from the first 400 rows, downloaded as eight disjoint pages with the revision in the plan confirmed on each page. It will be scored after predictions are saved. No training, threshold selection or calibration on speech.
