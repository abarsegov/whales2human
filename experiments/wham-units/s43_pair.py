"""S43. Obtain one shifted recording with independent receiver noise per calibration draw."""
from pathlib import Path
import sys,time,json
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s28_collect import (previous,capture,clock,Encoder,DIGESTS,FIR,TRAIN,STAMP,
                         RATE,DEN,ADVANCE,CUT,digest,sha,code,CACHE)
import s28_source as src
from s43_acoustic import CAL
PAIR=ROOT/'s43-pairing.json'
LAST='b128e6c5ee1df3c372ed436bd6e6b553088582e180d8ccdaf4c1598f358083d5'


def inventory():
    assert sha(TRAIN)=='d565c6c76ea98a4498d9d7729ec9371f414799d94187f09e907dd14aae599a7a'
    assert sha(STAMP)=='e5f48e4cc1185e478c2db6f26b31a90dfbf16860d681dc7f54e45dfc63fedd74'
    before=previous()
    last=ROOT/'s29-seal.json'
    assert sha(last)=='49a45df6afe6cc749baaa1848ff4efbc06779b08aa6890ce62364c5fa9dab63a'
    recent=json.loads(last.read_text())
    assert len(recent['entries'])==504
    before.update(r['input'] for r in recent['entries'])
    more=ROOT/'s30-seal.json'
    assert sha(more)=='c4a5196a49e1f4a0913d2a4f27fec4049474a60c6ca5da11a352faec7aadea07'
    before.update(r['input'] for r in json.loads(more.read_text())['entries'])
    last=ROOT/'s31-seal.json'
    assert sha(last)=='5d9b83bc8465cc8f4f1f072bc3279398078d9131cb6a3af0914e3002d9467ec8'
    before.update(r['input'] for r in json.loads(last.read_text())['entries'])
    last=ROOT/'s32-seal.json'
    assert sha(last)=='a45d54e988d29c608b4cd92db16bdca8087bb225fc0fa3607ccffb5581b22a21'
    before.update(r['input'] for r in json.loads(last.read_text())['entries'])
    last=ROOT/'s33-seal.json'
    assert sha(last)=='8f18394836aeca152bf0b4b0cd07a07ddbe30055d12ae52737bad5c489885ba7'
    before.update(r['input'] for r in json.loads(last.read_text())['entries'])
    last=ROOT/'s34-seal.json'
    assert sha(last)=='e3a55a9cd179459b06c6add9a4cfd13ffd2097df4cd9290d5b722592608d960f'
    before.update(r['input'] for r in json.loads(last.read_text())['entries'])
    last=ROOT/'s36-seal.json'
    assert sha(last)=='bed83687b3eb70dd226678c8d24c142b43803f96be74804ef1b592266e06da34'
    before.update(r['input'] for r in json.loads(last.read_text())['entries'])
    last=ROOT/'s37-seal.json'
    assert sha(last)=='6c10c94aaeb6428a90e079a4a3d7e530866c01a8fce3138035f7a1a022c0a58e'
    before.update(r['input'] for r in json.loads(last.read_text())['entries'])
    last=ROOT/'s38-seal.json'
    assert sha(last)=='e1c5a57db8308fd25fcac7790ce139c3d963694f19502a2feebb658783cf7795'
    before.update(r['input'] for r in json.loads(last.read_text())['entries'])
    last=ROOT/'s39-seal.json'
    assert sha(last)=='2c47cff14b306dfd8eee8b5405fbb4a007977ae84c4c5dd9b7c60fa692d292d9'
    before.update(r['input'] for r in json.loads(last.read_text())['entries'])
    for policy,pin in [('intact','ff1d08be0054c0980321d1efdc3d33c058ae85e8e52f23c833878ddadd26384e'),
                       ('projected','b0d32b662c837aab1852f70c82b43eb394d7092c996cf22630dac478229cd496')]:
        last=ROOT/('s40-'+policy)/'s40-seal.json'
        assert sha(last)==pin
        before.update(r['input'] for r in json.loads(last.read_text())['entries'])
    train=json.loads(TRAIN.read_text())['training']
    for row in [*train,*json.loads(STAMP.read_text())['test']]:
        before.add(row['input'])
    latest=ROOT/'s41-seal.json'
    assert sha(latest)=='1d61024e3f060f53c9156aaa87e2869f89416001426d25e15e1b9140129904c2'
    rows=json.loads(latest.read_text())['entries']
    assert len(rows)==960
    before.update(r['input'] for r in rows)
    latest=ROOT/'s42-seal.json'
    assert sha(latest)=='5a3484cfc3bd47ea1c8d217fb625aec1157adbc3d2fadd22ec05db7804c83e11'
    rows=json.loads(latest.read_text())['entries']
    assert len(rows)==960
    before.update(r['input'] for r in rows)
    return before


def main():
    start=time.monotonic()
    assert not CAL.exists() and not PAIR.exists()
    before=inventory()
    for name,pin in {**DIGESTS,'s28_source.py':'80ea0a74dc826e44b114cf58025fed6b70e717def6adcd4fde6189793aa7f09f',
                     's28_collect.py':'381237bffca6efe33f178c06f07a0cadf7a281df4e2256d00d753e00427f7f04'}.items():
        assert code(ROOT/name)==pin
    assert np.array_equal(src.FIR,FIR) and ADVANCE==7000 and DEN==88200 and RATE==16000
    manifest=ROOT/'s42-calibration.json'
    assert sha(manifest)==LAST
    old=json.loads(manifest.read_text())
    assert old['training']==sha(TRAIN) and old['examples']==sha(ROOT/'s42-calibration.npz')
    with np.load(ROOT/'s42-calibration.npz',allow_pickle=False) as f:
        H,X=f['H'],f['X']
    ticks=np.stack([clock(e)[1] for e in (False,True)])
    assert ticks.shape==(2,230) and np.all(ticks[0]-ticks[1]==3000000)
    links=abs(ticks[0,:,None]-ticks[1,None,:])<=768*16000
    assert np.array_equal(links,np.eye(230,dtype=bool))
    model=Encoder('cuda')
    blocks=[]
    rows=[]
    for i,r in enumerate(json.loads(TRAIN.read_text())['training']):
        assert i==r['draw'] and r['view']=='A' and r['case']=='Train'
        cache=CACHE/r['file']
        assert sha(cache)==r['sha']
        with np.load(cache,allow_pickle=False) as f:
            assert np.array_equal(f['H'],H[i]) and np.array_equal(f['ticks'],ticks[0])
        pressure=src.render(i)[0]['Train']
        a=pressure[0,16000:176000]
        assert digest(a.tobytes())==r['input']
        centers=np.rint(ticks[0]/DEN).astype(int)
        test=abs(np.fft.fft(pressure[0,centers[:,None]+np.arange(-256,256)]))[:,:257]**2
        assert np.max(abs(test-X[i]))<1e-10
        z=pressure[1,9000:169000].copy()
        fp=digest(z.tobytes())
        assert fp not in before and z.shape==(CUT,)
        before.add(fp)
        rows.append(dict(draw=i,A=r['input'],F=fp))
        if i%2==0:
            first=z
            continue
        batch=np.stack((first,z))
        data,grid=capture(model,batch,True)
        assert np.array_equal(grid,ticks[1])
        if i==1:
            repeat,g=capture(model,batch,True)
            assert np.array_equal(grid,g) and np.array_equal(repeat['H'],data['H'])
        blocks.append(data['H'])
    F=np.concatenate(blocks)
    assert F.shape==H.shape==(24,230,1280) and F.dtype==np.float32 and len(rows)==24
    with CAL.open('xb') as out:
        np.savez_compressed(out,X=X,H=H,F=F,ticks=ticks)
    meta=dict(code=code(Path(__file__)),examples=sha(CAL),training=sha(TRAIN),base=LAST,
              rows=rows,seconds=time.monotonic()-start)
    assert meta['seconds']<3600
    with PAIR.open('x') as out:
        json.dump(meta,out,indent=2)
    print('PASS paired capture and clocks',len(rows),meta['seconds'],sha(PAIR))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1,user_api='blas'):
        main()
