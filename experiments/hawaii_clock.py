"""464931ed. Past-only timing predictors shared by simulation and recorded-data checks."""
import numpy as np

SEC = 100000  # time in 10 microseconds
MS = 100
SEED = 464931


class Track:
    """Assigned nonrepeat marks. Files are known recording windows, specified in time ticks."""

    def __init__(self, marks, starts, ok):
        self.t, self.d = marks.T
        self.starts = starts
        self.f = np.searchsorted(starts, self.t, side="right")-1
        self.gaps = np.diff(self.t)
        self.binding = np.lib.stride_tricks.sliding_window_view(self.gaps, 12)
        self.period = np.zeros(len(self.t), dtype=np.int64)
        window = self.binding[:, -5:]
        p = np.sort(window, axis=1)[:, 2]
        valid = ((window.min(1) >= 30000) & (window.max(1) <= 150000) &
                 (5*abs(window-p[:, None]).max(1) <= p))
        self.period[12:] = p*valid
        self.period[:17] = 0
        self.control = np.random.default_rng(SEED).uniform(0, 2*np.pi, len(self.t))
        ii = np.flatnonzero(self.period)
        i = ii[(self.f[ii] >= 0) & (self.f[ii] == self.f[ii-5])]
        deadline = self.t[i]+self.period[i]+50*MS
        self.b = i[ok[self.f[i]] & (deadline <= starts[self.f[i]]+60*SEC)]
        # Only used to score a current forecast or fit one issued >=2 s later.
        self.y = np.clip((np.r_[self.gaps, 3*SEC]-self.period)/MS, -50, 50)


def eligible(A, B):
    i = B.b[(B.t[B.b] > A.t[0]) & (B.t[B.b] <= A.t[-1]+150000)]
    if not len(i):
        return i, i
    j = np.searchsorted(A.t, B.t[i], side="right")-1
    age = B.t[i]-A.t[j]
    ok = ((A.f[j] == B.f[i]) & (age > 15*MS) & (age <= A.period[j]) &
          (abs(A.d[j]-B.d[i]) >= 5000))
    i, j = i[ok], j[ok]
    if not len(i):
        return i, j
    # A's query window around the preceding B is closed before the current B arrives.
    prev = B.t[i-1]
    clean = np.searchsorted(A.t, prev-15*MS) == np.searchsorted(A.t, prev+15*MS, side="right")
    echo = (abs(A.binding[j-12]-B.binding[i-12]) < 150).sum(axis=1) >= 10
    keep = clean & ~echo
    return i[keep], j[keep]


def design(angle):
    return np.column_stack((np.cos(angle), np.sin(angle)))


def regression(current, earlier, centered_y):
    center = earlier.mean(axis=1)
    z = earlier-center[:, None, :]
    gram = z.transpose(0, 2, 1) @ z+100*np.eye(2)
    coef = np.linalg.solve(gram, z.transpose(0, 2, 1) @ centered_y[:, :, None])[:, :, 0]
    return np.clip(((current-center)*coef).sum(axis=1), -4, 4)


def predict(A, B):
    i, j = eligible(A, B)
    if len(i) < 19:
        return len(i), np.empty((0, 7))
    t = B.t[i]
    stop = np.searchsorted(t, t-2*SEC, side="right")
    ix = np.flatnonzero(stop >= 18)
    ix = ix[t[ix]-t[stop[ix]-18] <= 60*SEC]
    if not len(ix):
        return len(i), np.empty((0, 7))
    rows = stop[ix, None]+np.arange(-18, 0)
    assert np.all(t[rows]+B.period[i[rows]]+50*MS < t[ix, None])
    y = B.y[i[rows]]
    base = y.mean(1)
    angle = 2*np.pi*(t-A.t[j])/A.period[j]
    actual, fake = design(angle), design(B.control[i])
    q = []
    for v in (actual, fake):
        step = regression(v[ix], v[rows], y-base[:, None])
        q.append(np.clip(base+step, -50, 50))
    target = i[ix]
    return len(i), np.column_stack((t[ix], target, t[ix]+B.period[target]+50*MS,
                                     base, q[0], q[1], B.y[target]))


def error(rows):
    return (rows[:, [3, 4, 5]]-rows[:, 6:7])**2


def assess(totals):
    # Each date: count and four sums of squared error (baseline, phase, unrelated, P alone).
    supported = bool(np.all(totals[:, 0] >= 100))
    if not supported:
        return supported, False
    mse = totals[:, 1:]/totals[:, :1]
    gain = mse[:, 0]-mse[:, 1]
    omit = (gain.sum()-gain)/(len(gain)-1)
    baseline, fitted, fake, period = mse.mean(0)
    checks = [gain.mean() >= 1, 3*sum(gain > 0) >= 2*len(gain), min(omit) > 0,
              fitted < fake, fitted < period]
    return supported, bool(all(checks))


def total(rows):
    return np.r_[len(rows), error(rows).sum(axis=0), (rows[:, 6]**2).sum()]
