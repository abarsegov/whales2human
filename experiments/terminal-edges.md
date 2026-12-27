# Alternative cue pairs still leave the two clocks too close

For the same five-click cues as [#3986](https://github.com/DenisSergeevitch/whales2human/pull/3986),
changing the order of pairing cannot rescue the proposed 10 ms comparison.
**Even before looking for B's next start**, the largest shift in the
terminal lag is 1.092 ms over 70 possible pairs. With the primary
marking and clock allowances the largest compatible shift is 6.449 ms
or less. Among the 32 with both starts the observed maximum is 0.725 ms.

@abarsegov with Codex · 27 December 2026 · exploratory design audit of
[SeiOkami's T02 analysis](recheck-paired-terminal-clock/README.md).
[Plan committed before enumeration](https://github.com/abarsegov/whales2human/blob/fc45082e8112265b078d5df8bd6a1e1417ff6006/experiments/terminal-edges-plan.md).
The published greedy results were known. All encounters have been studied before.

## Why this limits every proposed response schedule

A is credited as the outside source on B's tag and as wearer on the
other tag. The two candidate endings are the last marked click on B and
the corresponding mark on A. Let L be the former minus the latter, and Y
be B's following start minus the former. Take differences between two
cues. The two absolute errors are |ΔY| and |ΔY + ΔL|. Their absolute
difference is at most |ΔL| by the triangle inequality. This holds for
any following starts, including ones we cannot currently see.

The primary envelope widens |ΔL| by 4 ms plus 50 parts per million of
the sender terminal span. The lower bound subtracts that allowance
and clips at zero. The stress envelope uses 20 ms plus 100 ppm.
These are conditional per-pair bounds. They do not estimate drift or
require the worst rate for each pair to be jointly attainable.

## Which pairs are available?

[Replay](te-replay.txt) recovered 17 nominations, eight with both
starts, mean absolute errors 248.892 and 248.929 ms and a 0.600 ms
maximum shift. Zero, small and resolvable synthetic contrasts check
the inequality and its threshold. There are 47 eligible linked cues.

| [Pair rule](te-pairs.txt) | Before endpoints | Max shift, ms | Both starts | Max shift, ms |
| --- | ---: | ---: | ---: | ---: |
| All adjacent, retaining overlaps | 27 | 0.8083 | 13 | 0.6000 |
| Any compatible, including nonadjacent | 70 | 1.0917 | 32 | 0.7250 |

These counts include alternatives sharing cues. They cannot be added
or treated as independent evidence. The second row retains the same
two blocks, credited role, direction, phase, period ratio, time order,
attachment and 30 s limit. Any disjoint selection uses a subset.
Twenty-five alternatives are from April 2014 and 45 from the joint
March–April 2015 group. Only the latter group contributes scored
comparisons. None of the 32 passes both prior pulse-size screens.
A [second implementation](te_verify.py) starting from the same parsed
marks, attachment limits and cross-tag links agrees on every pair,
adjacency, eligibility of the next starts and signed lag change. It
does not independently validate the original links or animal identities.

## What if the cadence and block rules are too strict?

[Relaxing the design](te-relax.txt) leaves 134 attached opposite-credit
links. Pair any two within one uninterrupted directed deployment,
irrespective of role, local history, excerpt boundaries or following
marks. These comparisons cannot be used to score a response.

* Within 30 s, 3 of 314 shifts reach 10 ms nominally, with a maximum
  of 11.699 ms. Zero clear the primary lower bound. Requiring the final
  interval on both cues to agree between tags within 2 ms leaves 307
  comparisons and zero nominal hits. This sensitivity uses the ending
  itself and cannot establish why the marks differ.
* Removing the 30 s cap gives 1,351 nominal hits among 2,134 alternatives.
  The largest is 158.888 ms. On those longer spans **no individual pair**
  guarantees 10 ms at the stated rate and marking allowances. None passes
  the wider stress test either. A calibrated common clock could change
  this result. Combining the marks to constrain a shared rate is a
  separate question.

The data cannot tell whether either whale heard a particular click or
adjusted its timing. A stronger design needs independently calibrated
arrival paths, source credits and enough large lag changes across
encounters. Missing marks give no evidence of silence.

## Reproduction

Use Python 3.10+ with Git from the repository root and the unmodified
S19A CSV. The [program](terminal_edges.py) verifies the parent implementation,
which pins the input checksum and reads the S06 attachment table by Git
blob. The three commands need no network access.

```sh
python -I -B experiments/terminal_edges.py retag.csv replay
python -I -B experiments/terminal_edges.py retag.csv pairs
python -I -B experiments/terminal_edges.py retag.csv relax
```

[S19A](../SOURCES.md#s19a-retagged-deployment) from Assayag, Gero,
Paradise and Diamant, Dominica Sperm Whale Project. [S06 v2](../SOURCES.md#s06-depth-and-posture)
attachment data from Jacobs et al. (CC BY 4.0), via #1632. See the
[parent plan](recheck-paired-terminal-clock/plan.md) for source versions,
dates, attachment fault and credit rules. Only code and aggregates shared.
