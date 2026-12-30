"""Read the exact Git objects analysed here. No network or upstream program startup."""
import csv
import gzip
from hashlib import sha1
import io
from pathlib import Path
import subprocess

TIP = "1d91df5fae76206be68e67b46cc469add4c3dc39"
BASE = "experiments/near-starts/"
IDS = {
    "cases.csv": "50d2944ab7ce4a238927f3cb63c81079fbd8d2ed",
    "plants.csv.gz": "7116368bcb0fd754b51386079a5e92aa65fe03a9",
    "plants-near.csv.gz": "646af2ddb6977e669966161de010812c3fbe2809",
    "plants.py": "f31bd11eed701574ca5a7d97c394c0ee169ade70",
    "voices.py": "32633284bef437ef3970a60360ed77ec5eca7248",
    "score.py": "3cbe64124765f3a7206634894c43e0c3ae895819",
    "plan.md": "e76e6395f662707ae19e703ef1bc7401f90a850c",
}


def blob(name):
    key = IDS[name]
    data = subprocess.check_output(["git","show",TIP+":"+BASE+name],
                                   cwd=Path(__file__).resolve().parent,timeout=45)
    if sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest() != key:
        raise ValueError("Different source for "+name)
    return data


def table(name):
    buf = blob(name)
    if name.endswith(".gz"):
        buf = gzip.decompress(buf)
    return list(csv.DictReader(io.StringIO(buf.decode("utf-8-sig"))))
