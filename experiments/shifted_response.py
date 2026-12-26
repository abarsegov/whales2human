"""SR-01. Synthetic head-window test for #3198. No input files or event list."""
import numpy as np
import sys

LENGTHS = (300, 600, 1200)
RATES = (0., .10, .15)
TRIALS, GROUPS, EACH = 200, 27, 4
N = GROUPS*EACH


def windows(signal):
    # A click occurs at i+.5 seconds. For onset j, offset j+1, subtract
    # the median on [j-10,j) from the median on [j+2,j+12).
    med = np.median(np.lib.stride_tricks.sliding_window_view(signal, 10, axis=1), axis=2)
    out = np.zeros_like(signal)
    out[:, 15:-16] = med[:, 17:-5]-med[:, 5:-17]
    return out


def literal(signal, j):
    if 15 <= j <= len(signal)-17:
        return np.median(signal[j+2:j+12])-np.median(signal[j-10:j])
    return 0.


def toy():
    for seconds in LENGTHS:
        at = seconds//2
        clicks = np.zeros((1, seconds))
        base = windows(clicks)
        clicks[0, at+3:at+33] += 10
        x = windows(clicks)[0]
        assert np.array_equal(x, [literal(clicks[0], j) for j in range(seconds)])
        assert not np.any(base) and x[at] == 10 and x.sum() == 0
        valid = seconds-31
        print('Seconds, eligible, observed, positive/negative windows, signed mean, absolute mean, contrast:',
              seconds, valid, x[at], (x > 0).sum(), (x < 0).sum(), x.sum()/valid,
              round(abs(x).sum()/valid, 6), round(x[at]-abs(x).sum()/valid, 6))


def table(values, phase, period):
    # Three equally spaced onsets make a shift modulo one period sufficient.
    by_rec = abs(values.reshape(N, 3, period)).sum(1)
    return by_rec[np.arange(N)[:, None], phase].reshape(GROUPS, EACH, -1).sum(1)


def evaluate(total, count, check):
    usual = total[:, 1:].sum(1)/count[:, 1:].sum(1)
    effect = (total[:, 0]-usual*count[:, 0]).sum()/count[:, 0].sum()
    center = total.sum(1)/count.sum(1)
    far = abs((total-center[:, None]*count).sum(0)/count.sum(0))
    p = np.mean(far >= far[0]-1e-12)
    if check:
        d = []
        for row, numbers in zip(total.T, count.T):
            d.append(abs(sum(a-b*c for a, b, c in zip(row, numbers, center))/sum(numbers)))
        assert sum(x >= d[0]-1e-12 for x in d) == round(len(d)*p)
    return effect, float(p <= .0125)


def simulate(rng, seconds):
    period = seconds//3
    shifts = np.arange(3)*period
    index = shifts[:, None]+3+np.arange(30)
    history = []
    for trial in range(TRIALS):
        base = rng.normal(0, 4, (N, seconds))
        scores = windows(base)
        phase = rng.integers(0, period, (N, 1000))
        phase[:, 0] = rng.integers(40, period-40+1, N)
        ok = ((phase >= 15).astype(int)+1+(phase <= period-17))
        count = ok.reshape(GROUPS, EACH, -1).sum(1)
        clean = table(scores, phase, period)
        u = rng.random((N, 3))
        sign = rng.choice([-10., 10.], (N, 3))
        results = []
        for rate in RATES:
            changed = np.flatnonzero((u < rate).any(1))
            modified = scores.copy()
            if len(changed):
                data = base[changed].copy()
                offsets = index[None, :, :]+phase[changed, 0, None, None]
                data[np.arange(len(data))[:, None, None], offsets] += (
                    sign[changed]*(u[changed] < rate))[:, :, None]
                modified[changed] = windows(data)
                if not trial:
                    assert np.allclose(modified[changed[0]], [literal(data[0], j) for j in range(seconds)])
            live = table(modified, phase, period)
            frozen = clean.copy()
            frozen[:, 0] = live[:, 0]
            a, b = evaluate(frozen, count, trial == 0), evaluate(live, count, trial == 0)
            if not rate:
                assert np.array_equal(frozen, live) and a == b
            results.append((*a, *b))
        history.append(results)
    for rate, row in zip(RATES, np.array(history).transpose(1, 0, 2)):
        diff = row[:, :2]-row[:, 2:]
        discordant = [int((diff[:, 1] == s).sum()) for s in (1, -1)] if EACH < 4 else []
        print(seconds, rate, ' '.join(f'{x:.6f}' for x in [
            *row.mean(0), *diff.mean(0), *(diff.std(0, ddof=1)/np.sqrt(TRIALS))]), *discordant, flush=True)


if __name__ == '__main__':
    if sys.argv[1] == 'toy':
        toy()
    elif sys.argv[1] == 'sim':
        rng = np.random.default_rng(319826)
        print('seconds rate frozen_dB frozen_pass rebuilt_dB rebuilt_pass diff_dB diff_pass SE_dB SE_pass')
        for length in LENGTHS:
            simulate(rng, length)
    elif sys.argv[1] == 'size':
        for EACH in (1, 2):
            N = GROUPS*EACH
            rng = np.random.default_rng(319826+EACH)
            print('recordings', N, 'opportunities', 3*N)
            print('seconds rate frozen_dB frozen_pass rebuilt_dB rebuilt_pass diff_dB diff_pass SE_dB SE_pass frozen_only rebuilt_only')
            for length in LENGTHS:
                simulate(rng, length)
