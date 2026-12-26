"""Read public tables from pinned commits. No audio, model code, weights or tensors."""
from pathlib import Path
from hashlib import sha256
from urllib.request import urlopen
import sys

PINS = {
    "4minDataset.csv": "94be0a69d52e191f5843bb81cb7ffab691134a95c8ba9d4ebcc7460b38dfd454",
    "30secDataset.csv": "9ceaa34d4dbb0673dea5617136e540ae3b681985ce35a25e0844428c809f4cfc",
    "hc-dataset.csv": "9e3beaedac851ca4de1be5876671f75fd6eec20bddacac01ae2ee1171a8b5ca7",
    "vae-dataset.csv": "983daae5448ff08d617eb7e650494313f88cf9ea01bdb5c947b90ef580b1e9b8",
    "short_clips.csv": "674cbc9700d8bf2d3658cef5061a079e1092850f904e1f72332ae4f5c6b33599",
    "days.csv": "006abb52af5fd3e3904a6664b2fcffb820b586a519880e22111e7ddab88cd8d9"
}
URLS = {
    "4minDataset.csv": "https://raw.githubusercontent.com/laiagf/WeakDetector/63e11b491d613bc3564c77f24f67f218d8e0288e/files/4minDataset.csv",
    "30secDataset.csv": "https://raw.githubusercontent.com/laiagf/WeakDetector/63e11b491d613bc3564c77f24f67f218d8e0288e/files/30secDataset.csv",
    "hc-dataset.csv": "https://raw.githubusercontent.com/laiagf/WeakDetector/63e11b491d613bc3564c77f24f67f218d8e0288e/experiments/experiment_HandcraftedFeatures/run_outputs/240/features=RMS/split=random,train_sources=all,min_snr=0/LR_5/0/model.batch_size=8,model.kernel_size=20,model.levels=8,model.n_hid=10/dataset.csv",
    "vae-dataset.csv": "https://raw.githubusercontent.com/laiagf/WeakDetector/63e11b491d613bc3564c77f24f67f218d8e0288e/experiments/experiment_VAE/run_outputs/240/dataset=spectrogram/split=random,train_sources=all,min_snr=0/24/random_state=1/dataset.csv",
    "short_clips.csv": "https://raw.githubusercontent.com/laiagf/WeakDetector/63e11b491d613bc3564c77f24f67f218d8e0288e/files/short_clips.csv",
    "days.csv": "https://raw.githubusercontent.com/Waland2/whales2human/5504f526b3cbd4257abb338bf136e19953114961/experiments/pam-days/days.csv"
}


def check(root, fetch=False):
    if fetch:
        root.mkdir(exist_ok=True)
    for name, digest in PINS.items():
        path = root/name
        if fetch and not path.exists():
            with urlopen(URLS[name],timeout=60) as response:
                b=response.read()
            if sha256(b).hexdigest()!=digest:
                raise ValueError(name)
            with path.open("xb") as out:
                out.write(b)
        if sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError(name)


if __name__=="__main__":
    check(Path(sys.argv[1]),True)
    print("Verified",len(PINS),"table digests")
