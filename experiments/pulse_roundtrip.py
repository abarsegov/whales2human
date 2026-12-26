"""DQ-02. No archived input. Verify the decoder and causal prefix construction."""
from random import Random

from pulse_decode import decode
from pulse_encode import encode
from pulse_model import Model


def test():
    rng = Random(81316)
    fixtures = [[(0, 0)], [(0, 1)], [(0, 0), (0, 0), (0, 1), (31, 1), (32, 0)],
                [(0, 0), (32*32, 1), (65*32, 0), (10**8, 0)]]
    for i in range(30):
        stamps = [0]
        for _ in range(rng.randrange(2, 180)):
            stamps.append(stamps[-1] + rng.choice([0, 1, 32, 70, 130, 560, 1090, 25000]))
        fixtures.append(sorted((t, rng.randrange(2)) for t in stamps))
    for mode in ('A', 'B', 'C1', 'C2'):
        for points in fixtures:
            buf = encode(points, mode)
            assert decode(buf, mode) == points
        # With identical completed bins both current predictions are fixed before either bit.
        p, q = Model(mode), Model(mode)
        for t in range(16):
            assert p.probabilities(t) == q.probabilities(t)
            common = [(32 * t, t % 2)] if t % 3 else []
            p.observe(t, common)
            q.observe(t, common if t < 15 else [(32 * t, 0), (32 * t + 1, 1)])
    print('exact packet round trips', 4 * len(fixtures), 'including ties, dense bins and long skips')


if __name__ == '__main__':
    test()
