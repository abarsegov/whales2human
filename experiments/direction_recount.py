import numpy as np


def recount(records):
    """Return leave-site-out predictions and bounds on mean B-minus-C loss."""
    n = len(records)
    sites = [row[0] for row in records]
    x = np.zeros((n, 4), dtype=float)
    y = np.array([row[6] for row in records], dtype=float)
    for i, (_, _, bearing, last, long, neighbours, _) in enumerate(records):
        a = b = d = 0.0
        u = v = 0.0
        for neighbour_bearing, drift in neighbours:
            angle = np.deg2rad(neighbour_bearing)
            tx, ty = -np.sin(angle), np.cos(angle)
            a += tx * tx
            b += tx * ty
            d += ty * ty
            u += tx * drift
            v += ty * drift
        # Closed-form inverse of I + sum(t t^T).
        det = (1.0 + a) * (1.0 + d) - b * b
        vx = ((1.0 + d) * u - b * v) / det
        vy = ((1.0 + a) * v - b * u) / det
        angle = np.deg2rad(bearing)
        way = -np.sin(angle) * vx + np.cos(angle) * vy
        spin = sum(drift for _, drift in neighbours) / (len(neighbours) + 1)
        x[i] = (last, long, spin, way)

    predictions = np.empty((n, 3), dtype=float)
    sites_array = np.asarray(sites)
    for site in dict.fromkeys(sites):
        test = sites_array == site
        train = ~test & np.isfinite(y)
        for model, width in enumerate((2, 3, 4)):
            design = x[train, :width]
            coefficients = np.linalg.solve(design.T @ design, design.T @ y[train])
            predictions[test, model] = x[test, :width] @ coefficients

    b_pred, c_pred = predictions[:, 1], predictions[:, 2]
    observed = np.isfinite(y)
    def loss_difference(target):
        return (target - b_pred) ** 2 - (target - c_pred) ** 2

    fixed = loss_difference(y)[observed].sum()
    left = loss_difference(-4.0)[~observed]
    right = loss_difference(4.0)[~observed]
    bounds = np.array([(fixed + np.minimum(left, right).sum()) / n,
                       (fixed + np.maximum(left, right).sum()) / n])
    return predictions, bounds
