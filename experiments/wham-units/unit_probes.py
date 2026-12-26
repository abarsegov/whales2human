"""Locked W synthetic probes. All learned quantities use fit-time rows only."""
from dataclasses import dataclass
import numpy as np
from scipy.linalg import solve
from scipy.spatial.distance import cdist, pdist
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA

K = 8
RIDGE = 0.01


class InvalidMap(ValueError):
    pass


def _array(x):
    x = np.asarray(x, dtype=np.float64)
    if not np.isfinite(x).all():
        raise ValueError('Nonfinite input')
    return x


@dataclass
class Standard:
    mean: np.ndarray
    scale: np.ndarray
    keep: np.ndarray

    @classmethod
    def fit(cls, x):
        x = _array(x)
        scale = x.std(axis=0)
        return cls(x.mean(axis=0), scale, scale > 0)

    def apply(self, x):
        return (_array(x)[..., self.keep] - self.mean[self.keep]) / self.scale[self.keep]


@dataclass
class Projection:
    raw: Standard
    pca: PCA
    output: Standard

    @classmethod
    def fit(cls, x):
        raw = Standard.fit(x)
        z = raw.apply(x)
        if min(z.shape) < K:
            raise InvalidMap('Fewer than eight nonconstant dimensions or observations')
        pca = PCA(n_components=K, whiten=False, svd_solver='full')
        pca.fit(z)
        rank_tol = np.finfo(np.float64).eps * max(z.shape) * pca.singular_values_[0]
        if pca.singular_values_[-1] <= rank_tol:
            raise InvalidMap('Rank below eight')
        for row in pca.components_:
            if row[np.argmax(np.abs(row))] < 0:
                row *= -1
        out = Standard.fit(pca.transform(z))
        if out.keep.sum() != K:
            raise InvalidMap('Constant projected coordinate')
        return cls(raw, pca, out)

    def apply(self, x):
        return self.output.apply(self.pca.transform(self.raw.apply(x)))


def lloyd(x):
    """Locked Euclidean Lloyd fit with verified nonempty fixed-point map."""
    x = _array(x)
    if x.ndim != 2 or len(x) < K:
        raise InvalidMap('Expected at least eight vectors')
    km = KMeans(n_clusters=K, init='k-means++', n_init=1,
                random_state=260126, algorithm='lloyd', tol=0.0, max_iter=300)
    km.fit(x)
    centers = km.cluster_centers_.copy()
    labels = cdist(x, centers, metric='sqeuclidean').argmin(axis=1)
    if np.unique(labels).size != K or np.any(pdist(centers, metric='sqeuclidean') == 0):
        raise InvalidMap('Empty or coincident cluster')
    means = np.stack([x[labels == j].mean(axis=0) for j in range(K)])
    # sklearn recenters internally; allow only floating-point roundoff in means.
    atol = 64 * np.finfo(np.float64).eps * max(1.0, np.abs(x).max())
    if not np.allclose(centers, means, rtol=0.0, atol=atol):
        raise InvalidMap('Lloyd did not reach a fixed point within 300 iterations')
    if not np.array_equal(labels, cdist(x, means, metric='sqeuclidean').argmin(axis=1)):
        raise InvalidMap('Lloyd assignments not at a fixed point')
    return centers, labels


@dataclass
class Codes:
    projection: Projection
    centers: np.ndarray
    bandwidth: float

    @classmethod
    def fit(cls, sequence, projection=None):
        sequence = _array(sequence)
        if sequence.ndim != 3 or sequence.shape[1] != 40:
            raise ValueError('Codes require (n,40,d)')
        x = sequence.reshape(-1, sequence.shape[-1])
        projection = projection or Projection.fit(x)
        z = projection.apply(x)
        centers, labels = lloyd(z)
        nearest = ((z - centers[labels]) ** 2).sum(axis=1)
        positive = nearest[nearest > 0]
        if not len(positive):
            raise InvalidMap('Undefined soft-map bandwidth')
        return cls(projection, centers, float(np.median(positive)))

    def maps(self, sequence):
        sequence = _array(sequence)
        n, t, d = sequence.shape
        z = self.projection.apply(sequence.reshape(-1, d))
        dist = cdist(z, self.centers, metric='sqeuclidean')
        labels = dist.argmin(axis=1)
        weight = np.exp(-(dist - dist.min(axis=1, keepdims=True)) / self.bandwidth)
        weight /= weight.sum(axis=1, keepdims=True)
        return labels.reshape(n, t), weight.reshape(n, t, K)

    def labels(self, sequence):
        return self.maps(sequence)[0]


def fit_codes(H_train):
    return Codes.fit(H_train)


def _summary(sequence):
    n, t, d = sequence.shape
    if t % 10:
        raise ValueError('Summary length must be whole seconds')
    seconds = sequence.reshape(n, t // 10, 10, d)
    return np.concatenate((seconds.mean(axis=2), seconds.std(axis=2)), axis=-1).reshape(n, -1)


def _state_summary(weights):
    n = len(weights)
    occupancies = weights.reshape(n, 4, 10, K).mean(axis=2).reshape(n, -1)
    pairs = np.einsum('nti,ntj->nij', weights[:, :-1], weights[:, 1:]) / 39.0
    return np.concatenate((occupancies, pairs.reshape(n, -1)), axis=1)


@dataclass
class Probe:
    standard: Standard
    center_y: np.ndarray
    coefficients: np.ndarray
    train: np.ndarray | None = None
    bandwidth: float | None = None

    @classmethod
    def fit(cls, x, y, kernel=False):
        standard = Standard.fit(x)
        z = standard.apply(x)
        center = y.mean(axis=0)
        target = y - center
        n = len(z)
        if kernel:
            distance = pdist(z, metric='sqeuclidean')
            positive = distance[distance > 0]
            if not len(positive):
                raise InvalidMap('Undefined kernel bandwidth')
            bandwidth = float(np.median(positive))
            gram = np.exp(-cdist(z, z, metric='sqeuclidean') / bandwidth)
        else:
            bandwidth = None
            gram = z @ z.T
        gram.flat[::n + 1] += RIDGE * n
        alpha = solve(gram, target, assume_a='pos', check_finite=False)
        return cls(standard, center, alpha if kernel else z.T @ alpha,
                   z if kernel else None, bandwidth)

    def predict(self, x):
        z = self.standard.apply(x)
        design = z if self.train is None else np.exp(-cdist(z, self.train, metric='sqeuclidean') / self.bandwidth)
        return design @ self.coefficients + self.center_y


class Fitted:
    def __init__(self, data):
        self._validate(data, require_y=True)
        y = _array(data['y'])
        self.y_mean = y.mean(axis=0)
        self.y_scale = y.std(axis=0)
        if np.any(self.y_scale == 0):
            raise ValueError('Constant target coordinate: standardization undefined')
        H, D = _array(data['H']), _array(data['D'])
        self.h_projection = Projection.fit(H.reshape(-1, H.shape[-1]))
        self.d_projection = Projection.fit(D.reshape(-1, D.shape[-1]))
        self.acoustic_codes = Codes.fit(self._interior(data))
        self.hidden_error = None
        try:
            self.hidden_codes = Codes.fit(H, self.h_projection)
        except InvalidMap as error:
            self.hidden_codes = None
            self.hidden_error = str(error)
        features, _ = self._features(data)
        target = self.standard_y(y)
        self.probes = {name: Probe.fit(x, target) for name, x in features.items()}
        self.probes.update({'K' + name: Probe.fit(features[name], target, kernel=True)
                            for name in ('B0', 'C')})

    @staticmethod
    def _validate(data, require_y=False):
        n = len(data['A'])
        for name, shape in [('A', (n, 100, 8)), ('I', (n, 40, 8)), ('y', (n, 40))]:
            if name in data and _array(data[name]).shape != shape:
                raise ValueError('Incorrect shape for ' + name)
        for name in ('H', 'D'):
            x = _array(data[name])
            if x.ndim != 3 or x.shape[:2] != (n, 40):
                raise ValueError('Incorrect shape for ' + name)
        if require_y and 'y' not in data:
            raise ValueError('Training requires y')

    @staticmethod
    def _interior(data):
        return _array(data['I']) if 'I' in data else _array(data['A'])[:, 50:90]

    def standard_y(self, y):
        return (_array(y) - self.y_mean) / self.y_scale

    def _features(self, data):
        acoustic = _summary(_array(data['A']))
        h, d = _array(data['H']), _array(data['D'])
        hs = _summary(self.h_projection.apply(h.reshape(-1, h.shape[-1])).reshape(len(h), 40, K))
        ds = _summary(self.d_projection.apply(d.reshape(-1, d.shape[-1])).reshape(len(d), 40, K))
        al, aw = self.acoustic_codes.maps(self._interior(data))
        ah, aso = _state_summary(np.eye(K)[al]), _state_summary(aw)
        join = lambda *args: np.concatenate(args, axis=1)
        out = {'A': acoustic, 'AQ': join(acoustic, ah), 'D': join(acoustic, ds)}
        out['B0'] = join(out['D'], ah, aso)
        out['C'] = join(out['B0'], hs)
        labels = np.full((len(h), 40), -1, dtype=np.int64)
        if self.hidden_codes is not None:
            labels, hw = self.hidden_codes.maps(h)
            out['CS'] = join(out['C'], _state_summary(hw))
            out['Q'] = join(out['CS'], _state_summary(np.eye(K)[labels]))
        return out, labels

    def predict(self, data):
        self._validate(data)
        features, labels = self._features(data)
        n = len(data['A'])
        out = {'P0': np.zeros((n, 40)),
               'P1': self.standard_y(_array(data['A'])[:, -10:, :4].reshape(n, 40))}
        for name, probe in self.probes.items():
            out[name] = probe.predict(features[name[1:] if name.startswith('K') else name])
        for name in ('CS', 'Q'):
            out.setdefault(name, np.full((n, 40), np.nan))
        return out, labels


def fit(data):
    return Fitted(data)
