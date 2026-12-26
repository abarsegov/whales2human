"""Check every file in the pinned replay's manifest and print a compact record."""
from hashlib import sha256
import json
from pathlib import Path
import sys

source, folder = [Path(s).resolve() for s in sys.argv[1:3]]
files = {"controls.csv","corners.csv","panels.csv","paths.csv","results.json","summary.json","verified.json"}
seen = set()
for line in (folder/"SHA256SUMS").read_text().splitlines():
    digest, name = line.split("  ")
    assert name in files and name not in seen
    assert digest == sha256((folder/name).read_bytes()).hexdigest()
    seen.add(name)
assert seen == files
info = json.loads((folder/"verified.json").read_text(encoding="utf8"))
proof = info["proof"]
assert proof["fresh"] and len(proof["axioms"])==27
assert proof["replayed"] == ["Opener","OpenerData","OpenerCases","CheckOpener"]
print(info["environment"])
print(proof["lean"])
print("kernel",*proof["replayed"],"fresh",proof["fresh"],"axiom reports",len(proof["axioms"]))
print("verified seven local hashes",*sorted(seen))
summary = (folder/"summary.json").read_bytes().replace(b"\r\n",b"\n")
expected = (source/"expected.json").read_bytes().replace(b"\r\n",b"\n")
print("parsed receipt equal",json.loads(summary)==json.loads(expected))
print("receipt identical with LF",summary==expected)
print("summary LF SHA-256",sha256(summary).hexdigest())
print("manifest SHA-256 (platform dependent)",sha256((folder/"SHA256SUMS").read_bytes()).hexdigest())
