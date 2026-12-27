"""GQA-03. Rebuild the audit after every date deletion and remove each design feature."""
import sys

from gqa_benchmark import TAGS, details, fractions, gqa_check, masked, passed, read


def report(path):
    blocks = read(path)
    expected = gqa_check.check(path)
    print("omitted independent_v quartet_v reduction_pct max_pct_h0 max_pct_h2 gate")
    for mask in ("switch", "repeat"):
        print(mask)
        results = []
        for tag in TAGS:
            frame, delta, _ = masked(blocks, mask, tag)
            data, costs = details(frame, delta)
            assert data == expected[mask, tag]
            ind, q = data[:2]
            gain = 100*(1-q/ind)
            a, b = fractions(costs)
            ok = passed(ind, q, costs)
            print(tag, ind, q, f"{gain:.5f} {a:.5f} {b:.5f}", ok)
            results.append((gain, a, b, ok))
        gain, a, b, ok = zip(*results)
        print("worst", mask, f"{min(gain):.5f} {max(a):.5f} {max(b):.5f}", sum(ok), "of", len(TAGS))

    print("mask rule independent_v quartet_v reduction_pct max_pct_h0 max_pct_h2")
    for mask in ("switch", "repeat", "mixed"):
        frame, delta, _ = masked(blocks, mask)
        for rule, endpoint, order in (("both", True, True), ("duration", False, True),
                                     ("endpoint", True, False)):
            data, costs = details(frame, delta, endpoint, order)
            ind, q = data[:2]
            if endpoint and order:
                assert data == expected[mask, ""]
            print(mask, rule, ind, q, f"{100*(1-q/ind):.5f}",
                  *(f"{x:.5f}" for x in fractions(costs)))
    print("PASS reference integration on 28 omissions and mixed mask")


if __name__ == "__main__":
    assert __debug__
    report(sys.argv[1])
