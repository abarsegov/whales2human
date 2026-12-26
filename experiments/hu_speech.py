"""Speech sanity check, separate input preparation, prediction, and evaluation steps."""
import sys
from pathlib import Path
from collections import Counter,defaultdict
import hashlib
import json
from urllib.request import urlopen

import numpy as np

HERE=Path(__file__).resolve().parent
REV="0daa1eb43dda38ee6ce752e785555380e5628f5c"
PIN="46c355d8e1f8abbca3700c3b4a0ee7985b0d772288b2f873bf238b1e72619c1f"


def fetch(root):
    """Keep only timing projections. No audio retrieval or transcript storage."""
    root.mkdir(exist_ok=True)
    for page in range(0,400,50):
        url=("https://datasets-server.huggingface.co/rows?dataset=gilkeyio%2Flibrispeech-alignments"
             f"&config=default&split=dev_clean&offset={page}&length=50")
        with urlopen(url,timeout=60) as res:
            assert res.headers["X-Revision"] == REV
            data = json.load(res)["rows"]
        rows = []
        for item in data:
            r=item["row"]
            rows.append(dict(index=item["row_idx"],speaker=r["id"].split("-")[0],
                             truncated=len(item["truncated_cells"]),t=[x["start"] for x in r["phonemes"]],
                             w=[x["start"] for x in r["words"]]))
        (root/f"speech-{page}.json").write_text(json.dumps(rows))


def prepare(root):
    seen=set()
    events,labels=[],[]
    skips=Counter()
    records=[r for i in range(0,400,50) for r in json.loads((root/f"speech-{i}.json").read_text())]
    assert [r['index'] for r in records]==list(range(400))
    for r in records:
        if r['truncated']:
            skips['truncated']+=1
            continue
        t=tuple(round(1000*z) for z in r['t'])
        if len(t)<12 or any(x>=y for x,y in zip(t,t[1:])):
            skips['short_or_unordered']+=1
            continue
        seq=tuple(v-t[0] for v in t)
        if seq in seen:
            skips['duplicate']+=1
            continue
        seen.add(seq)
        events.append(seq)
        labels.append(dict(s=r['speaker'],w=[round(1000*v)-t[0] for v in r['w']]))
    print("input rows",len(records),"eligible before labels",len(events),"excluded",sorted(skips.items()))
    (root/"phones.json").write_text(json.dumps(events))
    (root/"word_key.json").write_text(json.dumps(labels))


def predict(root):
    assert hashlib.sha256((HERE/"hu_detector.py").read_bytes()).hexdigest()==PIN
    sys.path.insert(0,str(HERE))
    from hu_detector import detect
    data=json.loads((root/"phones.json").read_text())
    # Each score is local to its own recording. The detector has no training stage.
    groups=tuple(((np.asarray(row)*.001,np.array([],float)),) for row in data)
    _,out=detect(groups)
    pred=[]
    for row,t in zip(out,data,strict=True):
        v=np.asarray(row[0][0])
        assert len(row)==1 and len(row[0][1])==0 and v.shape==(len(t),) and np.isfinite(v).all()
        pred.append(v.tolist())
    payload=json.dumps(pred,separators=(',',':')).encode('ascii')
    (root/"speech_predictions.json").write_bytes(payload)
    print("frozen utterance predictions",len(pred),hashlib.sha256(payload).hexdigest())


def ranks(values):
    # One-based average ranks, including ties
    x=np.sort(values)
    return (np.searchsorted(x,values,'left')+np.searchsorted(x,values,'right')+1)/2


def evaluate(root):
    rng=np.random.default_rng(261226)
    t=json.loads((root/"phones.json").read_text())
    p=json.loads((root/"speech_predictions.json").read_text())
    key=json.loads((root/"word_key.json").read_text())
    rows=defaultdict(list)
    counts=Counter()
    for raw,v,label in zip(t,p,key,strict=True):
        w=label["w"]
        if not w or any(x>=y for x,y in zip(w,w[1:])) or not set(w)<=set(raw):
            counts['unaligned']+=1
            continue
        true=np.isin(raw,w)[2:-2]
        yes=int(sum(true))
        no=len(true)-yes
        if not yes or not no:
            counts['constant']+=1
            continue
        a=ranks(np.asarray(v)[2:-2])
        g=ranks(np.diff(raw)[1:-2])
        assert len(a)==len(g)==len(true)
        # Exact circular overlaps for each allowed shift, then sample one shift per utterance.
        def curve(r):
            sums=np.array([r[np.roll(true,i)].sum() for i in range(len(true))])
            return (sums-yes*(yes+1)/2)/(yes*no)
        vals=curve(a)
        idx=rng.integers(1,len(true),size=999)
        rows[label["s"]].append(np.r_[vals[0],curve(g)[0],vals[idx]])
        counts['utterances']+=1
        counts['word_starts']+=yes
        counts['other_events']+=no
    per=np.array([np.mean(g,axis=0) for g in rows.values()])
    assert len(per)>=2
    a,g,*rot=per.mean(0)
    leave=(per[:,0].sum()-per[:,0])/(len(per)-1)
    beats=int(sum(np.array(rot)<a))
    print("speakers",len(per),"counts",sorted(counts.items()))
    print("AUC %.7f gap %.7f difference %+.7f rotations below %d/999"%(a,g,a-g,beats))
    print("rotation p05 p50 p95",np.quantile(rot,[.05,.5,.95]).round(6))
    print("drop-speaker range %.7f %.7f"%(min(leave),max(leave)))
    print("informative",bool(len(per)>=10 and a>=.60 and a-g>=.05 and beats/999>.99))


if __name__=="__main__":
    {"fetch":fetch,"prepare":prepare,"predict":predict,"evaluate":evaluate}[sys.argv[1]](Path(sys.argv[2]))
