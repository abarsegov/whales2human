import hashlib
import importlib.util
import json
import sys

EXPECTED = '1ff333b88ec549818d28f7851844977b204e38efd28d469a57858a02b2a2760c'
path, data = sys.argv[1:3]
with open(path, 'rb') as f:
    assert hashlib.sha256(f.read()).hexdigest() == EXPECTED, 'scorer hash mismatch'
spec = importlib.util.spec_from_file_location('frozen_scorer', path)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
import numpy as np
labels, told, when, delay = m.usable(m.read(data))
labels, when, delay = labels[told], when[told], delay[told]
labels = labels.tolist()
assert len(told) == 50 and len(labels) == 45
assert all(when[i] <= when[i+1] for i in range(len(when)-1))
offsets = np.arange(-1, 1.001, .02)
slopes = np.arange(-50, 51, 5) * 1e-6
middle = (when.min() + when.max()) / 2
clocks = [(i, j, float(o), float(p)) for i, o in enumerate(offsets) for j, p in enumerate(slopes)]
residual = [[float(d - o - p * (t - middle)) for t, d in zip(when, delay)] for _, _, o, p in clocks]
signs = [[int(x > 0) - int(x < 0) for x in row] for row in residual]


def total(c, indices):
    return sum((1 + signs[c][i] * int(labels[i])) / 2 for i in indices)

all_indices = list(range(len(labels)))
assert max(total(c, all_indices) for c in range(len(clocks))) == 45
assert round(sum((int(x > 0) - int(x < 0)) == int(y) for x, y in zip(delay, labels)) / len(labels) * 100) == 67
blocks = [[]]
for i in all_indices:
    if i and when[i] - when[i-1] > 600:
        blocks.append([])
    blocks[-1].append(i)
assert len(blocks) >= 4, 'insufficient block support'
cut = len(blocks) // 2
train = [i for b in blocks[:cut] for i in b]
test = [i for b in blocks[cut:] for i in b]


def maximizers(indices, candidates):
    values = [(total(c, indices), c) for c in candidates]
    best = max(x[0] for x in values)
    return [c for v, c in values if v == best]


def key(c):
    i, j, _, _ = clocks[c]
    return ((i-50)**2 + (j-10)**2 * 25, abs(j-10), abs(i-50), j-10, i-50)
def block_mean(c):
    return sum(total(c, b) / len(b) for b in blocks[cut:]) / (len(blocks) - cut)


def summary(c):
    a = [i for i in test if labels[i] == 1]
    b = [i for i in test if labels[i] == -1]
    return dict(correct=total(c, test), a=total(c, a), b=total(c, b),
                equal_block=block_mean(c))


best = maximizers(train, range(len(clocks)))
selected = min(best, key=key)
restricted = maximizers(train, [c for c in range(len(clocks)) if clocks[c][1] == 10])
selected_offset = min(restricted, key=key)
original = labels[:]
for i in test:
    labels[i] *= -1
flipped = maximizers(train, range(len(clocks)))
assert flipped == best and min(flipped, key=key) == selected
labels[:] = original
counts = {'all_correct': 0, 'all_wrong': 0, 'vary_or_zero': 0}
for i in test:
    outcomes = {signs[c][i] * labels[i] for c in best}
    category = 'all_correct' if outcomes == {1} else 'all_wrong' if outcomes == {-1} else 'vary_or_zero'
    counts[category] += 1
majority = 1 if sum(labels[i] for i in train) >= 0 else -1
fixed = dict(
    train_blocks=cut, test_blocks=len(blocks)-cut, train_count=len(train),
    test_count=len(test), maximizers=len(best),
    worst=min(total(c, test) for c in best), best=max(total(c, test) for c in best),
    block_min=min(map(block_mean, best)), block_max=max(map(block_mean, best)),
    forced=counts, selected=summary(selected), offset_only=summary(selected_offset),
    nominal=sum((1 + (int(delay[i] > 0) - int(delay[i] < 0)) * labels[i]) / 2 for i in test),
    majority=sum(labels[i] == majority for i in test),
    margin_20ms_all=sum(all(residual[c][i]*labels[i] > .02 for c in best) for i in test),
    near_zero_1us_any=sum(any(abs(residual[c][i]) <= 1e-6 for c in best) for i in test),
    held_flip_invariant=flipped == best)
rolling = dict(correct=0, a=0, b=0, low=0, high=0, over20=0)
for k in range(cut, len(blocks)):
    tr = [i for b in blocks[:k] for i in b]
    te = blocks[k]
    fits = maximizers(tr, range(len(clocks)))
    c = min(fits, key=key)
    rolling['correct'] += total(c, te)
    rolling['a'] += total(c, [i for i in te if labels[i] == 1])
    rolling['b'] += total(c, [i for i in te if labels[i] == -1])
    rolling['low'] += min(total(x, te) for x in fits)
    rolling['high'] += max(total(x, te) for x in fits)
    rolling['over20'] += sum(all(residual[x][i]*labels[i] > .02 for x in fits) for i in te)
print(json.dumps({'fixed': fixed, 'expanding': rolling}, indent=2))
