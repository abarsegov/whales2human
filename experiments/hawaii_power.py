"""464931ed. python -I hawaii_power.py [--procs 2] (synthetic inputs only)"""
import argparse
import multiprocessing
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hawaii_clock as model

REPS = 120
EFFECTS = (0, 2, 4, 8)
SCENARIOS = ("three", "nine", "uneven")
FILES = np.arange(3)*60*model.SEC
OPEN = np.ones(3, bool)


def track(events, delay):
    ticks = np.rint(events*model.SEC).astype(np.int64)
    ticks = ticks[(ticks >= 0) & (ticks < 180*model.SEC)]
    assert len(ticks) >= 18 and np.all(np.diff(ticks) > 3000)
    return model.Track(np.column_stack((ticks, np.full(len(ticks), delay))), FILES, OPEN)


def one(job):
    case, repeat = job
    rng = np.random.default_rng([model.SEED, case, repeat])
    groups = ([12]*3, [12]*9, [30, 3, 3])[case]
    day = np.repeat(np.arange(len(groups)), groups)
    n = len(day)
    loss, clock = (.15, .005) if case == 2 else (.05, .001)
    times = np.concatenate([np.arange(size) % 3 for size in groups])
    baseline = rng.uniform(.54, .68, (len(groups), 3))[day, times]
    jitter = rng.uniform(.015, .030, len(groups))[day]
    other = baseline*(1+rng.choice([-1, 1], size=n)*rng.uniform(.03, .18, n))
    phase_shift = rng.uniform(0, 2*np.pi, n)
    drift = rng.uniform(-.2, .2, n)/60
    origin = rng.uniform(0, 1, n)
    # Jittered emissions around a latent A cycle. Errors apply separately to the recorded times.
    a = origin[:, None]+np.arange(450)*other[:, None]+rng.normal(0, .006, (n, 450))
    recorded = a+rng.normal(0, clock, a.shape)
    heard = rng.random(a.shape) >= loss
    tracks = [track(t[mask], 0) for t, mask in zip(recorded, heard)]
    eps = rng.normal(size=(n, 179))*jitter[:, None]
    for i in range(1, eps.shape[1]):
        eps[:, i] += .25*eps[:, i-1]
    b = np.empty((n, 180))
    b[:, 0] = rng.uniform(1, 16, n)
    keep = rng.random(b.shape) >= loss
    noise = rng.normal(0, clock, b.shape)
    outcomes = []
    for effect in EFFECTS:
        try:
            for i in range(b.shape[1]-1):
                angle = 2*np.pi*((b[:, i]-origin)/other+drift*b[:, i])+phase_shift
                b[:, i+1] = b[:, i]+baseline+eps[:, i]+.001*effect*np.cos(angle)
            totals = np.zeros((len(groups), 5))
            for index, t in enumerate(b+noise):
                B = track(t[keep[index]], 14000)
                _, rows = model.predict(tracks[index], B)
                totals[day[index]] += model.total(rows)
            assert np.all(np.isfinite(totals))
            support, passed = model.assess(totals)
            outcomes.append([passed, not support, 0, min(totals[:, 0]), sum(totals[:, 0])])
        except (FloatingPointError, np.linalg.LinAlgError, AssertionError):
            outcomes.append([0, 0, 1, 0, 0])
    return outcomes


def wilson(k, n):
    z = 1.95996398454
    p = k/n
    center = p+z*z/(2*n)
    half = z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return np.clip((center+np.array([-half, half]))/(1+z*z/n), 0, 1)


def smoke():
    t = np.arange(150)*.6+.28
    a = track(t-.21, 5000)
    b = track(t+.005*np.sin(np.arange(len(t))), 11000)
    # Identical gap histories are excluded as possible copies.
    assert model.predict(a, track(t, 16000))[0] == 0
    n, rows = model.predict(a, b)
    assert n > 18 and len(rows) > 0 and np.isfinite(rows).all()
    assert np.all(abs(rows[:, 3]-rows[:, 4]) <= 4.000001)
    assert wilson(0, REPS)[1] > 0 and wilson(REPS, REPS)[0] < 1
    # A target never enters its own training period.
    cut = 65.
    _, short = model.predict(track((t-.21)[t-.21 <= cut], 5000),
                             track((t+.005*np.sin(np.arange(len(t))))[t <= cut], 11000))
    assert np.allclose(rows[rows[:, 0] <= cut*model.SEC, :6], short[:, :6])
    print("synthetic feature checks passed", flush=True)


def run(procs):
    smoke()
    jobs = [(j, i) for j in range(3) for i in range(REPS)]
    if procs > 1:
        with multiprocessing.get_context("spawn").Pool(procs) as pool:
            values = pool.map(one, jobs, chunksize=3)
    else:
        values = [one(j) for j in jobs]
    data = np.array(values).reshape(3, REPS, 4, 5)
    print("seed replicates", model.SEED, REPS)
    print("case ms pass unsupported failures rate lower upper median-min-date-n median-total-n")
    for case, grid in zip(SCENARIOS, data):
        for amplitude, outcomes in zip(EFFECTS, grid.transpose(1, 0, 2)):
            k, missing, failures = outcomes[:, :3].sum(0).astype(int)
            print(case, amplitude, k, missing, failures,
                  *np.round([k/REPS, *wilson(k, REPS)], 6), *np.median(outcomes[:, 3:], axis=0))
    print("ordinary sensitivity gate", bool(data[0, :, 1, 0].mean() >= .8 and data[0, :, 0, 0].mean() <= .05))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--procs", type=int, default=1)
    run(parser.parse_args().procs)
