"""CY-01. python -IB canyon_exchange.py PRIVATE_CACHE
Adapted from Codex RH-05 at 4fa8c153c on the same archive.
"""
from datetime import datetime
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import subprocess
import sys

import numpy as np
import soundfile as sf

BASE = 'https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/shru_2018/boem_ngomexpam_shru_2018_canyon/audio/SHRU_2018_0707_'
FILES = {
    '065929': ('1677876908199841','1dc7e3199cfc9a1be8a3826f48bd8a3c',463372703),
}
MAIN = '065929'
RATE, BLOCK, COUNT = 9766, 4096, 134222881
START, END = 125493100,126713850
SIZE = FILES[MAIN][2]
PREFIX = bytes.fromhex('fff8cd38')
TOTAL = 0


def fetch(root, first, size, name=MAIN):
    global TOTAL
    version, etag, length = FILES[name]
    assert 0 <= first and first+size <= length and size <= 9000000
    stem = root / f'{name}-{first}-{size}'
    path, log = stem.with_suffix('.bytes'), stem.with_suffix('.txt')
    if not path.is_file() or path.stat().st_size != size:
        TOTAL += size
        if TOTAL > 12000000:
            raise ValueError('byte budget exceeded')
        subprocess.run(['curl','-fsS','--connect-timeout','14','--max-time','100',
                        '--range', f'{first}-{first+size-1}', '--max-filesize', str(size),
                        '-H',f'If-Match: "{etag}"','-D',str(log),'-o',str(path),
                        BASE+name+'.flac'], check=True)
    headers = log.read_text(encoding='latin1').lower().splitlines()
    assert f'content-range: bytes {first}-{first+size-1}/{length}' in headers
    assert f'x-goog-generation: {version}' in headers and f'etag: "{etag}"' in headers
    data = path.read_bytes()
    assert len(data) == size
    return data


def headers(root):
    h = fetch(root,0,4096)
    assert h[:8] == b'fLaC\x00\x00\x00\x22'
    bits = int.from_bytes(h[18:26],'big')
    assert (bits>>44,1+((bits>>41)&7),1+((bits>>36)&31),bits%2**36)==(RATE,4,16,COUNT)
    assert int.from_bytes(h[8:10],'big')==int.from_bytes(h[10:12],'big')==BLOCK
    assert h[161:165]==PREFIX
    comment = h.split(b'comment=')[1].split(b',')[0].decode('ascii')
    utc = datetime.strptime(comment,'%Y-%M-%d %H:%m:%S.%f')
    assert utc.strftime('%Y%m%d_%H%M%S')=='20180707_'+MAIN
    print('object',MAIN,*FILES[MAIN],'archive',RATE,'Hz 4 ch 16 bit',COUNT)
    print('inferred file origin',utc.isoformat(timespec='milliseconds'),
          'seconds from file start',START/RATE,END/RATE)
    return h[:161]


def frame(n):
    # Fixed-block frame index followed by the explicit sampling rate.
    assert 0 <= n < 32769
    return PREFIX+chr(n).encode('utf-8')+RATE.to_bytes(2,'big')


def find(raw):
    for m in re.finditer(re.escape(PREFIX),raw):
        p = m.start()
        if p+10 > len(raw):
            continue
        k = raw[p+4]
        count = 1 if k<128 else 2 if k<224 else 3
        try:
            val = ord(raw[p+4:p+4+count].decode('utf8'))
        except (UnicodeDecodeError,TypeError):
            continue
        if val < 32769 and raw.startswith(frame(val),p):
            yield val,p


def locate(root,n):
    low, high = (0,161), ((COUNT+BLOCK-1)//BLOCK,SIZE)
    for _ in range(12):
        i,x = low
        j,y = high
        assert i <= n < j
        p = max(161, min(SIZE-98304, x+int((y-x)*(n-i)/(j-i))-49152))
        raw = fetch(root,p,98304)
        points = [(k,p+offset) for k,offset in find(raw)]
        assert len(points)>=2 and all(b[0]==a[0]+1 for a,b in zip(points,points[1:]))
        if n in dict(points):
            return dict(points)[n]
        if n > points[-1][0]:
            low = points[-1]
        else:
            high = points[0]
    raise ValueError('frame not located')


def run(root):
    if not __debug__:
        raise ValueError('assertions required')
    root.mkdir(exist_ok=True)
    header = headers(root)
    f0,f1 = START//BLOCK-8,(END+BLOCK-1)//BLOCK+8
    a,b = locate(root,f0),locate(root,f1)
    body = fetch(root,a,b-a)
    offsets = dict(find(body))
    assert list(offsets)==list(range(f0,f1)) and offsets[f0]==0
    print('consecutive frames',len(offsets),'bytes',a,b,'sha256',sha256(body).hexdigest())
    with sf.SoundFile(BytesIO(header+body)) as stream:
        assert stream.channels==4 and stream.samplerate==RATE
        pcm = np.empty(((f1-f0)*BLOCK,4),dtype=np.int32)
        dest = sf._ffi.from_buffer('int[]',pcm)
        got = sf._snd.sf_readf_int(stream._file,dest,len(pcm))
        assert got == len(pcm)
    x = pcm[START-f0*BLOCK:END-f0*BLOCK].astype('<i4')
    p = subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-f','flac',
                        '-i','pipe:0','-f','s32le','-acodec','pcm_s32le','pipe:1'],
                       input=header+body[offsets[f0+5]:],stdout=subprocess.PIPE,check=True)
    y = np.frombuffer(p.stdout,dtype='<i4').reshape(-1,4)
    assert len(y)==(f1-f0-5)*BLOCK
    z = y[START-(f0+5)*BLOCK:END-(f0+5)*BLOCK]
    assert np.array_equal(x,z) and len(x)==END-START and not np.any(x & 65535)
    print('two decoders agree',START,END,'shape',x.shape,'s32le sha256',sha256(x.tobytes()).hexdigest())
    assert x.shape==(1220750,4)
    np.save(root/'overlap.npy',x,allow_pickle=False)


if __name__=='__main__':
    run(Path(sys.argv[1]))
