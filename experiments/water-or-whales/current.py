"""The current at Bullseye for the dates that need it. A whole month takes the archive a quarter of an hour, so only runs of dates with whales in company are asked for.

    python3 current.py get CURRENT TABLE.csv.gz [...]        ONC_TOKEN has to be set. Needs xarray and h5netcdf. Goes on where it stopped
    python3 current.py same CURRENT OTHER                    do two folders tell the same current for the hours that both have?

Same product and settings as in ../pacific-boxes/water.py. Prints dates and counts, never a drift."""
import datetime as dt
import io
import sys
import time
from pathlib import Path

import numpy as np

import beyond  # noqa: F401  finds ../pacific-boxes
import lone
import water


def fetch(a, b, path):
    """from the beginning of day a to the end of day b"""
    import archive as A
    import xarray as xr
    r = A.ask("dataProductDelivery/request", locationCode="NC89", deviceCategoryCode="ADCP75KHZ", dataProductCode="RADCPTS", extension="nc", dateFrom=f"{a}T00:00:00.000Z",
              dateTo=f"{b + dt.timedelta(1)}T00:00:00.000Z", dpo_ensemblePeriod=900, dpo_velocityBinmapping=1, dpo_corScreen=64, dpo_errVelScreen=2, dpo_falseTarScreen=255, dpo_3beam="On")
    run, k, got = A.ask("dataProductDelivery/run", dpRequestId=r["dpRequestId"])[0]["dpRunId"], 1, []
    while True:
        try:
            x = A.get("dataProductDelivery/download", dpRunId=run, index=k)
        except RuntimeError as e:
            if "maximum valid index" in str(e):
                break
            raise
        if x.lstrip()[:1] == b"{":
            time.sleep(10)
            continue
        got.append(x)
        k += 1
    D = [xr.open_dataset(io.BytesIO(x), decode_times=True) for x in got if x[:3] == b"CDF" or x[1:4] == b"HDF"]
    if not D:
        return 0
    D.sort(key=lambda d: d["time"].values[0])
    depth = np.asarray(D[0]["depth"].values)
    if any(np.shape(d["depth"].values) != depth.shape or np.shape(d["u"].values)[0] != np.shape(D[0]["u"].values)[0] for d in D[1:]) and depth.ndim == 1:
        raise RuntimeError("the depths changed within these dates")
    t = np.concatenate([(d["time"].values - np.datetime64("1970-01-01")) / np.timedelta64(1, "D") for d in D])
    np.savez(path, time=t, u=np.concatenate([d["u"].values for d in D], 1), v=np.concatenate([d["v"].values for d in D], 1), depth=depth[0] if depth.ndim > 1 else depth)
    return len(t)


def get(folder, *tables):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    days = sorted({x[4] // 24 for x in lone.every(tables) if x[7]})
    runs = np.split(days, np.flatnonzero(np.diff(days) > 1) + 1) if days else []
    for r in runs:
        a, b = (dt.date(1970, 1, 1) + dt.timedelta(int(q)) for q in (r[0], r[-1]))
        path = folder / f"{a}-{b}.npz"
        if not path.exists():
            print(a, b, fetch(a, b, path), "quarter hours", dt.datetime.now(dt.timezone.utc).strftime("%H:%M"), flush=True)


def same(folder, other):
    a, b = water.current(folder), water.current(other)
    k = sorted(set(a) & set(b))
    d = np.array([a[q] for q in k]) - np.array([b[q] for q in k])
    print(f"{len(a)} and {len(b)} hours, {len(k)} in both. Largest difference {abs(d).max() if len(k) else np.nan:.4f} m/s")


if __name__ == "__main__":
    dict(get=get, same=same)[sys.argv[1]](*sys.argv[2:])
