# Could credit corrections alone supply two development dates?

21 December 2026 UTC. Exploratory follow-up to 5f709d31. The April 2015
result is a single F04 date. #979 failed on development before any
response test. Resolving double credits could produce more anchors,
since one match can serve several opposite-direction neighbours.
How far is the development sample from being able to test the question?

Use only step 1 of #979 (aba961f2) for @ifgolubev's #208. Verify the
same published S19A hash, the relevant S06 hashes and the #979 code.
No response times scored. Reproduce match, conflict and anchor counts
with and without Amendment A. A conflict is a matched coda credited
to both tags. Allow it to become A only, B only or stay unresolved.
Under this step, assigning neither is equivalent to unresolved.
Everything else remains fixed. In particular do not create matches,
extend the nearest opposite call tolerance, change the depth or order
gates or fit a clock outside #979's rules.

- For 31 March 2015 (090a/b), enumerate all 3^8 status combinations
  with the amended nominal time. Record maximum anchors, count passing
  the threshold of ten, counts passing order and depth and examples of
  any maxima. Check numbers of *distinct* calls behind the anchor count.
- For 29 April 2014 (119a/b), with 37 conflicts, exhaust all corrections
  of one call, then two, then three, stopping after the first number
  with a valid instrument. Finish the entire layer. Give maxima, counts
  passing each gate, earliest successful assignment and what happens
  when one reverts each change. If three fail, report only that lower
  bound. Do not infer impossibility on this pair from a truncated search.
- Verify every other development pair has no double credit available
  to rescue it. Independently count nearest neighbours on A times with
  earlier time breaking ties and unique directed A-to-B anchor pairs.
  Verify unchanged match IDs, the upstream count, direction and depth
  for threshold candidates. For every maximal or successful example
  report whether some anchor uses a call more than once. These examples
  are probes of the procedure. They do not provide real caller labels.
- A date requires at least one passing pair. If even a generous upper
  bound permits fewer than two development dates, the expected-count
  gate on two distinct dates is out of reach regardless of reply timing.
  If two or more are possible, state only that this blocker is not
  decisive. Preserve #979's original verdict either way.
