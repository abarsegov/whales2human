"""Causal probabilities for the two occupancy bits of each transport bin."""
from candidate_one import context as one
from candidate_two import context as two


def quantize(num, den):
    return max(1, min(4095, (num * 4096 + den // 2) // den))


def correct(p, values):
    # Observed hits and misses versus sums of previously predicted probabilities.
    n, hits, expected = values
    pos = p * (hits + 2) * (4096 * (n + 2) - expected)
    neg = (4096 - p) * (n - hits + 2) * (expected + 8192)
    return quantize(pos, pos + neg)


class Model:
    def __init__(self, mode):
        self.transform = {'A': None, 'B': None, 'C1': one, 'C2': two}[mode]
        self.shared = mode != 'A'
        self.events = []
        self.last = [None, None]
        self.gap = [-1, -1]
        self.coarse, self.fine, self.tempo, self.cross = {}, {}, {}, {}
        self.key = self.transform([]) if self.transform else None
        self.rate = -1
        self.prev = None

    def probabilities(self, tick):
        elapsed = tick - self.prev if self.prev is not None else 1000
        band = 0 if elapsed <= 2 else 1 if elapsed <= 5 else 2 if elapsed <= 12 else 3
        self.update = []
        probs = []
        for bit in (0, 1):
            last = self.last[bit]
            age = tick - last // 32 if last is not None else 0
            age = min(age, 16) if age < 32 else 17
            coarse = self.coarse.setdefault((bit, age), [0, 0])
            fine = self.fine.setdefault((bit, age, self.gap[bit]), [0, 0])
            den = 2 * (coarse[0] + 1)
            p = quantize(fine[1] * den + 8 * (2 * coarse[1] + 1), den * (fine[0] + 8))
            pending = [(coarse, None), (fine, None)]
            if self.shared:
                common = self.tempo.setdefault((bit, band, self.rate), [0, 0, 0])
                pending.append((common, p))
                p = correct(p, common)
            if self.transform:
                pair = self.cross.setdefault((bit, band, self.key), [0, 0, 0])
                pending.append((pair, p))
                p = correct(p, pair)
            probs.append(p)
            self.update.append(pending)
        return probs

    def observe(self, tick, points):
        used = [0, 0]
        for stamp, bit in points:
            assert stamp // 32 == tick
            last = self.last[bit]
            if last is not None:
                self.gap[bit] = (stamp - last).bit_length()
            self.last[bit] = stamp
            used[bit] = 1
        for bit, todo in enumerate(self.update):
            for stat, p in todo:
                stat[0] += 1
                stat[1] += used[bit]
                if p is not None:
                    stat[2] += p
        if points:
            self.prev = tick
            self.events.extend(points)
            del self.events[:-64]
            if self.shared and len(self.events) >= 2:
                stamps = [x for x, _ in self.events[-9:]]
                gaps = sorted(y - x for x, y in zip(stamps, stamps[1:]))
                self.rate = gaps[len(gaps)//2].bit_length()
            if self.transform:
                self.key = self.transform(self.events)
