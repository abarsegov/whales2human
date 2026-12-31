"""Locate requested review examples in the verified focal audio."""
from pathlib import Path
import sys
import soundfile as sf

sys.path.insert(0,str(Path(__file__).resolve().parent))
import reflect
import fetch


def main(*folders):
    files = fetch.sources()
    match = set()
    for r in fetch.roster():
        url = r["recording"]
        short = fetch.name(url)
        may = "Jordan" in r["place"] and ".20220524T" in short
        sav = short == "AMAR509.20181130T024141Z.flac"
        if not (may or sav):
            continue
        p = fetch.locate(url,files[url],folders)
        assert p is not None
        with sf.SoundFile(p) as f:
            status, rec = reflect.measure(f,r)
        if status=="graded":
            if may:
                assert abs(rec["parent"][1]-9.93158) < .001
            elif abs(rec["parent"][1]+4.04227) >= .001:
                continue
            print(short, r["buzz"], *(f"{q:.6f}" for q in rec["parent"]))
            match.add("Jordan" if may else "Savannah")
    assert match == {"Jordan","Savannah"}


if __name__=="__main__":
    assert __debug__
    main(*sys.argv[1:])
