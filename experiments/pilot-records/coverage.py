"""AEON pilot public-register availability. Never output selected identifiers."""
import csv
from collections import Counter,defaultdict
from datetime import datetime,timezone
import gzip
from hashlib import sha256
import io
from pathlib import Path
import re
import sqlite3

ROOT = Path(__file__).resolve().parents[2]
INPUTS = """b502355acc0b3231861f04d2683c0fb4759122d116285d76d97c0a387f09f693  experiments/slow-audience/2023-around.csv
c810d492cb227a1ab563a370ca8c2e90f7947df3eb05d785d908dd9e8bab7d73  experiments/slow-audience/2024-around.csv
173ab1419467840f841c5035e98b006350da9f2a594736bb25e9c401c1a4456b  experiments/slow-listeners/2023-bouts.csv
65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31  experiments/slow-listeners/2024-bouts.csv
fbfa02d1a1974b3473dbc789e16ffdf706f8f204e8388588cf2dc9c6f11a4358  experiments/whale-minutes/hours/2023.csv.gz
69dab2e80a7ef4a7646b196cd433ebbe07ccede7349c7b7611420e7995e5cb11  experiments/whale-minutes/hours/2024.csv.gz"""

REGISTERS = ["aeon-season/files","slow-audience/from-sound/sound",
             "slow-audience/from-sound/sample","slow-audience/from-sound/beats",
             "slow-audience/in-sound-sha256","slow-listeners/sha256"]


def rows(name,pin=None):
    data = (ROOT/name).read_bytes()
    if name.endswith(".csv"):
        data = data.replace(b"\r\n",b"\n")
    if pin is not None:
        assert sha256(data).hexdigest() == pin, name
    if name.endswith(".gz"):
        data = gzip.decompress(data)
    return csv.DictReader(io.StringIO(data.decode("utf-8-sig")))


def hour(stamp):
    utc = datetime.strptime(stamp[:11],"%Y%m%dT%H").replace(tzinfo=timezone.utc)
    return int(utc.timestamp())//3600


def roster():
    tables = {}
    for line in INPUTS.splitlines():
        pin,name = line.split()
        tables[Path(name).name] = list(rows(name,pin))
    ncall,nmissing,nb,na = 0,0,0,0
    selected = set()
    for year,device in [(2023,"AMAR700"), (2024,"AMAR370")]:
        inventory = {hour(r["hour"]):(int(r["recordings"]),int(r["listened"]))
                     for r in tables[str(year)+".csv.gz"]}
        def hours(kind):
            raw = tables[f"{year}-{kind}.csv"]
            assert all(r["recording"].startswith(device+".") for r in raw)
            return {hour(r["recording"].split(".")[1]) for r in raw}
        known = hours("around")
        focal = hours("bouts")
        assert focal <= known
        ncall += len(focal)
        missed = defaultdict(list)
        for h in focal:
            for lag in (-3,-2,-1,1,2,3):
                slot = h+lag
                if slot not in known:
                    assert inventory[slot] == (3,0)
                    missed[slot].append(lag)
        nmissing += len(missed)
        pools = [[] for _ in range(5)]
        for slot,v in missed.items():
            i = 4 if min(v)<0<max(v) else 2*int(v[0]>0)+int(len(v)>1)
            token = f"T2122-pilot-20261227-v1|{year}|{slot}".encode()
            pools[i].append((sha256(token).digest(),slot))
        for pool,n in zip(pools,[14,6,14,6,8]):
            for _,s in sorted(pool)[:n]:
                selected.add((device,s))
                nb += sum(l < 0 for l in missed[s])
                na += sum(l > 0 for l in missed[s])
    check = ncall,nmissing,len(selected),len({s//24 for _,s in selected}),nb,na
    assert check == (428,1005,96,74,69,73)
    print("focal missing selected dates before after",*check)
    return selected


def limits(counts):
    # Each state retains every achievable overlap for given hours and files used.
    state = {(0,0,0)}
    for have in counts:
        fresh = state.copy()
        assert 0 <= have <= 3
        for m,n,k in state:
            if m == 5:
                continue
            for add in range(1,min(3,7-n)+1):
                for hit in range(max(0,add-(3-have)),min(have,add)+1):
                    fresh.add((m+1,n+add,k+hit))
        state = fresh
    possible = sorted(k for m,n,k in state if (m,n)==(5,7))
    assert possible
    return min(possible),max(possible)


def main():
    selected = roster()
    db = sqlite3.connect(":memory:")
    db.execute("create table pilot(device text, utc integer)")
    db.executemany("insert into pilot values(?,?)",list(selected))
    db.execute("create table names(id text)")
    union,hashed = set(),set()
    refs,stats = defaultdict(set),defaultdict(set)
    ledgers = {}
    for path in REGISTERS:
        names,digests = set(),set()
        for r in rows("experiments/"+path+".csv"):
            file = Path(r["path"]).name if "path" in r else r["recording"]
            key = re.sub(r"[.](flac|wav)$","",file,flags=re.I)
            if not key.startswith(("AMAR700.","AMAR370.")):
                continue
            assert re.fullmatch(r"AMAR(370|700)[.]\d{8}T\d{6}Z",key)
            names.add(key)
            if r.get("sha256"):
                assert re.fullmatch(r"[0-9a-f]{64}",r["sha256"])
                refs[key].add(r["sha256"])
                digests.add(key)
            if r.get("bytes") or r.get("size"):
                stats[key].add(int(r.get("bytes") or r["size"]))
        hits = {x for x in names if (x[:7],hour(x[8:])) in selected}
        db.execute("delete from names")
        db.executemany("insert into names values(?)",((k,) for k in names))
        # Compare via the SQLite UTC clock, without parsing the registry time here.
        cross = {v[0] for v in db.execute("""select distinct id from names join pilot
            on substr(id,1,7) = device
            and substr(id,9,11) = strftime('%Y%m%dT%H',utc*3600,'unixepoch')""")}
        assert cross == hits
        ledgers[path] = hits,hits & digests
        union.update(hits)
    for k in union:
        assert len(refs[k])<=1 and len(stats[k])<=1
        if refs[k]:
            hashed.add(k)
    print("registry files hours complete with-sha256")
    def summary(keys):
        counts = Counter((k[:7],hour(k[8:])) for k in keys)
        assert set(counts) <= selected and max(counts.values(),default=0) <= 3
        return len(keys),len(counts),sum(c==3 for c in counts.values())
    for path,(keys,digests) in ledgers.items():
        print(path,*summary(keys),len(digests))
    print("union",*summary(union),len(hashed))
    print("two joins agree and no conflicting sizes or digests")
    print("set min-of-seven max-of-seven")
    for name,keys in [("union",union),("with-sha256",hashed),("beats",ledgers[REGISTERS[3]][0])]:
        counts = Counter((k[:7],hour(k[8:])) for k in keys)
        print(name,*limits([counts[s] for s in sorted(selected)]))
    assert limits([1,1,1,1,1]) == (0,5)
    assert limits([3]*96) == (7,7) and limits([0]*96) == (0,0)
    db.close()


if __name__ == "__main__":
    main()
