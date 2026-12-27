"""SCX-02. Recompute similarity after aligning the two sets of later records."""
import numpy as np

from size_contrast import Tracks, panel, reference


def influence(t, masks, date):
    # Show the most influential predecessor and target from the most adverse date.
    # Delete that ID in that role across all dates and rebalance each later track.
    def estimate(ms):
        scores = [t.point(m)[3] for m in ms]
        return scores[-1] - scores[0] if len(ms) == 2 else scores[0]

    full = estimate(masks)
    on_day = t.day[t.j] == date
    selected = np.logical_or.reduce(masks) & on_day
    for role, ids in [("earlier", t.i), ("later", t.j)]:
        changes = []
        for k in np.unique(ids[selected]):
            value = estimate([m & (ids != k) for m in masks])
            changes.append((abs(value-full), int(k), value))
        _, k, value = max(changes)
        print(f"    {date} {role} max_abs_change={abs(value-full):.6f} without={value:+.6f} "
              f"pairs_on_date_by_arm={[int(sum(m & on_day & (ids == k))) for m in masks]}")
        for m in masks:
            hit = (on_day & (ids == k))[m]
            a, b, w = t.terms(m)[hit].sum(axis=0)
            print(f"      original contribution num={a:+.4f} den={b:.4f} weight={w:.4f}")


if __name__ == "__main__":
    ref = reference()
    for what in ("depth", "sideways"):
        t = Tracks(what)
        masks = t.arms()
        print(what, "all, consecutive UTC runs")
        panel(t, masks, runs=True)
        for suffix, labels in [("", None), ("_days", t.day[t.j]), ("_common", t.j)]:
            if labels is None:
                subset = masks
            else:
                intersection = np.intersect1d(*(labels[m] for m in masks))
                subset = [m & np.isin(labels, intersection) for m in masks]
                assert set(labels[subset[0]]) == set(labels[subset[1]]) == set(intersection)
            for kind, m in zip(("same", "other"), subset):
                t.check(m, ref, what+"_"+kind+suffix)
            js = np.intersect1d(*(t.j[m] for m in subset))
            dates = np.intersect1d(*(t.day[t.j[m]] for m in subset))
            print(f"  shared_later={len(js)} shared_dates={len(dates)} support={len(js) >= 30 and len(dates) >= 10}")
            worst = panel(t, subset)
            influence(t, subset, worst)
