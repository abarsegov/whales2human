"""GF-00. Fetch only pinned public NOAA ranges. Keep the cache outside Git."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import subprocess
import sys

import numpy as np
import soundfile as sf

URL = 'https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/rockhopper/dep01_s6/audio/80670GOMEX01_197K_S06_RH401_20180709_105500Z.flac'
VER = '1677779739290458'
ETAG = '2356ee327d50caf3be6a8ca63e5a2a25'
SIZE = 1331322237
RATE, BLOCK, COUNT = 197368, 1152, 710516698
START, END = 262*RATE, 310*RATE
MARK = bytes.fromhex('fff8300c')
TOTAL = 0


def fetch(root, first, size):
    global TOTAL
    assert 0 <= first and first+size <= SIZE and size <= 26000000
    stem = root / f'{first}-{size}'
    path, log = stem.with_suffix('.bytes'), stem.with_suffix('.txt')
    if not path.is_file() or path.stat().st_size != size:
        TOTAL += size
        if TOTAL > 28000000:
            raise ValueError('byte budget exceeded')
        subprocess.run(['curl','-fsS','--connect-timeout','14','--max-time','100',
                        '--range', f'{first}-{first+size-1}', '--max-filesize', str(size),
                        '-H',f'If-Match: "{ETAG}"','-D',str(log),'-o',str(path),URL], check=True)
    headers = log.read_text(encoding='latin1').lower().splitlines()
    assert f'content-range: bytes {first}-{first+size-1}/{SIZE}' in headers
    assert f'x-goog-generation: {VER}' in headers and f'etag: "{ETAG}"' in headers
    data = path.read_bytes()
    assert len(data) == size
    return data


def frame(n):
    # Fixed-block FLAC uses a UTF-8 coded frame number in this range.
    assert 2048 <= n < 0xd800
    return MARK+chr(n).encode('utf8')


def locate(root, n):
    # FLAC metadata is followed by fixed-block frames without a seek table.
    lo = (0,86)
    hi = ((COUNT+BLOCK-1)//BLOCK, SIZE)
    for _ in range(10):
        f, offset = lo
        upper, end = hi
        start = max(86,offset+int((end-offset)*(n-f)/(upper-f))-16384)
        raw = fetch(root,start,32768)
        if frame(n) in raw:
            pos = start+raw.index(frame(n))
            print('located frame',n,'at byte',pos)
            return pos
        points = []
        for m in re.finditer(re.escape(MARK),raw):
            s = m.start()
            if s+7>len(raw):
                continue
            # Frame numbers are integers, including 0xd800..0xdfff.
            u,v,w = raw[s+4:s+7]
            assert 0xe0 <= u < 0xf0 and (v & 192)==128 and (w & 192)==128
            val = ((u & 15)<<12) | ((v & 63)<<6) | (w & 63)
            points.append((val,start+s))
        assert len(points)>=2 and all(b[0]==a[0]+1 for a,b in zip(points,points[1:]))
        low,high = points[0],points[-1]
        if high[0] < n:
            assert high[0]>lo[0]
            lo = high
        else:
            assert n<low[0]<hi[0]
            hi = low
    raise ValueError('frame not located')


def run(root):
    if not __debug__:
        raise RuntimeError('requires assertions')
    root.mkdir(exist_ok=True)
    h = fetch(root,0,4096)
    assert h[:8]==b'fLaC\x00\x00\x00\x22' and h[86:90]==MARK
    assert int.from_bytes(h[8:10],'big')==int.from_bytes(h[10:12],'big')==BLOCK
    config = int.from_bytes(h[18:26],'big')
    meta = (config>>44,1+((config>>41)&7),1+((config>>36)&31),config%2**36)
    print('generation',VER,'rate channels bits samples', *meta)
    assert meta==(RATE,1,24,COUNT)
    f0,f1 = START//BLOCK-8,(END+BLOCK-1)//BLOCK+8
    a = locate(root,f0)
    b = locate(root,f1)
    body = fetch(root,a,b-a)
    positions = [m.start() for m in re.finditer(re.escape(MARK),body)]
    assert len(positions)==f1-f0
    for i,j in enumerate(positions):
        assert body[j:j+7]==frame(f0+i)
    print('verified consecutive frames',len(positions),'bytes',len(body),'sha256',sha256(body).hexdigest())
    with sf.SoundFile(BytesIO(h[:86]+body)) as inp:
        assert inp.channels==1 and inp.samplerate==RATE
        # soundfile.read seeks after every read. The retained frames still
        # carry original frame numbers, so read the stream sequentially
        # through libsndfile's C interface, without the wrapper's seek.
        samples = np.empty((f1-f0)*BLOCK,dtype=np.int32)
        dest = sf._ffi.from_buffer('int[]',samples)
        got = sf._snd.sf_readf_int(inp._file,dest,len(samples))
        print('sequential libsndfile',got)
        assert got == len(samples)
    assert len(samples)==(f1-f0)*BLOCK
    x = samples[START-f0*BLOCK:END-f0*BLOCK].astype('<i4')
    # Use a different decoder starting five frames later. No time rounding.
    p = subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-f','flac',
                        '-i','pipe:0','-f','s32le','-acodec','pcm_s32le','pipe:1'],
                       input=h[:86]+body[positions[5]:], stdout=subprocess.PIPE,check=True)
    y = np.frombuffer(p.stdout,dtype='<i4')
    print('decoded lengths',len(samples),len(y))
    assert len(y)==(f1-f0-5)*BLOCK
    z = y[START-(f0+5)*BLOCK:END-(f0+5)*BLOCK]
    assert np.array_equal(x,z) and len(x)==END-START and not np.any(x & 255)
    print('aligned samples',START,END,len(x),'PCM s32le sha256',sha256(x.tobytes()).hexdigest())
    np.save(root/'s6.npy',x,allow_pickle=False)


if __name__=='__main__':
    run(Path(sys.argv[1]))
