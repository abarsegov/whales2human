"""Locate the public sources behind the wider ceiling. No per-record output."""
from collections import Counter,defaultdict
from datetime import datetime, timezone
from itertools import combinations
from math import comb
import re
import subprocess

from coverage import ROOT, roster
from inventory import PIN,SUFFIX,contents,inventory


def main():
    slots = {(device+"."+datetime.fromtimestamp(h*3600,timezone.utc).strftime("%Y%m%dT%H")).encode()
             for device,h in roster()}
    sources = defaultdict(list)
    tree = subprocess.check_output(["git","ls-tree","-rz",PIN],cwd=ROOT)
    for entry in tree.split(b"\0"):
        if entry:
            info,path = entry.split(b"\t",1)
            mode,kind,blob = info.split()
            if mode.startswith(b"100") and kind == b"blob" and SUFFIX.search(path):
                sources[blob].append(path.decode("utf-8"))
    files = inventory()
    assert set(sources) == set(files)
    stats,by_path = Counter(),defaultdict(set)
    named = re.compile(rb"AMAR(?:370|700)[.]\d{8}T\d{6}Z")
    iterator = contents(files,stats)
    for key,buf in zip(sorted(files),iterator,strict=True):
        for name in set(named.findall(buf.upper())):
            if name[:19] not in slots or int(name[19:21])>=60 or int(name[21:23])>=60:
                continue
            for path in sources[key]:
                by_path[path].add(name)
    assert stats["checked"] == len(files)
    calendar = by_path["experiments/aeon-season/files.csv"]
    assert len(calendar) == 7
    all_ids = set().union(*by_path.values())
    counts = Counter(k[:19] for k in all_ids)
    assert (len(all_ids),len(counts)) == (12,10)
    print("source files hours common-with-calendar")
    for path,values in sorted(by_path.items()):
        public = path if not re.search(r"\d{8}T\d{2}",path,re.I) else "timestamped-path"
        print(public,len(values),len({v[:19] for v in values}),len(values & calendar))
    capacities = sorted(counts[s] for s in slots)
    print("hours by capacity 0-3",*(capacities.count(k) for k in range(4)))
    assert min(capacities[-5:])>0 and sum(capacities[-5:])>=7
    assert max(capacities[:5])<3 and 15-sum(capacities[:5])>=7
    can = sum(sum(h)>=7 for h in combinations(counts.values(),5))
    print("independent limits 0 7")
    print("five covered hours able to hold all seven",can,"of",comb(len(counts),5))


if __name__ == "__main__":
    main()
