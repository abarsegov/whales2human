"""Fetch hash-verified four-channel focal files only. Keep every WAV/FLAC outside git."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import io
from pathlib import Path
import re
import subprocess
import sys


BUZZES = "ed19acc692bb6f64455d2e164afe1055a0b338f2"
RECS = "37a1613bf05597bcfe5627fd100d5541b546648d"
LANDER = "6ad2a8028f27278e81b8277195685e7857de9a3b"


def blob(key):
    data = subprocess.check_output(["git","cat-file","blob",key])
    assert hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()==key
    return data


def rows(key):
    return csv.DictReader(io.StringIO(blob(key).decode("utf8")))


def roster():
    out = []
    for r in rows(BUZZES):
        if not ("Jordan" in r["place"] or "Savannah" in r["place"]):
            continue
        if r["counts"]!="yes" or r["set_up"] or not r["reader_one"]==r["reader_two"]=="B":
            continue
        if float(r["second_in_recording"])<65 or not r["lasts_s"] or not r["db_over_noise"]:
            continue
        assert re.fullmatch(r"https://storage\.googleapis\.com/noaa-passive-bioacoustic/(aeon|adeon)/audio/[a-z0-9._/-]+/AMAR[0-9]+\.[0-9]+T[0-9]+Z\.(?:flac|wav)",r["recording"])
        out.append(r)
    assert Counter("J" if "Jordan" in r["place"] else "S" for r in out)=={"J":87,"S":39}
    assert len({r["buzz"] for r in out})==126
    return out


def sources():
    meta = {r["recording"]:r for r in rows(RECS)}
    result = {url:meta[url] for url in sorted(set(r["recording"] for r in roster()))}
    assert len(result)==len({name(u) for u in result})==67
    assert sum(int(t["bytes"]) for t in result.values())==4146238072
    return result


def name(url):
    return url.rsplit("/",1)[1]


def verified(path, meta):
    if not path.is_file() or path.stat().st_size!=int(meta["bytes"]):
        return False
    with path.open("rb") as f:
        return hashlib.file_digest(f,"md5").hexdigest()==meta["md5"]


def locate(url,meta,folders):
    return next((Path(d)/name(url) for d in folders if verified(Path(d)/name(url),meta)),None)


def main(*folders, files=None):
    assert __debug__
    dst = Path(folders[0])
    dst.mkdir(parents=True,exist_ok=True)
    if files is None:
        files = sources()
    def acquire(url):
        meta = files[url]
        if locate(url,meta,folders):
            return "reuse"
        path = dst/name(url)
        if path.exists():
            return "invalid"
        tmp = path.with_suffix(path.suffix+".partial")
        cmd = ["curl","--silent","--fail","--connect-timeout","20","--max-time","210",
               "--retry","2","--max-filesize",meta["bytes"],"--output",str(tmp),url]
        done = subprocess.run(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        if done.returncode or not verified(tmp,meta):
            return "failed"
        tmp.rename(path)
        return "fetched"
    count = Counter()
    with ThreadPoolExecutor(max_workers=3) as pool:
        for j,(url,state) in enumerate(zip(files,pool.map(acquire,files)),1):
            count[state] += 1
            if state in ("invalid","failed"):
                print(state,name(url),flush=True)
            if j%10==0 or j==len(files):
                print(j,sorted(count.items()),flush=True)
    assert count["fetched"]+count["reuse"]==len(files)


if __name__=="__main__":
    main(*sys.argv[1:])
