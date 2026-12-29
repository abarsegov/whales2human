"""Literal recorder-day deletion oracle for the pinned forecast modules."""

import csv
import gzip
import shutil
import tempfile
from pathlib import Path

import cases
import joint


def check(omitted: str):
    if not isinstance(omitted, str):
        raise TypeError("omitted must be a recorder-day key or an empty string")
    F = cases.F
    original = Path(F.HERE)
    with tempfile.TemporaryDirectory() as directory:
        scratch = Path(directory)
        for name in F.FILES["test"][0]:
            shutil.copyfile(original / (name + ".csv.gz"), scratch / (name + ".csv.gz"))
        source = original / "2018-2019.csv.gz"
        target = scratch / source.name
        removed = 0
        with gzip.open(source, "rt", newline="") as src, gzip.open(target, "wt", newline="") as dst:
            reader = csv.DictReader(src)
            writer = csv.DictWriter(dst, fieldnames=reader.fieldnames)
            writer.writeheader()
            for row in reader:
                parts = row["recording"].split(".")
                key = row["site"] + parts[0] + parts[1][:8]
                if omitted and key == omitted:
                    removed += 1
                else:
                    writer.writerow(row)
        if omitted and not removed:
            raise ValueError("recorder-day key not found in development data")
        try:
            F.HERE = scratch
            cases.curves.cache_clear()
            cases.data.cache_clear()
            result = {}
            for kind in ("A", "B"):
                dev = cases.roster("development", kind)
                test = cases.roster("test", kind)
                gains = []
                beta_day = None
                for train_unit in ("rec", "day"):
                    train = joint.Design(dev, train_unit)
                    oe = train.fit(joint.TERMS["OE"])
                    oec = train.fit(joint.TERMS["OEC"])
                    if train_unit == "day":
                        beta_day = float(oec[-1])
                    for eval_unit in ("rec", "day"):
                        evaluate = joint.Design(test, eval_unit)
                        base = evaluate.loss(joint.TERMS["OE"], oe).sum()
                        full = evaluate.loss(joint.TERMS["OEC"], oec).sum()
                        gains.append(float(100 * (base - full) / base))
                result[kind] = {"n": len(dev), "beta": beta_day, "gains": gains}
            return result
        finally:
            F.HERE = original
            cases.curves.cache_clear()
            cases.data.cache_clear()
