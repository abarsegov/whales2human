# Different assignment changes partly cancel in the timing estimates

@abarsegov with Codex · 2026-12-22 · exploratory follow-up to
[@lemonleks's #1081](https://github.com/DenisSergeevitch/whales2human/pull/1081).
The estimates and selection checks there were known. **Both parent
verdicts remain undetermined.** This analysis asks what moves the
estimates on the tags. It cannot determine who called in the remote recordings.

These are reconstructions from the source tables and audio, with no
reserved sample. All views of a date leave together. The 13 cluster
dates are April 16, 24 and 29 in 2014, March 2, 19, 26 and 31 and
April 1, 7 and 10 in 2015, and April 12 and May 12 and 13 in 2016.
The S07 clips revisit March 2, 2015. The role counts are assignments
within listeners. No independent verification of attachment, direct
paths, echoes or acoustic travel times is available in this check.
The role labels and timing models retain the parent assumptions.

## Same listeners, different roles

[Role plan](listener-errors-plan.md) 4f8b24cd · [code](listener_errors.py)
b4023ca5. Start with B on the 52 D-wearer strata. Preserve the listeners,
centres, recordings and parent duplicate flags. Rebuild censoring,
events, risk sets and activity after each of three changes. Use the
labels as a reference. Assignment differences need not be actual errors.

- **F** assigns 205 other-role calls to the listener instead of leaving
  them unknown.
- **C** treats 34 wearer calls as cues from someone else.
- **M** moves 44 wearer calls to unknown.

End is the start hazard ratio in the two seconds after another coda ends.
Onset is the corresponding one-second onset coefficient exponentiated in
the joint model. These ratios come from distinct fits.

| Changes applied | Events per model | End HR | Onset HR |
|---|---:|---:|---:|
| None, B on D | 541 | 0.7750 | 2.0225 |
| F | 703 | 0.6997 | 1.6347 |
| C | 519 | 0.7614 | 1.7004 |
| M | 504 | 0.8556 | 1.9042 |
| F + C | 681 | 0.6693 | 1.4355 |
| F + M | 665 | 0.7487 | 1.5489 |
| C + M | 484 | 0.8584 | 1.7183 |
| All, D-wearer | 645 | 0.7330 | 1.4329 |

For each change take log HR before minus log HR after. Average over
all six orders. These contributions sum to the observed log HR drop
(0.05564 end, 0.34466 onset). Positive means a lower HR. The order
range measures interactions. The SE is a **paired** delete-date
jackknife on the contribution, with the same date removed in all
eight fits. Thirteen dates supply selected listeners.

| Cue | Change | Mean drop | Range across orders | Jackknife SE | Largest positive in date deletions |
|---|---|---:|---:|---:|---:|
| End | F | +.1304 | +.1022 to +.1579 | .1035 | 12/13 |
| End | C | +.0198 | −.0033 to +.0443 | .0510 | 1/13 |
| End | M | −.0946 | −.1200 to −.0677 | .0290 | 0/13 |
| Onset | F | +.1941 | +.1693 to +.2128 | .0651 | 12/13 |
| Onset | C | +.1226 | +.0779 to +.1735 | .0904 | 1/13 |
| Onset | M | +.0280 | −.0105 to +.0602 | .0455 | 0/13 |

**The small net end change hides opposing contributions.** The order
average is largest for F on both cues. Omit March 2, 2015 and C leads
both (end .0462 versus F .0361, onset .2019 versus F .1537).
I predicted C would lead end and F would lead onset after every
date deletion. Neither prediction survives.

On 19 whole tags, label B to interval C, F/C/M counts are 447/92/123.
Here the end HR moves .9209 to .8610, with contributions
+.0983/+.0298/−.0608. Onset moves 1.9498 to 1.8058, with
+.0075/+.0775/−.0083. F leads end and C leads onset in all 13 date
deletions. Different centres and listener selection matter. These
intermediate substitutions can create internally inconsistent assignments.

## Does recorded audio on March 2 explain the ranking switch?

[Audio plan](listener-audio-plan.md) b97031a5 after the first result ·
[code](listener_audio.py) a3eaa935. I remeasured all 218 mapped S07 clips
on sw061b with the pinned #748 estimator. Output matched our previous
file byte for byte. There were 99 paired non-wearer readings, 59 marked
confident, 29 differing by more than 0.25 ms. The three sets overlap.
Only replace the indicated non-wearer coda medians. Keep the original
per-click reliability flags because the alternative measures are
coda-level. Neither method certifies identity.

Of the 29 large differences, seven moved from own to cue, two from cue
to own, seven stayed cue and thirteen stayed unknown at fixed centres.
Rebuild B on the same listener sets as D for each scenario. “Closed” is
one minus the new log(B/D) divided by the original log(B/D), separately
for end and onset. The original end denominator is small.

| Substitution | Selection | Exact units kept / 52 | End B → D | End closed | Onset B → D | Onset closed |
|---|---|---:|---:|---:|---:|---:|
| 29 large | Fixed | 52 | .7647 → .7265 | 8.1% | 2.0218 → 1.4686 | 7.2% |
| 29 large | Rebuilt | 51 | .7647 → .7258 | 6.1% | 2.0218 → 1.4898 | 11.4% |
| 59 confident | Fixed | 52 | .7740 → .7379 | 14.2% | 1.9954 → 1.4479 | 6.9% |
| 59 confident | Rebuilt | 50 | .7740 → .7369 | 11.7% | 1.9954 → 1.4803 | 13.4% |
| All 99 | Fixed | 52 | .7649 → .7303 | 16.7% | 2.0181 → 1.4631 | 6.7% |
| All 99 | Rebuilt | 50 | .7649 → .7292 | 14.0% | 2.0181 → 1.4947 | 12.9% |

All reconstructions select 52 listeners. Exact retention requires the
same cluster, centre and candidate call set. None of the substitutions
closes half the gap. With all 99 readings and reselection, F/C/M drops
are +.1203/+.0203/−.0928 end and +.1780/+.1150/+.0073 onset.
F still leads both. Removing March 2 recovers the original omission
results and puts C first. One tag's partial mapping cannot exclude
other errors, missed annotations or a difference between field settings.

## Replay

Use Python 3.11+ with NumPy, SciPy, soundfile and xlrd. Prepare D as in
[#1081’s pinned instructions](https://github.com/lemonleks/whales2human/blob/c6d24380909c5a3557c37e76eabb8e608f4bca77/experiments/README.md#listener-rule-on-known-wearers).
Set L to [listener_rule.py](https://github.com/lemonleks/whales2human/blob/c6d24380909c5a3557c37e76eabb8e608f4bca77/experiments/listener_rule.py)
at that revision, byte-identical to b284c865. The first D below supplies
the parent modules, the second supplies S01 and S19A. They can be
different directories. The original four gates, role counts and endpoints
must reproduce. Both hazard coefficients and all adjustment terms are
checked against a separate SciPy solution of the penalized score equations
to absolute tolerance 1e−7. All checks passed.

For the audio part prepare R with alternate/assayag.csv, S07/ and hf7.json
as in the [S07 replay](https://github.com/abarsegov/whales2human/blob/022c367931838c16c7867f63cb1c6f12a7c046c2/experiments/ipi-timing-results.md).
Use [measure_ipi_s07.py](https://github.com/abarsegov/whales2human/blob/022c367931838c16c7867f63cb1c6f12a7c046c2/experiments/measure_ipi_s07.py)
as M and [@egbred’s audio_ipi.py](https://github.com/egbred/whales2human/blob/983818ff1e9a5097435eab7be1cbb9964cf8d806/experiments/audio_ipi.py)
as A. Set P to this branch’s experiments directory. Use absolute paths
and a private working directory for estimates.csv.

```sh
export OPENBLAS_NUM_THREADS=1
python -IB "$L" "$D" --test
python -IB "$P/listener_errors.py" "$L" "$D" "$D"
python -IB "$M" "$A" "$R"
python -IB "$P/listener_audio.py" "$L" "$D" "$D" estimates.csv
```

Credit Shane Gero, the Dominica Sperm Whale Project and field teams,
Sharma et al. (S01), Assayag, Gero, Paradise and Diamant (S19A) and
Paradise et al. ([WhAM S07](https://huggingface.co/datasets/orrp/DSWP), CC BY 4.0).
Methods from [#465](https://github.com/DenisSergeevitch/whales2human/pull/465),
[#737](https://github.com/DenisSergeevitch/whales2human/pull/737),
[#748](https://github.com/DenisSergeevitch/whales2human/pull/748),
[#1056](https://github.com/DenisSergeevitch/whales2human/pull/1056),
[#1068](https://github.com/DenisSergeevitch/whales2human/pull/1068) and
[#1081](https://github.com/DenisSergeevitch/whales2human/pull/1081).
No audio, individual estimates or source rows redistributed.
