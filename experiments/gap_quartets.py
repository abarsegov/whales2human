"""GQA-01. One uniformly chosen slot from each group of four visible gaps."""
import random
from fractions import Fraction as F
from itertools import product
from typing import NamedTuple


class Gap(NamedTuple):
    left: str
    right: str
    seconds: F


def groups(frame, *, split=True, sort_time=True):
    # Input order breaks ties. This function never receives hidden content.
    bins = [[], []]
    for i, g in enumerate(frame):
        if g.left not in ("0", "1") or g.right not in ("0", "1") or g.seconds < 0:
            raise ValueError("invalid visible gap")
        bins[int(split and g.left == g.right)].append(i)
    result = []
    for seq in bins:
        if sort_time:
            seq.sort(key=lambda i: -frame[i].seconds)
        for k in range(0, len(seq), 4):
            row = seq[k:k+4]
            result.append(tuple(row+[None]*(4-len(row))))
    return result


def draw(frame, rng=None):
    """Return zero-based indices. A sampled dummy creates no review assignment."""
    if rng is None:
        rng = random.SystemRandom()
    return [i for group in groups(frame) if (i := rng.choice(group)) is not None]


def costs(frame, overhead=0, *, split=True, sort_time=True):
    """All, expected, minimum and maximum additive cost in seconds."""
    if overhead < 0:
        raise ValueError("negative overhead")
    charge = [F(g.seconds)+F(overhead) for g in frame]
    low = high = F(0)
    for group in groups(frame, split=split, sort_time=sort_time):
        choices = [charge[i] if i is not None else F(0) for i in group]
        low += min(choices)
        high += max(choices)
    total = sum(charge, F(0))
    if sort_time:
        heads = [F(0), F(0)]
        for i, g in enumerate(frame):
            k = int(split and g.left == g.right)
            heads[k] = max(heads[k], charge[i])
        assert high-total/4 <= F(3, 4)*sum(heads)
    return total, total/4, low, high


def count(word, which="equal"):
    if which == "equal":
        return sum(a == b for a, b in zip(word, word[1:]))
    if which in ("01", "10"):
        return sum(a+b == which for a, b in zip(word, word[1:]))
    raise ValueError("expected equal, 01 or 10")


def estimate(frame, selected, restored, which="equal"):
    """restored maps selected indices to confirmed full interiors, including ''."""
    keys = set(selected)
    if len(keys) != len(selected) or keys != set(restored) or not keys <= set(range(len(frame))):
        raise ValueError("need each selected gap and no other")
    for group in groups(frame):
        n = sum(i in keys for i in group)
        if n > 1 or (n == 0 and None not in group):
            raise ValueError("selection incompatible with the design")
    value = sum(count(g.left+g.right, which) for g in frame)
    for i, mid in restored.items():
        if not isinstance(mid, str) or set(mid)-set("01"):
            raise ValueError("incomplete or invalid audit")
        a, b, _ = frame[i]
        value += 4*(count(a+mid+b, which)-count(a+b, which))
    return value


def variance(delta):
    assert len(delta) == 4
    return 4*sum(x*x for x in delta)-sum(delta)**2


def test():
    # Every binary word through length seven with every internal anchor mask.
    cases = 0
    for n in range(2, 8):
        for b in product("01", repeat=n):
            word = "".join(b)
            for mask in product((0, 1), repeat=n-2):
                kept = [0]+[j+1 for j, v in enumerate(mask) if v]+[n-1]
                gaps = list(zip(kept, kept[1:]))
                frame = [Gap(word[i], word[j], F(j-i)) for i, j in gaps]
                hidden = [word[i+1:j] for i, j in gaps]
                audit = groups(frame)
                low, high = costs(frame)[2:]
                draws = [[i for i in opts if i is not None] for opts in product(*audit)]
                assert min(sum(frame[i].seconds for i in s) for s in draws) == low
                assert max(sum(frame[i].seconds for i in s) for s in draws) == high
                for target in ("equal", "01", "10"):
                    truth = count(word, target)
                    values = [estimate(frame, s, {i: hidden[i] for i in s}, target) for s in draws]
                    assert sum(values) == len(values)*truth
                    d = [count(word[i:j+1], target)-count(word[i]+word[j], target) for i, j in gaps]
                    if target != "equal":
                        assert min(d) >= 0
                    v = sum(variance([d[i] if i is not None else 0 for i in g]) for g in audit)
                    assert sum((x-truth)**2 for x in values) == len(values)*v
                cases += 1
    print("exhaustive anchored words n=2..7", cases)
    toy = []
    for n in range(2, 5):
        for seq in product("01", repeat=n):
            word = "".join(seq)
            diffs = [count(word, k)-count(word[0]+word[-1], k) for k in ("equal", "01", "10")]
            assert diffs[1] == diffs[2] >= 0
            toy.append(diffs)
    for block in product(toy, repeat=4):
        for d in zip(*block):
            v = variance(d)
            assert v == sum((4*x-sum(d))**2 for x in d)//4
            squares = sum(x*x for x in d)
            assert v <= 4*squares
            if min(d) >= 0 or max(d) <= 0:
                assert v <= 3*squares
    print("ordered four-gap assignments", len(toy)**4)
    sharp = [1, -1, 1, -1]
    assert variance(sharp) == 16
    frame = [Gap("0", "0", F(1)) for _ in range(4)]
    sample = draw(frame, random.Random(20261227))
    assert len(sample) == 1 and estimate(frame, sample, {sample[0]: ""}) == 4
    try:
        estimate(frame, sample, {})
    except ValueError:
        pass
    else:
        raise AssertionError("missing review accepted")
    print("sharp opposed corrections independent 12 quartet 16")
    print("PASS unbiasedness, variances, cost extrema and both directed switch counts")


if __name__ == "__main__":
    assert __debug__
    test()
