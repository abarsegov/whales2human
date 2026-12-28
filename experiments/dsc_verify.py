"""Independently trace contributors in the unmodified depth_checks.forecasts."""
import math


def trace(checks, files, targets):
    """Return {target: sorted contributor IDs}, checking the actual forecast rows.

    IDs are zero-based indices in each file's whales list, as in forecasts.
    The wrappers temporarily replace module globals; do not call concurrently.
    """
    targets = list(targets)
    assert len(set(targets)) == len(targets), "duplicate targets"
    names = [f["name"].replace("\\", "/").rsplit("/", 1)[-1] for f in files]
    assert len(set(names)) == len(names), "ambiguous recording basenames"
    tracks = {}
    for n, f in enumerate(files):
        for i, x in enumerate(f["whales"]):
            assert id(x) not in tracks, "track object occurs more than once"
            tracks[id(x)] = (n, i)
    original_range, original_move = checks.range_before, checks.move
    ranges, last = {}, {}

    def wrapped_range(x, t0, slope):
        result = original_range(x, t0, slope)
        if result is not None:
            # Keep the callable alive: otherwise Python may reuse its identity.
            ranges[id(result)] = (result, tracks[id(x)], t0)
        return result

    def wrapped_move(x, lander, a, b, far):
        result = original_move(x, lander, a, b, far)
        item = ranges.get(id(far))
        if item is not None:
            obj, owner, t0 = item
            assert obj is far and owner == tracks[id(x)]
            # At t+60 the historical 'before' window is also [t-66,t-6).
            # Its range callable is fitted at t+60, so its identity matters.
            if a == t0 - 60 - checks.GAP and b == t0 - checks.GAP:
                key = (owner[0], t0, owner[1])
                assert key not in last, "duplicate last-minute call"
                last[key] = result
        return result

    try:
        checks.range_before = wrapped_range
        checks.move = wrapped_move
        days, rows = checks.forecasts(files, True)
    finally:
        checks.range_before = original_range
        checks.move = original_move

    result = {}
    for target in targets:
        name, focal, second = target
        assert name in names, f"recording not found: {name}"
        n = names.index(name)
        assert 0 <= focal < len(files[n]["whales"]), f"invalid focal: {target}"
        matches = [(day, row) for day, row in zip(days, rows)
                   if int(row[0]) == n and row[1] == second and row[2] == focal]
        assert len(matches) == 1, f"expected exactly one forecast row: {target}"
        day, row = matches[0]
        assert day == files[n]["day"], f"day mismatch: {target}"
        assert (n, second, focal) in last, f"missing focal move: {target}"
        focal_move = last[n, second, focal]
        assert math.isfinite(float(focal_move[0]))
        assert math.isclose(float(row[4]), float(focal_move[0]), rel_tol=1e-12, abs_tol=1e-12)
        near = []
        for i in range(len(files[n]["whales"])):
            value = last.get((n, second, i))
            if files[n]["apart"][i, focal] and value is not None and math.isfinite(float(value[0])):
                near.append((i, value))
        assert near, f"missing contributors: {target}"
        mean_rate = sum(float(v[0]) for _, v in near) / len(near)
        mean_depth = sum(float(v[1]) for _, v in near) / len(near) / 500
        assert math.isclose(float(row[11]), mean_rate, rel_tol=1e-12, abs_tol=1e-12), f"rate mismatch: {target}"
        assert math.isclose(float(row[12]), mean_depth, rel_tol=1e-12, abs_tol=1e-12), f"depth mismatch: {target}"
        result[target] = tuple(i for i, _ in near)
    return result


def _self_test():
    class Apart:
        def __getitem__(self, pair):
            return pair[0] != pair[1]

    class Checks:
        GAP = 6.0

        @staticmethod
        def range_before(x, t0, slope):
            return lambda _: t0

        @staticmethod
        def move(x, lander, a, b, far):
            # The same window evaluated with the next decision's callable differs.
            return (float(x["id"] + far(0)), float(100 + x["id"]))

        @staticmethod
        def forecasts(files, slope):
            f = files[0]
            rows = []
            for t in (120, 180):
                far = [Checks.range_before(x, t, slope) for x in f["whales"]]
                last = [Checks.move(x, None, t - 66, t - 6, r) for x, r in zip(f["whales"], far)]
                for i, x in enumerate(f["whales"]):
                    Checks.move(x, None, t - 126, t - 66, far[i])
                    near = [v for j, v in enumerate(last) if j != i]
                    row = [0.0] * 13
                    row[0], row[1], row[2], row[4] = 0, t, i, last[i][0]
                    row[11] = sum(v[0] for v in near) / len(near)
                    row[12] = sum(v[1] for v in near) / len(near) / 500
                    rows.append(row)
            return [f["day"]] * len(rows), rows

    files = [{"name": "fixture.flac", "day": "day", "whales": [{"id": 0}, {"id": 1}, {"id": 2}], "apart": Apart()}]
    target = ("fixture.flac", 0, 120)
    original_range, original_move = Checks.range_before, Checks.move
    assert trace(Checks, files, [target]) == {target: (1, 2)}
    assert Checks.range_before is original_range and Checks.move is original_move
    print("dsc_verify: synthetic decision-time and restoration checks passed")


if __name__ == "__main__":
    _self_test()
