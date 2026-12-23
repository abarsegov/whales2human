"""Independent #516 gap-rule screen for the May S04 worksheets.

Usage: python -I role_screen_check.py DATA_ROOT DIGEST_MANIFEST [OUTPUT]

DATA_ROOT contains S04/*.xls.  DIGEST_MANIFEST is an inputs.sha256 file with
the S04 workbook hashes.  This intentionally implements only the two duplicate
gap rules; it does not call may_own_cycle.py or score any forecast.
"""
from hashlib import sha256
from pathlib import Path
from fractions import Fraction
import argparse
import datetime
import xlrd

TOL = Fraction(2, 1000)
CT_EXCLUDED = {"sw140b_Coda_19", "sw140b_Coda_21", "sw140b_Coda_26",
               "sw140b_Coda_27", "sw143a_Coda_8"}


def tag_date(stem):
    tag = stem.split("_", 1)[0]
    day = int(tag[2:5])
    return (datetime.date(2018, 1, 1) + datetime.timedelta(day - 1)).isoformat()


def parse_manifest(path):
    entries = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        bits = line.split()
        if len(bits) == 2 and bits[1].startswith("S04/") and bits[1].endswith(".xls"):
            entries[Path(bits[1]).name] = bits[0]
    return entries


def gaps(times):
    return [b - a for a, b in zip(times, times[1:])]


def same_coda(a, b):
    if a["size"] != b["size"] or len(a["times"]) != len(b["times"]):
        return False
    return all(abs(x - y) <= TOL for x, y in zip(gaps(a["times"]), gaps(b["times"])))


def load(root, manifest):
    records = []
    checked = 0
    for name, digest in sorted(manifest.items()):
        path = Path(root) / "S04" / name
        raw = path.read_bytes()
        if sha256(raw).hexdigest() != digest:
            raise SystemExit(f"checksum mismatch: {path}")
        checked += 1
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        rows = []
        for i in range(1, sheet.nrows):
            values = sheet.row_values(i)
            times = sorted(Fraction(str(x)) for x in values[4:] if x != "")
            rows.append({"line": i + 1, "size": values[0], "focal": values[1],
                         "times": times})
        stem = path.stem
        roles = all(r["focal"] in (0, 1) for r in rows)
        records.append({"stem": stem, "tag": stem.split("_", 1)[0],
                        "date": tag_date(stem), "roles": roles, "rows": rows})
    return records, checked


def screen(records, rule):
    flagged = {s["stem"]: set() for s in records}
    matches = set()
    for ia, a_sheet in enumerate(records):
        if not a_sheet["roles"]:
            continue
        for a in a_sheet["rows"]:
            if a["focal"] != 1 or len(a["times"]) < 2:
                continue
            for ib, b_sheet in enumerate(records):
                if ia == ib or a_sheet["date"] != b_sheet["date"] or a_sheet["tag"] == b_sheet["tag"]:
                    continue
                for b in b_sheet["rows"]:
                    if len(b["times"]) < 2:
                        continue
                    if rule == "wearer" and b["focal"] != 1:
                        continue
                    if same_coda(a, b):
                        flagged[a_sheet["stem"]].add(a["line"])
                        flagged[b_sheet["stem"]].add(b["line"])
                        # A wearer-other edge has no reciprocal search from the other end.
                        matches.add(tuple(sorted(((a_sheet["stem"],a["line"]),
                                                  (b_sheet["stem"],b["line"])))))
    return flagged, matches


def compact(flagged, records, ct):
    out = []
    for s in records:
        rows = sorted(flagged[s["stem"]] & {r["line"] for r in s["rows"]})
        if rows:
            scope = "CT17" if s["stem"] in ct else "context"
            out.append(f"{s['stem']} [{scope}] lines " + ",".join(map(str, rows)))
    return out


def main(root, manifest_path, output=None):
    manifest = parse_manifest(manifest_path)
    records, checked = load(root, manifest)
    ct = {s["stem"] for s in records if s["roles"] and s["stem"] not in CT_EXCLUDED
          and (Path(root) / "S04" / (s["stem"] + ".flac")).exists()}
    if len(records) != 30 or len(ct) != 17:
        raise SystemExit(f"unexpected coverage: worksheets={len(records)} CT={len(ct)}")
    lines = ["MR-01 independent role screen", f"digest_manifest={Path(manifest_path).name}",
             f"digest coverage: {checked}/{len(manifest)} S04 .xls verified; worksheets={len(records)}",
             f"CT scored files: {len(ct)}; context files: {len(records)-len(ct)}",
             "same-coda: same row size and every within-row gap differs by <= 2 ms; different tags, same date"]
    for rule, label in (("wearer", "#516 wearer-to-wearer"), ("any", "#516 wearer-to-any")):
        flagged, matches = screen(records, rule)
        ct_rows = sum(len(flagged[s]) for s in ct)
        context_rows = sum(len(flagged[s["stem"]]) for s in records if s["stem"] not in ct)
        lines += ["", f"{label}: flagged CT rows={ct_rows}, context rows={context_rows}, "
                  f"all rows={sum(len(v) for v in flagged.values())}, matching row links={len(matches)}"]
        lines.extend(compact(flagged, records, ct) or ["(none)"])
    lines += ["", "Limitations: worksheet annotations and stored click times only; no audio, relabelling,"
              " forecast scoring, or claim that a matched coda is a duplicate rather than a repetition."]
    text = "\n".join(lines) + "\n"
    if output:
        Path(output).write_text(text, encoding="utf-8")
    else:
        print(text, end="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("data_root")
    ap.add_argument("manifest")
    ap.add_argument("output", nargs="?")
    args = ap.parse_args()
    main(args.data_root, args.manifest, args.output)
