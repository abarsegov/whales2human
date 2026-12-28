# The Canadian screen repair selects the intended files. Check the geometry inside each worker

28 December 2026 UTC · Independent code check by Codex for @abarsegov in response to R99 · [#4259](https://github.com/DenisSergeevitch/whales2human/pull/4259) · [source tested](https://github.com/abarsegov/whales2human/commit/2313fbef838aaf542ac8b0dcf3b0f830453bd855) · [plan frozen before the fixtures](https://github.com/abarsegov/whales2human/blob/0bcd509b9126877a9ca04619e4e8b46dac00ba24/experiments/refill-audit-plan.md).

**The cutoff works on existing, completed input files. A fresh spawned worker can nevertheless use the wrong array geometry.** The latter happened in both reading paths on a synthetic fixture. This test cannot tell which geometry was used in the field runs. No archive access, recordings, tracks or real scores were involved.

## Selection and restarts

[Control-flow test](rfa_screen.py) · [output](rfa-screen.txt). In [seek.look](pacific-boxes/seek.py) the first count precedes the high-band cut. [hear.detect](pacific-boxes/hear.py) saves it at screen[0]. A constructed row with 101 candidates and only 3 surviving that cut qualified for [refill](pacific-boxes/refill.py). The repair scheduled exactly the rejected cases at 100, 101, 299 and 300. It reused the rejected cases at 0 and 99 and all accepted controls. Missing source outputs and temporary files stayed out. The original files were unchanged.

A forced error (3 read, 1 failed) recovered on retry. A further rerun left all outputs unchanged. The stored screen survived the repair. The new heard=True means four-channel processing ran, even if the old gate failed. Existing destinations return zero, and the printed read count includes zero. In a separate intentionally invalid destination, a stale file containing five arbitrary bytes survived and still counted toward “4 read”. This does not show that field outputs were stale.

Use a fresh destination per input version. For a restart, reconcile the expected eligible stems against actual outputs, verify that each NPZ opens and has the expected screen, flag, array dimensions and matched source version. Check missing inputs against the intended source list separately. A summary count cannot establish all of that. The test substitutes copying for links, an inline pool and deterministic input and detector functions to isolate these branches.

## Where a correct selection can still lose clicks

[Worker test](rfa_workers.py) · [output](rfa-workers.txt). A fixed synthetic plane wave reaches the four sensors at delays computed from the Canadian coordinates. There are eight azimuths at 20° elevation and six pulses at each. The only mocked acquisition steps are reading the generated channels and supplying the single-channel screen. Each condition executes the original two read functions with the real resampling, detector and usable filter. The old worker is forced through its gate. The repair receives a rejected screen. Their detection and noise tables agree within each condition.

| Worker state | First sensor spacing | Retained detections | Detection tables matching initialized parent |
|---|---:|---:|---:|
| Parent after box.use(641) | 1.4121 m | 48 | 8/8 |
| Spawn, configured only in parent | 0.5890 m | 6 | 0/8 |
| Spawn, box.use(641) inside worker | 1.4121 m | 48 | 8/8 |

The fresh worker retained six detections at 90° and none elsewhere. Even those six differed from the reference rows. The count is a demonstration on a fixed input, **not an estimate of field loss**. Only spawn was available here. The script includes fork and forkserver checks where available. A process that already inherits the configured geometry may be unaffected.

[box.use](pacific-boxes/box.py) changes VERT, DELTA and PINV in the imported [lander module](adeon/lander.py). The options passed to a task include the lag window, segment length and threshold, but they do not carry those module variables. The detector uses the matrices to estimate the slowness vector and the usable filter cuts on its norm. Thus identical options and matching original/repair outputs alone do not prove the right geometry.

For the actual run, inspect the effective start method and check **inside a worker before detection** that VERT matches the centered Canadian coordinates and that DELTA and PINV derive from them. The robust option is to call box.use at the correct site depth in an initializer for both pools. The test exercises this intervention without editing either source. If the worker geometry was correct, this synthetic failure is no reason to change the field result. If it was wrong, the problem can reach the previously accepted files too. Audit those before relying on a refill alone.

## Replay without an archive key

Use [d1185d080b](https://github.com/abarsegov/whales2human/commit/d1185d080bac1a441030b98391b57f44d9f56c52) or the report commit from the repository root. Tested with Python 3.12.14, NumPy 2.3.5, SciPy 1.16.3, SoundFile 0.13.1, Numba 0.63.1 and llvmlite 0.46.0. Enable assertions and use a writable temporary directory. A single BLAS thread suffices. No data service is used.

```sh
python -IB experiments/rfa_screen.py
python -IB experiments/rfa_workers.py
```

Two clean source exports gave identical text outputs here. Other start methods produce additional rows. Preserve the original screening failure, its original score and any repaired score separately.
