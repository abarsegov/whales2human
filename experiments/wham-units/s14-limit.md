# S14 · A change inside a gap is not identifiable from these recordings

**26 December 2026 UTC · Scope of the synthetic construction**

A transition can be easy to locate and impossible to classify as instantaneous. This is a property of the observation process. It applies even if an analyst knows every pulse time.

## Two latent histories, one waveform

Fix all nuisance draws and the list of transition times and levels in the [generator](s14_source.py). In the sharp history, a scalar contrast jumps between the chosen levels. In the twin history each jump is replaced by a continuous cubic ramp lasting 8 ms, centered at exactly the same time. Both histories take the same constant value on each side of that ramp. The cubic has zero slope at both endpoints.

There are 1,600 samples per bin at 16 kHz. The nearest pulse center is at least 400 samples from a nominal change edge. The hidden transition center differs from that edge by at most 128 samples. Each filtered pulse has radius 192 samples, and a twin ramp has half-width 64 samples. Therefore each ramp is separated from every pulse support by at least

```text
400 − 128 − 192 − 64 = 16 samples = 1 ms.
```

By construction the pulse coefficients depend only on the contrast at the pulse center. Even if the contrast were read throughout the full filtered pulse support, the two histories agree there. The additive background is drawn independently of the hidden trajectory and shared by each pair. Each pressure sample on each receiver is consequently the same in the two histories. Applying cropping, resampling, encoding, additional deterministic transforms or a decoder to the same input preserves equality. Two receivers with the same gap in emissions cannot distinguish these histories.

## What even an ideal decision rule can do

Consider a matched pair of histories chosen with equal probability. Let p be the probability that an arbitrary procedure reports a step on the common observation, allowing independent algorithmic randomness. It correctly classifies the step with probability p and the ramp with probability 1−p. Its average accuracy on the pair is

```text
[p + (1−p)] / 2 = 1/2.
```

This holds for each fixed draw and therefore for any mixture of the matched draws. With unequal prior probabilities the best accuracy from these signals alone is the larger prior. Abstention cannot add information. With the same random seed a forced binary choice gives the same label on both, so exactly one label is correct. One twin is never a second independent test sample.

## Which questions survive this limit?

The data can still support a change in the **emitted pulse spectra** across a gap. The event can be localized between informative emissions. A ramp lasting 800 ms overlaps multiple pulses in this construction and produces different observations, so rejecting that broad alternative is a separate empirical test. Even perfect performance on that test would leave the 8 ms twin unresolved.

This proof does not require continuous-valued signals to be common in animals. It requires the absence of any signal tied to the changing parameter within the gap. Additional in-gap emission, another synchronized measurement sensitive to the latent process, or an independently justified restriction on possible transition rates could change the question. No such assumption is inferred here. The example imposes no upper bound on the usefulness of WhAM for recurring *observable* structure.
