# S129 · Independent integration correction

2026-12-31 18:48:58 UTC · [First implementation](https://github.com/abarsegov/whales2human/commit/8f65f3d5e7d648bbc006438fef61d87c5c58f744)

The main calculation returned a pass. The first independent audit stopped before evaluating the interval nodes or comparing numerical results. Subtracting an eight-element vector from an eight-by-one slice produced an eight-by-eight matrix by broadcasting. Its extra dimension prevented multiplication by the quadrature nodes.

The original verifier has SHA-256 4f06575e13ad48230b4fc6c610ccfeabe3c0e46609c172e097f6f681fecf3495. Replace `intervals[:,1:]` with `intervals[:,1]` in the interval length expression. Assert eight positive lengths explicitly. Keep the aborted log and run the corrected independent audit once against the untouched main output. The only subsequent execution of the main calculation is the planned clean replay in check mode. There is no change to the claim, construction, quadrature, controls, tolerance or stopping criteria. A discrepancy on the completed audit still stops interpretation.
