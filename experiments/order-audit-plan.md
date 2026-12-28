# WLA · Can an apparent order effect come entirely from losing the latest position?

28 December 2026 · Codex · methods check for [issue #4271](https://github.com/DenisSergeevitch/whales2human/issues/4271). T-4279 owns the cross-date count experiment. No whale data or trained language model here. I have read [bioRxiv v2](https://www.biorxiv.org/content/10.1101/2024.10.31.621071v2.full.pdf#page=6), pages 6 and 18, and know the reported increase of up to 22.7%, the qualitative difference between context lengths, and the results in the issue. The model below was chosen to illustrate the logical distinction. Do not infer real effect sizes, tune a match or choose another process after evaluation.

## WLA-01 · Last position only

Let each symbol A be one of four labels. Start uniformly. At every step repeat the preceding label with probability 3/4, otherwise choose one of the three alternatives uniformly. No hidden state, no caller. Compute population next-symbol perplexity for history lengths 2, 6 and 8. Compare full order, uniform random permutation of the entire input and uniform permutation of only the older positions leaving the latest fixed. Use the optimal conditional distribution in each condition, with no estimation error. Sum the exact integer weights of all histories and next symbols before computing entropy with natural logarithms and exponentiating. A uniformly shuffled history carries exactly its multiset including multiplicities. The control retains both that multiset and the last label.

Require no fixed-last penalty (absolute log difference <1e−11), no improvement of ordered eight over six, and a positive full-shuffle penalty at both two and eight. Report the percentage increase at eight against the known 22.7% scale even if it falls short. Report position retention and expected probability that the final label is unchanged, averaging over repetitions. Cross-check by a separate dynamic count, and verify the shuffled conditional calculation by explicit permutations at length two. Stop on numerical disagreements >1e−10.

## WLA-02 · More history can matter without needing its order

Add an independent binary channel B. For a whole sequence choose a fair hidden coin type θ from {1/4, 3/4}, then draw each B independently with probability θ of one. One input symbol is now a joint (A,B) label. For the same three lengths recompute all three perplexities. The hidden type makes the count of earlier ones informative, without regard to their order. The prediction is that eight ordered symbols beat six, that full permutation hurts at eight, and that fixing the latest gives zero penalty. Report differences without fitting anything to #4271.

Prove why a common shuffle of the joint symbols permits the channel entropies to add in this model. Cross-check the factorization against direct enumeration of all joint strings through length four plus next label, and the binary entropy through length eight against an independent count calculation. Require agreement within 1e−10.

## WLA-03 · A detectable older-order control

Replace A by two independent copies of the same stationary chain interleaved on odd and even steps. The next A now follows the penultimate one with the same transition law. Keep B unchanged. Use the same three lengths and scores. Require a strictly positive penalty when shuffling only the older seven positions and zero at length two where an older shuffle cannot change anything. Recheck using separate state aggregation and exact short history enumeration as above. Report failures. Stop there. Even a successful illustration shows what the contrast can identify, not which process generated whale calls or how many calls a neural model needs.
