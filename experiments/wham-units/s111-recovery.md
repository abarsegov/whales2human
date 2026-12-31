# S111 · Completion after a serialization stop

2026-12-31 15:20:12 UTC · [Original code](https://github.com/abarsegov/whales2human/commit/33c10f6479c9b0b4a5fd8b9bba8eb98531fef74e) · [Plan](s111-plan.md)

The first pass stopped at the byte-level nonfinite-value check while saving the summary. The header contains `,inflation,`, which includes the forbidden prefix `,inf`. Four output tables and the input lock already existed. Before viewing any S111 results, we retained the partial files and recorded their SHA-256 values.

```json
{
 "s111-contrasts.csv": "26cafaacfbb71e87473234a7374379cdc67e12a044d1a4fe51b8f3206661ee74",
 "s111-draws.csv": "7d7bd5cf05a0a53c0efe0524f619ede0d5eb16e60fb68dfb96a91c8ec4b7aac0",
 "s111-lock.json": "abf6ce5cf6db4e48aead8bd7da2938379afab7618a75770f8cf1fc4b289aeeb2",
 "s111-parts.csv": "b1909a8099bb164742a759b9bfaabae460934693b657b22fe5a063c284277c74",
 "s111-paths.csv": "ee0604f7d24c9271cde8063cae4f747f3acf3e090ae678653f7dd66017747b49"
}
```

The original code remains unchanged, including its stop. A separately committed [completion driver](s111_finish.py) must call the exact same analytical functions on the same locked inputs. The original check is replaced by reading every nonempty numeric cell and requiring a finite value. Test the intended header and invalid values before computing. Compare all four existing tables byte for byte before creating any remaining tables, gates or ledger. Keep the independent auditor unchanged. Stop if any prior byte, metric, decision, input hash or verification fails. No new fit, modified contrast, selection, threshold or resampling. Use the same driver with --check for the planned clean replay.
