# S137 · Independent verifier stopped on a shape error

31 December 2026, 20:50 UTC · [Protocol](https://github.com/abarsegov/whales2human/blob/d827876975c1907433093e579aeb5c5b18479b59/experiments/wham-units/s137-plan.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/commit/f540ab0d0e420c7382de72ccc88cdad21e7d35a0)

The primary script produced ledger `73a1cd56a20b2e58e73be4a2b77da0c945f32bfeab976d21fa3e13eca5ec2795` after the all-position comparison lock `306ba146508fbf4378e497171bb39c573d5eb93eb537d53a6e3137fc1467a4bb`. I stopped when the independent verification script raised a ValueError before its first comparison. I have not opened the endpoint tables or panel decisions.

The original [s137_verify.py](s137_verify.py) requests two inferred dimensions on line 81. NumPy accepts one. Keep that file and all measured, fitted and scored artifacts intact. In a separate [s137_recheck.py](s137_recheck.py) change only this line.

```diff
-    full=arr.reshape(-1,2,2,2,30,-1)
+    full=arr.reshape(-1,2,2,2,30,arr.shape[-1])
```

The last axis is the known feature width. The first axis counts complete groups of eight records per draw or intervention. This gives 24 groups for A and 60 for the concatenated F and edited F bank. No inferred event position, target value, fitted parameter, exclusion, decision threshold or random number changes.

Before reopening the audit, check the original code and ledger hashes and require this exact one-line difference. Complete only the interrupted audit on the existing files. Require its original tolerances and all decisions to agree. If it fails, stop again. The sole compact replay will use the corrected verifier. No further model measurements or replacement samples.
