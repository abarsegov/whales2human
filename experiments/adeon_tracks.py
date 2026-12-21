"""Rebuild #1060's 26-file holdout tracks, before selecting any rate events."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

PINS = {
    "adeon_listener.py":"e43937eb6a565e5d13cdb54829a8c938fecc6e3d6b7d77e04c67a82a4a18ab27",
    "adeon-listener.sha256":"ee7f5215a1c6d12bce6483acbab574eadf6fc68cc41eba87db31443c4e02f3e5",
}

# #1060, table of coherent and physically accepted clicks at 3679f2b8.
EXPECTED = {
    "AMAR384.20181129T070618Z.flac":(3249,3242),
    "AMAR384.20181218T210618Z.flac":(12968,12959),
    "AMAR384.20190130T230618Z.flac":(1508,1507),
    "AMAR384.20190221T010618Z.flac":(13640,13637),
    "AMAR384.20190826T050618Z.flac":(12622,12605),
    "AMAR384.20191015T230618Z.flac":(12028,12001),
    "AMAR705.20191030T095956Z.flac":(8741,8729),
    "AMAR705.20191105T175958Z.flac":(7112,7106),
    "AMAR705.20200414T085958Z.flac":(4500,4494),
    "AMAR705.20200608T215958Z.flac":(12955,12900),
    "AMAR705.20200615T175956Z.flac":(7562,7559),
    "AMAR705.20200816T165956Z.flac":(295,295),
    "AMAR705.20201024T085956Z.flac":(51,51),
    "AMAR509.20190417T160141Z.flac":(10557,10556),
    "AMAR509.20190430T130141Z.flac":(6706,6698),
    "AMAR509.20190501T030141Z.flac":(1881,1874),
    "AMAR509.20190607T180141Z.flac":(1215,1214),
    "AMAR509.20190616T080141Z.flac":(2575,2573),
    "AMAR679.20200112T205359Z.flac":(0,0),
    "AMAR679.20200402T055401Z.flac":(2399,2396),
    "AMAR679.20200412T025401Z.flac":(2897,2889),
    "AMAR679.20200503T075401Z.flac":(9088,9063),
    "AMAR679.20200516T005359Z.flac":(639,637),
    "AMAR679.20200622T195401Z.flac":(258,254),
    "AMAR679.20200928T215401Z.flac":(5993,5869),
    "AMAR679.20201102T105359Z.flac":(3,3),
}


def instrument(source):
    for name,h in PINS.items():
        if sha256((source/name).read_bytes()).hexdigest()!=h:
            raise ValueError(name)
    sys.path.insert(0,str(source.resolve()))
    import adeon_listener as ad
    specs = ad.HOLDOUT_MANIFEST
    assert len(specs)==len(EXPECTED)==len({sp.date_utc for sp in specs})==26
    assert set(EXPECTED)=={sp.filename for sp in specs}
    return ad,ad.load_sha256_map(source/"adeon-listener.sha256")


def rebuild(source,data,out):
    ad,hashes = instrument(source)
    by_dep = defaultdict(list)
    raw = {}
    speed = {}
    total = [0,0]
    for sp in ad.HOLDOUT_MANIFEST:
        name = sp.filename
        x = ad.load_flac_4ch(data/name,ad.resolve_expected_sha(sp,hashes))
        dur = len(x)/ad.FS
        floor = ad.quiet_floor_psd(x[:,0])
        band,env = ad.preprocess_bandpass_env(x)
        hits,n = ad.detect_coherent_clicks(band,env)
        print("coherent",name,n,len(hits),EXPECTED[name][0],flush=True)
        assert len(hits)==EXPECTED[name][0]
        by_dep[sp.amar].extend(hits)
        speed[sp.amar] = sp.c_mps
        raw[name] = (dur,floor,hits)
        del x,band,env
    assert len(by_dep)==4
    lengths = {}
    for key,hits in sorted(by_dep.items()):
        c = ad.calibrate_deployment_geometry(hits,speed[key],strict=False)
        print("geometry",key,c["L_eff_m"],c["rob_cv_pct"],c["arm_leg_cv_pct"],c["passed"],flush=True)
        assert c["passed"]
        lengths[key] = c["L_eff_m"]
    pack = {}
    for sp in ad.HOLDOUT_MANIFEST:
        name = sp.filename
        x = ad.load_flac_4ch(data/name,hashes[name])
        dur,floor,hits = raw[name]
        phys = ad.invert_3d_phys_clicks(hits,sp.c_mps,lengths[sp.amar])
        assert len(phys)==EXPECTED[name][1],(name,len(phys),EXPECTED[name])
        total[0] += len(hits)
        total[1] += len(phys)
        tracks = ad.track_whales_3d(phys)
        clusters = ad.cluster_whales_no_chaining(phys,tracks)
        labels = np.full(len(phys),-1,dtype=int)
        n = 0
        for w in clusters:
            cls = ad.classify_track_species(x[:,0],floor,w["ts"])["cls"]
            if cls!="SW":
                continue
            ix = w["primary_idxs"]
            assert np.all(labels[ix]==-1)
            labels[ix] = n
            n += 1
        times = np.array([p["t_s"] for p in phys])
        assert np.all(np.diff(times)>=0)
        pack[name] = np.column_stack((times,np.array([p["u"] for p in phys]),labels))
        pack[name+"_meta"] = np.array([dur,hashes[name]])
        print("physical",name,len(phys),len(clusters),n,int(sum(labels>=0)),flush=True)
        del x
    assert total==[141442,141111]
    print("total",total,flush=True)
    with out.open("xb") as target:
        np.savez_compressed(target,**pack)
    print("local cache",sha256(out.read_bytes()).hexdigest())


if __name__=="__main__":
    rebuild(*map(Path,sys.argv[1:]))
