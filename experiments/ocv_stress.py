"""OCV-03. Conditional alternatives and a counterexample using two independent clocks."""
from collections import Counter
from decimal import Decimal as D
from fractions import Fraction as F
from itertools import product
import sys

from occupied_voice import Block, audit, graph, intervals
from ocv_law import Law, analyze, exact, ratio, sw


def color_check():
    """Directly enumerate every assignment to named voices on short interval graphs."""
    checked = 0
    for n in range(1, 6):
        t = tuple(D(i)/2 for i in range(n))
        for lengths in ((".3",), ("1", "1.2", ".5"), ("2.3", ".3")):
            d = tuple(D(lengths[i % len(lengths)]) for i in range(n))
            pairs = [(i, j) for i in range(n) for j in range(i+1, n) if t[i]+d[i] > t[j]]
            k = max(2, max(1+sum(j == u for i, j in pairs) for u in range(n)))
            # Voice 0 is the wearer. A positive integer names an outside voice.
            hist = Counter()
            for ids in product(range(k+1), repeat=n):
                if any(ids[i] == ids[j] != 0 for i, j in pairs):
                    continue
                fixed = tuple((i, j) for i, j in pairs if ids[i] == ids[j] == 0)
                bits = tuple(int(x == 0) for x in ids)
                hist[sum(bits), fixed, sw(bits)] += 1
            for w in product((0, 1), repeat=n):
                fixed = tuple((i, j) for i, j in pairs if w[i] and w[j])
                ways = [hist[sum(w), fixed, s] for s in range(n)]
                while not ways[-1]:
                    ways.pop()
                law = exact(Block("test", t, d, w), pool=True)
                assert law == Law(ways, sum(s*p for s, p in enumerate(ways)))
                checked += 1
    print("short weighted checks against explicit voice assignments", checked)


def independent_clocks():
    """Illustration only. No parameter estimated from field data."""
    # Two 4 s clocks, each with twelve 1 s series. All 40 x 40 phase pairs.
    # A half-step on the second grid rules out exact ties.
    tails = []
    memo = {}
    for a, b in product(range(40), repeat=2):
        calls = sorted((4*i+offset, who) for i in range(12)
                       for offset, who in ((D(a)/10, 1), (D(b)/10+D(".05"), 0)))
        t, y = zip(*calls)
        block = Block("toy", t, (D(1),)*24, y)
        assert sw(y) == 23 and len(t) == 24
        key = (tuple(graph(block)), y)
        if key not in memo:
            law = exact(block)
            memo[key] = F(law.hist[23], sum(law.hist))
        tails.append(memo[key])
    print("independent periodic phase pairs, wearer-law tail <= .025, min, max",
          len(tails), sum(p <= F(1, 40) for p in tails), ratio(min(tails)), ratio(max(tails)))


def challenges(path):
    blocks, _ = intervals(path)
    kcounts = Counter(max(2, 1+max(m.bit_count() for m in graph(b))) for b in blocks)
    print("K per block, number of blocks", sorted(kcounts.items()))
    passes = []
    for label, pad, pool, fixed in [("finite", D(0), True, False),
                                    ("rest_500ms", D(".5"), False, False),
                                    ("erode_20ms", D("-.02"), False, False),
                                    ("fixed_ends", D(0), False, True),
                                    ("omit_061b", D(0), False, False)]:
        use = [b for b in blocks if label != "omit_061b" or b.tag != "061b"]
        stats = audit(use, pad)
        laws = [exact(b, pad, pool, fixed) for b in use]
        print("conflict_pairs blocks_with_conflict forced_wearers one_switch_count_blocks",
              stats["11"], stats["affected_blocks"], stats["forced_wearers"],
              sum(sum(x > 0 for x in law.hist) == 1 for law in laws))
        result = analyze(use, laws, label)
        passes.append(result.tail <= F(1, 40) and (result.obs > result.expected if label == "omit_061b"
                                                   else min(result.signs) > 0))
    print("residual challenges", passes, "pass all", all(passes))


if __name__ == "__main__":
    color_check()
    independent_clocks()
    challenges(sys.argv[1])
