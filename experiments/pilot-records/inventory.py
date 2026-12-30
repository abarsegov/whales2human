"""Bound public name coverage. Emit only totals, never the pilot timestamps."""
from collections import Counter
from datetime import datetime, timezone
import gzip
import io
import re
import subprocess

from coverage import ROOT, roster, limits

PIN = "8a1222eaa6e9096a6df4ae6021df083edbd7a954"
SUFFIX = re.compile(rb"[.](?:csv|tsv|json|jsonl|txt|md|py)(?:[.]gz)?$",re.I)
STAMP = re.compile(rb"[0-9]{8}T[0-9]{6}Z",re.I)
MIB = 1024*1024


def inventory():
    raw = subprocess.check_output(["git","ls-tree","-lrz",PIN],cwd=ROOT)
    files = {}
    paths = 0
    for entry in raw.split(b"\0"):
        if not entry:
            continue
        info,path = entry.split(b"\t",1)
        mode,kind,blob,length = info.split()
        if not mode.startswith(b"100") or kind != b"blob" or not SUFFIX.search(path):
            continue
        gz = path.lower().endswith(b".gz")
        assert blob not in files or files[blob] == (int(length),gz)
        files[blob] = int(length),gz
        paths += 1
    print("eligible paths distinct blobs gz",paths,len(files),sum(g for _,g in files.values()))
    return files


def contents(files,counts):
    with subprocess.Popen(["git","cat-file","--batch"],cwd=ROOT,
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
        for key,(n,gz) in sorted(files.items()):
            if n > 64*MIB:
                counts["large-blob"] += 1
                continue
            proc.stdin.write(key+b"\n")
            proc.stdin.flush()
            header = proc.stdout.readline().split()
            assert header == [key,b"blob",str(n).encode()]
            buf = proc.stdout.read(n)
            assert len(buf)==n and proc.stdout.read(1)==b"\n"
            if gz:
                with gzip.GzipFile(fileobj=io.BytesIO(buf)) as src:
                    buf = src.read(256*MIB+1)
                    if len(buf)>256*MIB:
                        counts["large-expanded"] += 1
                        continue
            counts["checked"] += 1
            yield buf
        proc.stdin.close()
        assert proc.wait() == 0


def main():
    slots = roster()
    pilots = {datetime.fromtimestamp(h*3600,timezone.utc).strftime("%Y%m%dT%H").encode():
              device.encode() for device,h in slots}
    assert len(pilots) == 96
    pools = {key:{h:set() for h in pilots} for key in ("device","bare")}
    counts = Counter()
    files = inventory()
    for buf in contents(files,counts):
        for match in STAMP.finditer(buf):
            t = match.group().upper()
            h = t[:11]
            if h not in pilots or int(t[11:13])>=60 or int(t[13:15])>=60:
                continue
            pools["bare"][h].add(t)
            pos = match.start()
            if pos>=8 and buf[pos-8:pos].upper() == pilots[h]+b".":
                pools["device"][h].add(t)
    print("scanned skipped-blob skipped-expanded",counts["checked"],counts["large-blob"],counts["large-expanded"])
    assert sum(counts.values()) == len(files)
    print("match slots hours over-three min-of-seven max-of-seven")
    for kind,pool in pools.items():
        n = [min(3,len(v)) for v in pool.values()]
        print(kind,sum(n),sum(i>0 for i in n),sum(len(v)>3 for v in pool.values()),*limits(n))
    assert all(pools["device"][k] <= pools["bare"][k] for k in pilots)


if __name__ == "__main__":
    main()
