"""Fetch or verify only the previously studied #1060 holdout files."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
from pathlib import Path
import re
import sys
import time
import urllib.request


def acquire(item,folder):
    digest,name,number = item
    site = "ble" if number in ("384","705") else "sav"
    path = folder/name
    url = ("https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/"
           f"{site}/adeon_{site}_amar{number}.1-2-3-4.16/audio/{name}")
    if path.exists():
        if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError("existing file has a different digest: "+name)
        return path.stat().st_size
    for attempt in range(2):
        try:
            with urllib.request.urlopen(url,timeout=65) as response:
                if response.status!=200:
                    raise ValueError(response.status)
                data = response.read(80000000)
            if hashlib.sha256(data).hexdigest()!=digest:
                raise ValueError("unexpected digest for "+name)
            with path.open("xb") as out:
                out.write(data)
            print("ok",name,len(data),flush=True)
            return len(data)
        except (ValueError,OSError):
            if attempt:
                raise
            time.sleep(2)


def run(source,folder):
    manifest = (source/"adeon-listener.sha256").read_bytes()
    if hashlib.sha256(manifest).hexdigest()!="ee7f5215a1c6d12bce6483acbab574eadf6fc68cc41eba87db31443c4e02f3e5":
        raise ValueError("unexpected manifest")
    files = re.findall(r"^([0-9a-f]{64})  (AMAR(384|705|509|679)\.\d{8}T\d{6}Z\.flac)$",
                       manifest.decode().split("# 7 spent")[0],re.MULTILINE)
    if len(files)!=26 or len({x[1] for x in files})!=26:
        raise ValueError("expected 26 distinct recordings")
    folder.mkdir(exist_ok=True,parents=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        sizes = list(pool.map(lambda item:acquire(item,folder),files))
    print("verified",len(sizes),sum(sizes))
    assert sum(sizes)==734860287


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
