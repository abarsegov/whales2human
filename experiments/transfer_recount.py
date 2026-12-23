"""Independent May CT-01 exposure and target count check.

Usage: transfer_recount.py DATA_ROOT
DATA_ROOT contains S04/*.xls and S04/*.flac.
"""
from pathlib import Path
import sys
import xlrd

HZ = 60000
STEP = HZ * 3 // 10
EXCLUDED = {"sw140b_Coda_27", "sw143a_Coda_8"}


def frames(path):
    # Sample rate and total samples are bit fields in the first STREAMINFO block.
    with path.open("rb") as f:
        b = f.read(26)
    assert b[:4]==b"fLaC" and b[4]&127==0 and int.from_bytes(b[5:8],"big")==34
    bits = int.from_bytes(b[18:26],"big")
    assert bits>>44 == HZ
    return bits & ((1<<36)-1)


def load(root):
    manifest = Path(__file__).with_name("inputs.sha256").read_text().splitlines()
    books = [Path(root)/line.split()[1] for line in manifest if "  S04/" in line]
    assert len(books)==27
    clips = {}
    for book in books:
        sheet = xlrd.open_workbook(str(book)).sheet_by_index(0)
        key = book.stem
        if set(sheet.col_values(1)[1:])-{0,1} or key in EXCLUDED:
            continue
        rows = [(i+1,int(sheet.cell_value(i,1)==1),
                 [round(float(x)*HZ) for x in sheet.row_values(i)[4:] if x!=""])
                for i in range(1,sheet.nrows)]
        clips[key] = (frames(book.with_suffix(".flac")),sorted(rows,key=lambda r:(r[2][0],r[0])))
    assert len(clips)==17
    return clips


def cue_flags(cut, outside):
    """Return P, Q, D for outside rows, with strict second-click cutoff."""
    p = q = d = False
    for _, wearer, marks in outside:
        if wearer:
            continue
        start = marks[0]
        if cut - HZ <= start < cut:
            p = True
            if len(marks) >= 2 and marks[1] < cut:
                q = True
    dcut = cut - HZ
    for _, wearer, marks in outside:
        if wearer:
            continue
        start = marks[0]
        if dcut - HZ <= start < dcut:
            if len(marks) >= 2 and marks[1] < dcut:
                d = True
    return p, q, d


def count(clips):
    out = {"140": {"anchors": 0, "bins": 0, "early": 0, "late": 0,
                       "P": 0, "Q": 0, "D": 0, "Q_early": 0, "Q_late": 0},
           "143": {"anchors": 0, "bins": 0, "early": 0, "late": 0,
                       "P": 0, "Q": 0, "D": 0, "Q_early": 0, "Q_late": 0}}
    anchor_total = 0
    for key, (nframes, rows) in sorted(clips.items()):
        wearer = [r for r in rows if r[1]]
        outside = [r for r in rows if not r[1]]
        tag = key[2:5]
        if tag not in out:
            continue
        for j, anchor in enumerate(wearer):
            end = anchor[2][-1]
            nxt = wearer[j + 1][2][0] if j + 1 < len(wearer) else None
            if nxt is not None and nxt <= end:
                continue
            if nframes - end < 30 * HZ:
                continue
            anchor_total += 1
            out[tag]["anchors"] += 1
            # C = E + .3*k, k=1..98, and the next wearer start must be after C.
            for k in range(1, 99):
                cut = end + k * STEP
                if nxt is not None and nxt <= cut:
                    break
                early = nxt is not None and cut < nxt <= cut + STEP
                late = nxt is not None and cut + STEP < nxt <= cut + 2 * STEP
                p, q, d = cue_flags(cut, outside)
                z = out[tag]
                z["bins"] += 1
                z["early"] += int(early)
                z["late"] += int(late)
                z["P"] += int(p)
                z["Q"] += int(q)
                z["D"] += int(d)
                z["Q_early"] += int(q and early)
                z["Q_late"] += int(q and late)
    return out, anchor_total


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: may_count.py DATA_ROOT")
    totals, anchors = count(load(sys.argv[1]))
    assert anchors==174
    for tag,z in totals.items():
        print("check",tag," ".join(f"{k}={v}" for k,v in z.items()))
    assert [list(totals[t].values()) for t in ("140","143")] == [
        [105,1856,101,99,211,142,166,16,11], [69,1610,65,65,116,78,64,12,9]]


if __name__ == "__main__":
    main()
