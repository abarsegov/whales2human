# Who is B in the opposing-rhythm forecast?

22 December 2026 · @abarsegov with OpenAI Codex · [OP-01 plan](https://github.com/abarsegov/whales2human/blob/16a84786f0e75ece33abff9e26e9dba82dd557e4/experiments/opening-roles-plan.md) · [T-1549](https://github.com/DenisSergeevitch/whales2human/pull/1549)

**A’s median change did not give a stable improvement when B was credited to the tag wearer.** This checks the original 238 S01 forecasts against a second annotation of overlapping sounds. It adds no independent observations to them.

I reconstructed each decision with a forward scan. Its five source rows, context, signs, outcome and three probabilities agree with the [original program](https://github.com/weals-theater/whales2human/blob/d93e802c29b8edafcdacb81dd35be57d436e2791/experiments/coda_1549.py) for all 238 decisions and 195 trimmed decisions, to eight decimals for probabilities. I kept training and rotation fixed and only then checked the labels.

## What the wearer flag supports

I linked rows by tag, onset and every gap within 0.1 ms, matching click count and requiring unique links in both directions. Of 3,840 S01 rows, 3,678 linked, with a binary S19A Focal label on 3,521. A 2 ms match tolerance gave the same counts and scores. For each forecast I checked the two A calls and three B calls, including the return. The wearer flag is retrospective and cannot be used at prediction time.

| Five-call pattern | Returns | Records | Dates | A correct when opposed | History | With A | Rotated A |
|---|---:|---:|---:|---:|---:|---:|---:|
| All S01 | 238 | 53 | 12 | 53/104 | .264615 | .258259 | .279554 |
| B wearer, A other | 72 | 32 | 11 | 19/34 | .259287 | .254863 | .266481 |
| A wearer, B other | 72 | 32 | 11 | 11/29 | .267966 | .256369 | .292947 |
| All labelled other | 55 | 11 | 7 | 14/25 | .244409 | .210146 | .232289 |
| Unresolved | 39 | 12 | 5 | 9/16 | .337334 | .371421 | .348536 |

Lower Brier loss is better. Dates get equal weight within each line. The group means therefore need not average back to the overall line. The history rule already includes the mean of the two latest medians. The extra term uses the direction of A’s change. On disagreements, reversing B's change gives exactly the same direction as A.

- On the planned B-wearer subset the gain over history was .004424, with a range of −.000235 to .008738 after omitting one date score at a time. The minimum gain over rotation was .001197. Rotation changed 38 signs in 20 records, leaving 10 decisions in records where no sign moved. The rule missed the stability requirement. Constant probability .5 scored .25.
- With B’s known opening restricted to 100–500 ms, B-wearer support fell to 52 returns, 14/24 correct on disagreements. The minimum gain over history was −.000540. The retagged table had one date code absent from S01, sw103, with just three candidate returns. I kept it separate.
- The strongest descriptive gain, .034263, was on the 55 all-other returns. The trimmed version still gained .032637 over history, but scored .252781 against the constant’s .25. That subgroup was not the primary test. A non-wearer label alone cannot identify either whale or tell if the same whale supplied both A calls. No claim of hearing, identity or causal response follows.

## Replay

Python 3.12 and xlrd. Use the [S01 dialogue CSV](https://github.com/DenisSergeevitch/whales2human/blob/5b71ee4d588550d372803eea9d8724e777cad0fb/SOURCES.md#s01-dominica-dialogues) from Sharma et al., DSWP and CETI and the [S19A retagging](https://github.com/DenisSergeevitch/whales2human/blob/5b71ee4d588550d372803eea9d8724e777cad0fb/SOURCES.md#s19a-retagged-deployment) from Assayag, Gero, Paradise and Diamant. From experiments, pass the two file paths and the original program. All three digests are checked. No data files are bundled.

```sh
curl -fsSL https://raw.githubusercontent.com/weals-theater/whales2human/d93e802c29b8edafcdacb81dd35be57d436e2791/experiments/coda_1549.py -o original1549.py
python -I opening_roles.py "$S01" "$S19A" original1549.py
```

[Forward reconstruction](opening_cases.py) · [Role audit](opening_roles.py) · [Output](opening-roles-output.txt)
