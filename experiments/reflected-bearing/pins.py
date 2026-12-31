"""Produce a path-free set of full-file receipts on the complete two-site roster."""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import fetch


def whole():
    wanted = defaultdict(Counter)
    complete = Counter()
    complete_files = set()
    for row in fetch.rows(fetch.BUZZES):
        if not ("Jordan" in row["place"] or "Savannah" in row["place"]):
            continue
        label = row["reader_one"]
        if row["counts"]!="yes" or row["set_up"] or label!=row["reader_two"]:
            continue
        if float(row["second_in_recording"])<65:
            continue
        url = row["recording"]
        assert re.fullmatch(r"https://storage\.googleapis\.com/noaa-passive-bioacoustic/(aeon|adeon)/audio/[a-z0-9._/-]+/AMAR[0-9]+\.[0-9]+T[0-9]+Z\.(?:flac|wav)",url)
        assert row["buzz"].split("_")[1][:8] == fetch.name(url).split(".")[1][:8]
        assert label in ("B","N","P")
        wanted[url][label] += 1
        if row["lasts_s"] and row["db_over_noise"]:
            complete_files.add(url)
            complete[label] += 1
        else:
            assert label=="P"
            wanted[url]["incomplete"] += 1
    meta = {m["recording"]:m for m in fetch.rows(fetch.RECS)}
    files = {u:meta[u] for u in sorted(wanted)}
    assert len(wanted)==len({fetch.name(u) for u in wanted})==98 and len(complete_files)==97
    assert sum(t["incomplete"] for t in wanted.values())==1
    assert sum(int(m["bytes"]) for m in files.values())==6246439485
    assert complete == {"B":126,"N":26,"P":94}
    assert set(fetch.sources()) <= files.keys()
    return files, wanted


def main(*folders):
    assert __debug__
    files, wanted = whole()
    if folders[0]=="--fetch":
        fetch.main(*folders[1:],files=files)
        return
    import soundfile as sf
    print("sha256","bytes","md5","B","N","P","incomplete","url",sep="\t")
    for u,m in files.items():
        path = fetch.locate(u,m,folders)
        if path is None:
            raise ValueError(fetch.name(u))
        info = sf.info(path)
        assert info.channels==4 and info.samplerate==16000
        with path.open("rb") as f:
            digest = hashlib.file_digest(f,"sha256").hexdigest()
        print(digest,m["bytes"],m["md5"],*(wanted[u][k] for k in ("B","N","P","incomplete")),u,sep="\t")


if __name__=="__main__":
    main(*sys.argv[1:])
